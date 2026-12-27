import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase
from test_merge_message import GRAPH_HEADER, REPO, pr_body

HEAD = "a" * 40
OTHER = "b" * 40
NEW = "c" * 40
PASS = f"0:#12: qualified at {OTHER} (checks passed)"
UNSAVED = ("09:00 needs-you: PR #12 body rewrite unsaved (next.sh exit 1): replace the PR body by hand "
           "with one written for the current head, then tell the manager")
ROWS = [("ENG-2", "ENG-1", "in_review", "12"), ("ENG-1", "", "integrated", "11")]
BLOCKED = [ROWS[0], ("ENG-1", "", "in_review", "11")]
STALE_STUB = r'''#!/usr/bin/env python3
import os, sys
sys.stdout.write(os.environ["STUB_OUT"].replace("\\n", "\n"))
sys.stderr.write(os.environ["STUB_ERR"].replace("\\n", "\n"))
with open(os.environ["STUB_CALLS"], "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
sys.exit(int(os.environ["STUB_CODE"]))
'''


def read(path):
    with open(path, errors="replace") as f:
        return f.read()


class AutomergeCase(ScratchCase):
    """PR #12 (row ENG-2, risk tier low) over ENG-1 (#11, integrated): a world where #12 qualifies."""

    with_state = False

    def setUp(self):
        super().setUp()
        self.reports = os.path.join(self.s.project, "reports")
        self.calls = os.path.join(self.s.root, "gh-calls")
        self.body = os.path.join(self.s.root, "body.json")
        self.log = os.path.join(self.reports, "run-20261220-1000.md")
        self.stub()
        self.world()

    def stub(self):
        """A gh that logs each call's arguments (unit-separated) and answers by subcommand; no body
        file fails the body read."""
        path = os.path.join(self.s.root, "bin", "gh")
        calls, body = shlex.quote(self.calls), shlex.quote(self.body)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {calls}; echo >> {calls}\n"
                    'case "$*" in\n'
                    f"  'pr view'*--json\\ body*) [ -f {body} ] && cat {body} ;;\n"
                    f"  'pr view'*state,headRefOid*) echo OPEN {HEAD} ;;\n"
                    "  api*) exit 0 ;;\n"
                    "  *) exit 1 ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def world(self, maximum="high", require="true", risk="**low** - prompt prose only", rows=None,
              head=HEAD):
        """Rewrites REPO.md (None: the line is absent), the graph, checkpoint.json (head None: no
        entry), and the PR body (risk None: the body read fails), and empties reports/."""
        shutil.rmtree(self.reports, ignore_errors=True)
        os.makedirs(self.reports)
        lines = ["autoMerge:"] + [f"  {k}: {v}" for k, v in
                                  (("maxMergeRisk", maximum), ("requireChecks", require)) if v is not None]
        self.write(os.path.join(self.s.factory, "REPO.md"), "---\nhost: github.com\n%s\n---\n" % "\n".join(lines))
        self.graph(rows or ROWS)
        self.checkpoint(head)
        if risk is None:
            if os.path.exists(self.body):
                os.remove(self.body)
        else:
            self.write(self.body, json.dumps({"body": pr_body(risk=risk)}))
        if os.path.exists(self.calls):
            os.remove(self.calls)

    def checkpoint(self, head):
        self.write(os.path.join(self.s.project, "checkpoint.json"),
                   json.dumps({"openPRs": {"12": {"headSha": head}} if head else {}}))

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def graph(self, rows, extra="", name="TASK-GRAPH.md"):
        self.write(os.path.join(self.s.project, name), "# Task graph\n\n" + GRAPH_HEADER + "".join(
            f"| {tid} | x | none | | scripts | low | {deps} | | b | | {status} | 0 | {pr} | |\n"
            for tid, deps, status, pr in rows) + extra)

    def logged(self, *lines, name="run-20261220-0900.md"):
        with open(os.path.join(self.reports, name), "a") as f:
            f.write("".join(line + "\n" for line in lines))

    def stale_file(self):
        self.write(os.path.join(self.reports, "pr-12-stale-body-1.md"), "<!-- stale-body head: %s -->\nbody\n" % NEW)

    def gh_calls(self):
        if not os.path.exists(self.calls):
            return []
        return [line.rstrip("\x1f").split("\x1f") for line in read(self.calls).splitlines()]

    def qualify(self, caller="batch", gate="pass", checks=PASS, script=None, env=None):
        merged = dict(self.s.env, **(env or {}))
        return subprocess.run(
            [sys.executable, script or os.path.join(PLUGIN_ROOT, "scripts", "merge.py"), "qualify", REPO, "12",
             self.s.project, caller, self.log, gate, checks],
            cwd=self.s.code, env=merged, capture_output=True, text=True, timeout=TIMEOUT)

    def decline(self, cls, detail="", head=HEAD):
        done = self.s.run("scripts/merge.py", "decline", self.s.project, "12", cls, detail, head or "")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def declined(self, done):
        """The class of the decline line qualify printed."""
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        return done.stdout.split("not auto-merged: ", 1)[1].split()[0]


class QualifyExitOrderTest(AutomergeCase):
    def test_usage_and_config_and_state_errors_exit_before_any_gh_call(self):
        # name, world kwargs, qualify kwargs, file breakage (checkpoint | graph | None), exit
        rows = [
            ("bad caller, maxMergeRisk empty", {"maximum": ""}, {"caller": "drive"}, None, 2),
            ("bad gate, maxMergeRisk empty", {"maximum": ""}, {"gate": "maybe"}, None, 2),
            ("bad checks form, maxMergeRisk empty", {"maximum": ""}, {"checks": "x:0"}, None, 2),
            ("checks line break, maxMergeRisk empty", {"maximum": ""}, {"checks": "0:a\nb"}, None, 2),
            ("none with requireChecks true, maxMergeRisk empty", {"maximum": ""}, {"checks": "none"}, None, 4),
            ("bad requireChecks, maxMergeRisk empty", {"maximum": "", "require": "maybe"}, {}, None, 4),
            ("unreadable checkpoint, maxMergeRisk empty", {"maximum": ""}, {}, "checkpoint", 4),
            ("maxMergeRisk absent", {"maximum": None}, {}, None, 4),
            ("none with requireChecks true", {}, {"checks": "none"}, None, 2),
            ("none with requireChecks absent", {"require": None}, {"checks": "none"}, None, 2),
            ("none with requireChecks empty", {"require": '""'}, {"checks": "none"}, None, 2),
            ("exit form with requireChecks false", {"require": "false"}, {}, None, 2),
            ("bad requireChecks", {"require": "yes"}, {}, None, 2),
            ("unreadable checkpoint", {}, {}, "checkpoint", 2),
            ("unreadable graph", {}, {}, "graph", 2),
            ("unknown maxMergeRisk", {"maximum": "extreme"}, {}, None, 2),
        ]
        for name, world, args, broken, code in rows:
            with self.subTest(name):
                self.world(**world)
                if broken == "checkpoint":
                    self.write(os.path.join(self.s.project, "checkpoint.json"), "{")
                elif broken == "graph":
                    self.graph([], extra="| ENG-9 | x | y |\n")
                done = self.qualify(**args)
                self.assertEqual((done.returncode, done.stdout), (code, ""), done.stderr)
                self.assertEqual(self.gh_calls(), [])


class QualifyClassTest(AutomergeCase):
    def test_qualifies_printing_only_the_pin_when_the_risk_is_at_or_below_the_maximum(self):
        for maximum, risk in (("high", "high"), ("medium", "medium"), ("medium", "low")):
            with self.subTest(maximum=maximum, risk=risk):
                self.world(maximum=maximum, risk=f"**{risk}** - x")
                done = self.qualify()
                self.assertEqual((done.returncode, done.stdout), (0, f"qualified #12 {HEAD}\n"), done.stderr)

    def test_risk_above_the_maximum_reads_only_the_merge_risk_line(self):
        self.world(maximum="medium")
        self.write(self.body, json.dumps({"body": "## Summary\n**low** blast radius\n\n## Merge risk\n\n"
                                                  "**high** - x\n\n## Review focus\n**low**\n"}))
        done = self.qualify()
        self.assertEqual(self.declined(done), "risk")
        self.assertEqual(done.stdout, self.decline("risk", "merge risk high is above maxMergeRisk medium"))

    def test_unreadable_merge_risk_is_risk_with_a_fixed_detail(self):
        bodies = [
            ("no Merge risk section", json.dumps({"body": "## Summary\n**low** - x\n"})),
            ("word not low, medium, or high", json.dumps({"body": pr_body(risk="**severe** - x")})),
            ("no bold word", json.dumps({"body": pr_body(risk="low - x")})),
            ("not JSON", "low"),
            (None, None),
        ]
        for name, text in bodies:
            with self.subTest(name or "gh read fails"):
                self.world(risk=None)
                if text is not None:
                    self.write(self.body, text)
                done = self.qualify()
                self.assertEqual(self.declined(done), "risk")
                self.assertEqual(done.stdout, self.decline("risk", "merge risk unreadable"))

    def test_the_earlier_class_of_each_adjacent_unmet_pair_is_printed(self):
        # name, world kwargs, qualify kwargs, stale-body file, class
        rows = [
            ("risk over gate", {"maximum": "low", "risk": "**medium** - x"}, {"gate": "fail"}, False, "risk"),
            ("gate over stale-body", {}, {"gate": "fail"}, True, "gate"),
            ("stale-body over stack", {"rows": BLOCKED}, {}, True, "stale-body"),
            ("stack over no-head", {"rows": BLOCKED, "head": None}, {}, False, "stack"),
            ("no-head over checks-pending", {"head": None}, {"checks": "124:#12: pending"}, False, "no-head"),
            ("no-head over checks-failed", {"head": None}, {"checks": "1:#12: ci-wait.py exited 1"}, False,
             "no-head"),
            ("no current head over checks-failed", {}, {"checks": "1:#12: no current head (gh failed)"}, False,
             "no-head"),
        ]
        for name, world, args, stale, cls in rows:
            with self.subTest(name):
                self.world(**world)
                if stale:
                    self.stale_file()
                self.assertEqual(self.declined(self.qualify(**args)), cls)

    def test_each_class_alone_is_the_printed_class(self):
        # world kwargs, qualify kwargs, stale-body file, class
        rows = [
            ({"maximum": "low", "risk": "**medium** - x"}, {}, False, "risk"),
            ({}, {"gate": "fail"}, False, "gate"),
            ({}, {}, True, "stale-body"),
            ({"rows": BLOCKED}, {}, False, "stack"),
            ({"head": None}, {}, False, "no-head"),
            ({}, {"checks": "124:#12: pending"}, False, "checks-pending"),
            ({}, {"checks": "3:#12: failed"}, False, "checks-failed"),
        ]
        for world, args, stale, cls in rows:
            with self.subTest(cls):
                self.world(**world)
                if stale:
                    self.stale_file()
                self.assertEqual(self.declined(self.qualify(**args)), cls)


class QualifyStaleBodyTest(AutomergeCase):
    def test_stale_body_check_runs_only_once_risk_and_gate_hold(self):
        for name, world, args, runs in (("risk unmet", {"maximum": "low", "risk": "**high** - x"}, {}, False),
                                        ("gate unmet", {}, {"gate": "fail"}, False),
                                        ("both hold", {}, {}, True)):
            with self.subTest(name):
                self.world(**world)
                self.stale_file()
                self.qualify(**args)
                state_reads = [c for c in self.gh_calls() if "state,headRefOid" in c]
                self.assertEqual(bool(state_reads), runs)
                logged = read(self.log) if os.path.exists(self.log) else ""
                self.assertEqual("needs-you: PR #12 head moved" in logged, runs, logged)

    def test_open_items_map_to_stale_body_or_gate_and_none_of_its_lines_reach_stdout(self):
        for name, stale, unsaved, cls, detail in (
                ("saved body", True, False, "stale-body", "open #12 stale-body"),
                ("unsaved body", False, True, "gate", "open #12 unsaved"),
                ("both", True, True, "gate", "open #12 unsaved")):
            with self.subTest(name):
                self.world()
                if stale:
                    self.stale_file()
                if unsaved:
                    self.logged(UNSAVED)
                done = self.qualify()
                self.assertEqual(self.declined(done), cls)
                self.assertEqual(done.stdout, self.decline(cls, detail))

    def test_any_other_failure_is_gate_with_one_line_of_its_output(self):
        scripts = os.path.join(self.s.root, "scripts")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), scripts)
        self.write(os.path.join(scripts, "stale-body.py"), STALE_STUB)
        stub_calls = os.path.join(self.s.root, "stale-calls")
        # stdout, stderr, exit, detail
        rows = [
            ("", "first err\\nsecond err\\n", "1", "first err"),
            ("\\n  out line  \\nmore\\n", "", "1", "out line"),
            ("", "", "7", "stale-body.py check exited 7"),
            ("open #12 stale-body\\n", "\\n  spaced err  \\n", "2", "spaced err"),
        ]
        for out, err, code, detail in rows:
            with self.subTest(detail):
                self.world()
                done = self.qualify(script=os.path.join(scripts, "merge.py"),
                                    env={"STUB_OUT": out, "STUB_ERR": err, "STUB_CODE": code,
                                         "STUB_CALLS": stub_calls})
                self.assertEqual(done.stdout, self.decline("gate", detail))
                self.assertEqual(read(stub_calls).splitlines()[-1],
                                 f"check {REPO} {self.s.project} {self.log} 12")


class QualifyStackTest(AutomergeCase):
    def test_only_an_open_pr_below_blocks(self):
        # name, graph rows, blocked
        rows = [
            ("dependency with a PR in review", BLOCKED, True),
            ("dependency integrated", ROWS, False),
            ("dependency without a PR", [BLOCKED[0], ("ENG-1", "", "in_review", "")], False),
            ("dependency with no row", [("ENG-2", "ENG-7", "in_review", "12")], False),
            ("dependency sharing the PR", [("ENG-3", "ENG-2", "in_review", "12"), ("ENG-2", "", "in_review", "12")],
             False),
            ("second row's dependency", [("ENG-3", "", "in_review", "12"), *BLOCKED], True),
        ]
        for name, graph, blocked in rows:
            with self.subTest(name):
                self.world(rows=graph)
                done = self.qualify()
                if blocked:
                    self.assertEqual(self.declined(done), "stack")
                    self.assertIn("#11", done.stdout)
                else:
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class QualifyPinTest(AutomergeCase):
    def test_pin_source_per_caller_and_the_no_head_cases(self):
        no_qualified = "0:#12: checks passed"
        no_current = "1:#12: no current head (gh pr view failed)"
        failed = f"1:#12: not qualified at {OTHER} (ci-wait.py exited 1)"
        # caller, requireChecks, checks, recorded head, outcome: a pin or a class
        rows = [
            ("open-pr", "true", PASS, HEAD, OTHER),
            ("open-pr", "true", PASS, None, OTHER),
            ("batch", "true", PASS, HEAD, HEAD),
            ("babysit", "true", PASS, HEAD, HEAD),
            ("open-pr", "false", "none", HEAD, HEAD),
            ("batch", "true", PASS, None, "no-head"),
            ("babysit", "false", "none", None, "no-head"),
            ("open-pr", "false", "none", None, "no-head"),
            ("open-pr", "true", no_qualified, HEAD, "no-head"),
            ("open-pr", "true", no_current, HEAD, "no-head"),
            ("batch", "true", no_current, HEAD, "no-head"),
            ("batch", "true", failed, HEAD, "checks-failed"),
            ("open-pr", "true", failed, None, "checks-failed"),
            ("open-pr", "true", "124:#12: pending", None, "checks-pending"),
            ("open-pr", "true", "5:#12: checks not judged", None, "checks-failed"),
        ]
        for caller, require, checks, head, outcome in rows:
            with self.subTest(caller=caller, require=require, checks=checks, head=head):
                self.world(require=require, head=head)
                done = self.qualify(caller=caller, checks=checks)
                if outcome in (HEAD, OTHER):
                    self.assertEqual((done.returncode, done.stdout), (0, f"qualified #12 {outcome}\n"), done.stderr)
                else:
                    self.assertEqual(self.declined(done), outcome)

    def test_a_non_zero_checks_exit_is_never_passing_evidence(self):
        not_qualified = f"#12: not qualified at {OTHER} (checks still pending after 300s)"
        # caller, checks, recorded head, class
        rows = [
            ("batch", "124:" + not_qualified, HEAD, "checks-pending"),
            ("batch", "5:#12: checks not judged", HEAD, "checks-failed"),
            ("babysit", "42:#12: ci-wait.py exited 42", HEAD, "checks-failed"),
            ("open-pr", "124:" + not_qualified, HEAD, "checks-pending"),
            ("open-pr", "124:" + not_qualified, None, "checks-pending"),
        ]
        for caller, checks, head, cls in rows:
            with self.subTest(caller=caller, checks=checks, head=head):
                self.world(head=head)
                done = self.qualify(caller=caller, checks=checks)
                self.assertEqual(self.declined(done), cls)
                self.assertEqual(done.stdout, self.decline(cls, checks.split(":", 1)[1], head))


class QualifyDeclineTest(AutomergeCase):
    def test_repeat_rule_holds_back_a_logged_line_by_class_and_recorded_head(self):
        failed = "7:#12: not qualified (ci-wait.py exited 7)"
        pending = "124:#12: pending"
        no_current = "1:#12: no current head (gh pr view failed)"
        # step, recorded head, graph rows, qualify kwargs, prints
        steps = [
            ("first checks-failed", HEAD, ROWS, {"checks": failed}, True),
            ("checks-failed at the same head", HEAD, ROWS, {"checks": failed}, False),
            ("checks-failed at a new head", NEW, ROWS, {"checks": failed}, True),
            ("checks-pending after checks-failed", NEW, ROWS, {"checks": pending}, True),
            ("checks-pending at another head", HEAD, ROWS, {"checks": pending}, False),
            ("stack", HEAD, BLOCKED, {}, True),
            ("stack at another head", NEW, BLOCKED, {}, False),
            ("no-head", None, ROWS, {}, True),
            ("no-head at a recorded head", HEAD, ROWS, {"checks": no_current}, False),
            ("gate for open-pr", HEAD, ROWS, {"gate": "fail", "caller": "open-pr"}, True),
            ("gate for open-pr again, its pin elsewhere", HEAD, ROWS, {"gate": "fail", "caller": "open-pr"}, False),
        ]
        for name, head, rows, args, prints in steps:
            with self.subTest(name):
                self.checkpoint(head)
                self.graph(rows)
                done = self.qualify(**args)
                self.assertEqual(done.returncode, 3, done.stderr)
                self.assertEqual(bool(done.stdout), prints, done.stdout)
                if prints:
                    self.assertEqual(done.stdout.rstrip().endswith(f" head {head}") if head
                                     else " head " not in done.stdout, True, done.stdout)
                    self.logged("09:01 " + done.stdout.strip())

    def test_a_later_merged_line_lets_the_same_decline_print_again(self):
        self.logged("09:01 needs-you: #12 not auto-merged: gate head " + HEAD)
        self.assertEqual(self.qualify(gate="fail").stdout, "")
        self.logged("09:30 resolved: PR #12 reports/pr-12-stale-body-1.md (merged)")
        done = self.qualify(gate="fail")
        self.assertEqual(done.returncode, 3)
        self.assertEqual(done.stdout, f"needs-you: #12 not auto-merged: gate head {HEAD}\n")

    def test_a_detail_ending_in_a_head_is_dropped_as_merge_sh_decline_drops_it(self):
        checks = "7:#12: ci failed head deadbee"
        want = self.decline("checks-failed", checks.split(":", 1)[1])
        done = self.qualify(checks=checks)
        self.assertEqual(done.stdout, want)
        self.assertEqual(want.splitlines()[0], f"needs-you: #12 not auto-merged: checks-failed head {HEAD}")
        self.logged("09:01 " + want.splitlines()[0])
        held = self.qualify(checks=checks)
        self.assertEqual(held.returncode, 3)
        self.assertEqual(held.stdout, self.decline("checks-failed", checks.split(":", 1)[1]))
        self.assertRegex(held.stdout, r"\Aissue: #12 decline detail dropped[^\n]*\n\Z")

    def test_never_readies_or_merges_and_a_repeat_call_gives_the_same_output(self):
        for name, stale in (("qualifies", False), ("declines on a stale body", True)):
            with self.subTest(name):
                self.world()
                if stale:
                    self.stale_file()
                before = self.snapshot()
                first, second = self.qualify(), self.qualify()
                self.assertEqual((first.returncode, first.stdout), (second.returncode, second.stdout))
                self.assertEqual(self.snapshot(), before)
                self.assertEqual([c[:2] for c in self.gh_calls() if c[:2] in (["pr", "ready"], ["pr", "merge"])], [])

    def snapshot(self):
        out = {}
        for top, _, names in os.walk(self.s.factory):
            for name in names:
                path = os.path.join(top, name)
                if path != self.log:
                    out[path] = read(path)
        return out


class OpenTest(AutomergeCase):
    def open(self):
        return self.s.run("scripts/merge.py", "open", self.s.project)

    def test_lists_each_open_latest_decline_by_pr_number(self):
        self.graph([("ENG-4", "", "integrated", "14"), ("ENG-2", "", "in_review", "12")])
        self.logged("09:01 needs-you: #12 not auto-merged: gate x",
                    "09:02 needs-you: #13 not auto-merged: stack y",
                    "09:03 needs-you: #14 not auto-merged: risk z",
                    "09:04 needs-you: #16 not auto-merged: risk old",
                    "09:05 needs-you: #9 not auto-merged: no-head")
        self.logged("10:00 resolved: PR #13 unsaved (merged)",
                    "10:01 resolved: PR #16 reports/pr-16-stale-body-1.md (closed)",
                    "10:02 needs-you: #16 not auto-merged: gate reopened",
                    "10:03 needs-you: PR #15 body rewrite unsaved (next.sh exit 1): x",
                    name="run-20261220-1000.md")
        want = ["open #9 needs-you: #9 not auto-merged: no-head",
                "open #12 needs-you: #12 not auto-merged: gate x",
                "open #16 needs-you: #16 not auto-merged: gate reopened"]
        for checkpoint in ({"openPRs": {}}, {"openPRs": {"13": {"headSha": HEAD}, "15": {}}}):
            with self.subTest(checkpoint=checkpoint):
                self.write(os.path.join(self.s.project, "checkpoint.json"), json.dumps(checkpoint))
                done = self.open()
                self.assertEqual((done.returncode, done.stdout.splitlines()), (0, want), done.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_prints_the_later_line_from_needs_you_on(self):
        self.logged("09:01 needs-you: #12 not auto-merged: gate x",
                    "09:02 needs-you: #13 not auto-merged: stack y head " + HEAD)
        self.logged("- seen needs-you: #12 not auto-merged: stack  y   ",
                    "needs-you: #13 not auto-merged: stack y head " + HEAD, name="run-20261220-1000.md")
        done = self.open()
        self.assertEqual(done.stdout.splitlines(), ["open #12 needs-you: #12 not auto-merged: stack  y",
                                                    f"open #13 needs-you: #13 not auto-merged: stack y head {HEAD}"])

    def test_exit_0_for_none_and_2_for_an_unreadable_graph(self):
        done = self.open()
        self.assertEqual((done.returncode, done.stdout), (0, ""))
        self.logged("09:01 needs-you: #12 not auto-merged: gate x")
        self.graph([], extra="| ENG-9 | x | y |\n")
        done = self.open()
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("TASK-GRAPH.md", done.stderr)

    def test_an_archived_row_counts_only_when_integrated(self):
        archive = os.path.join(self.s.project, "ARCHIVE.md")
        self.graph([("ENG-2", "", "in_review", "12")])
        self.logged("09:03 needs-you: #14 not auto-merged: risk z")
        listed = (0, "open #14 needs-you: #14 not auto-merged: risk z\n")
        for case, status, extra, want in (
                ("integrated", "integrated", "", (0, "")),
                ("not integrated", "in_review", "", listed),
                ("missing", None, "", listed),
                ("malformed", "integrated", "| ENG-9 | x | y |\n", (2, "")),
                ("a directory", "dir", "", (2, ""))):
            with self.subTest(case):
                if os.path.isdir(archive):
                    os.rmdir(archive)
                elif os.path.exists(archive):
                    os.remove(archive)
                if status == "dir":
                    os.makedirs(archive)
                elif status:
                    self.graph([("ENG-4", "", status, "14")], extra=extra, name="ARCHIVE.md")
                done = self.open()
                self.assertEqual((done.returncode, done.stdout), want, done.stderr)
                if want[0] == 2:
                    self.assertIn("ARCHIVE.md", done.stderr)

    def test_usage_lists_qualify_and_open(self):
        done = self.s.run("scripts/merge.py")
        self.assertEqual(done.returncode, 2)
        self.assertIn("merge.py qualify <host/owner/repo> <pr> <project-dir>", done.stderr)
        self.assertIn("merge.py open <project-dir>", done.stderr)


class CallChainTest(AutomergeCase):
    """The open-PR pass order: checks-evidence.py, its exit and line as qualify's <checks>, then
    merge.py run at qualify's pin, against one gh stub."""

    def chain_stub(self, checks="exit 0"):
        path = os.path.join(self.s.root, "bin", "gh")
        meta = shlex.quote(json.dumps({"title": "feat: chain", "body": pr_body(risk="**low** - prose"),
                                       "head": {"sha": NEW}}))
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    'case "$1 $2 $*" in\n'
                    f"  'pr checks'*) {checks} ;;\n"
                    f"  'api '*) printf '%s\\n' {meta} ;;\n"
                    "  'pr ready'*|'pr merge'*) exit 0 ;;\n"
                    f"  *headRefOid*) echo {NEW} ;;\n"
                    "  *baseRefName*) echo main ;;\n"
                    f"  'pr view'*) printf '%s\\n' {meta} ;;\n"
                    "  *) exit 0 ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        self.write(os.path.join(self.s.factory, "REPO.md"),
                   "---\nhost: github.com\nbaseBranch: main\nautoMerge:\n  maxMergeRisk: high\n"
                   "  requireChecks: true\n---\n")
        self.write(os.path.join(self.s.project, "PROJECT.md"), "---\nslug: test\nidPrefix: ENG\n---\n")
        self.write(os.path.join(self.s.project, "tickets", "ENG-2-x.md"),
                   "# ENG-2: chain\n\n- **Type**: Chore\n- **Source**: chain test\n")
        self.write(os.path.join(self.s.project, "TASK-GRAPH.md"), "# Task graph\n\n" + GRAPH_HEADER +
                   "| ENG-2 | x | none | | scripts | low | ENG-1 | | b | | in_review | 0 | 12 | tickets/ENG-2-x.md |\n"
                   "| ENG-1 | x | none | | scripts | low | | | b | | integrated | 0 | 11 | |\n")

    def evidence(self, *bound):
        done = self.s.run("scripts/checks-evidence.py", REPO, "12", HEAD, self.s.project, *bound)
        return "%d:%s" % (done.returncode, done.stdout.strip())

    def test_the_pin_merge_py_run_gets_is_qualifys_pin_from_the_live_head(self):
        self.chain_stub()
        checks = self.evidence()
        self.assertTrue(checks.startswith("0:"), checks)
        done = self.qualify(caller="open-pr", checks=checks)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "qualified #12 %s\n" % NEW)
        pin = done.stdout.split()[-1]
        done = self.s.run("scripts/merge.py", "run", REPO, "12", self.s.project, "squash", pin, "false", "")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines()[0], "merged #12 at %s" % NEW)
        merge = [c for c in self.gh_calls() if c[:2] == ["pr", "merge"]]
        self.assertEqual(merge[0][merge[0].index("--match-head-commit") + 1], NEW)

    def test_checks_pending_at_the_bound_declines_with_no_merge_call(self):
        self.chain_stub(checks="exec sleep 30")
        checks = self.evidence("1")
        self.assertTrue(checks.startswith("124:"), checks)
        done = self.qualify(caller="open-pr", checks=checks)
        self.assertEqual(self.declined(done), "checks-pending")
        self.assertFalse([c for c in self.gh_calls() if c[:2] in (["pr", "merge"], ["pr", "ready"])])


if __name__ == "__main__":
    unittest.main()

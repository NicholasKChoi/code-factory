import json
import os
import shlex
import shutil
import stat

from fixture import PLUGIN_ROOT
from test_merge_message import GRAPH_HEADER, REPO, TITLE, TRAILER, MergeMessageCase

PIN = "a" * 40
OTHER = "b" * 40
NEW = "c" * 40
TIP = "d" * 40


class MergeRunTest(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.py"
        self.repo_md("baseBranch: main")
        self.stub(title=TITLE)

    def repo_md(self, line):
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write("---\nhost: github.com\n%s\n---\n" % line)

    def stub(self, ready=0, merge=0, head=PIN, title=TITLE, base="main"):
        """A gh that logs each call's arguments (unit-separated) and answers by subcommand; base None
        fails the PR base read."""
        super().stub_gh(title=title)
        path = os.path.join(self.s.root, "bin", "gh")
        base_answer = "exit 1" if base is None else f"echo {base}"
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    'case "$1 $2 $*" in\n'
                    f"  'pr ready'*) [ {ready} = 0 ] || echo 'not allowed to ready' >&2; exit {ready} ;;\n"
                    f"  'pr merge'*) [ {merge} = 0 ] || echo 'head commit mismatch' >&2; exit {merge} ;;\n"
                    f"  *headRefOid*) echo {head} ;;\n"
                    f"  *baseRefName*) {base_answer} ;;\n"
                    f"  *) cat {shlex.quote(self.view)} ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def all_calls_args(self):
        return [line.rstrip("\x1f").split("\x1f") for line in self.gh_calls()]

    def calls_args(self):
        """Every call but the PR base read, which the base-branch tests check on their own."""
        return [c for c in self.all_calls_args() if "baseRefName" not in c]

    def run_merge(self, method="squash", admin="false", *trailer, pin=PIN):
        return self.s.run(self.script, "run", REPO, "12", self.s.project, method, pin, admin, *trailer)

    def test_merges_at_the_pin_with_subject_and_body_as_single_arguments(self):
        done = self.run_merge("squash", "true", TRAILER)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"merged #12 at {PIN}"])
        merge = [c for c in self.calls_args() if c[:2] == ["pr", "merge"]][0]
        self.assertIn("--squash", merge)
        self.assertEqual(merge[merge.index("--match-head-commit") + 1], PIN)
        self.assertIn("--admin", merge)
        self.assertEqual(merge[merge.index("--subject") + 1], TITLE)
        body = merge[merge.index("--body-file") + 1]
        self.assertFalse(os.path.exists(body), "clean removes the body file")
        self.assertEqual([c[:2] for c in self.calls_args()][1:], [["pr", "ready"], ["pr", "merge"]])

    def test_title_with_shell_metacharacters_reaches_gh_as_text(self):
        title = "fix: `rm -rf` $HOME \"quoted\" it's"
        self.stub(title=title)
        done = self.run_merge()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        merge = [c for c in self.calls_args() if c[:2] == ["pr", "merge"]][0]
        self.assertEqual(merge[merge.index("--subject") + 1], title)

    def test_rebase_passes_no_subject_or_body(self):
        done = self.run_merge("rebase")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        merge = [c for c in self.calls_args() if c[:2] == ["pr", "merge"]][0]
        self.assertNotIn("--subject", merge)
        self.assertNotIn("--body-file", merge)
        self.assertNotIn("--admin", merge)

    def test_ready_failure_runs_no_merge_and_cleans(self):
        self.stub(ready=1)
        done = self.run_merge()
        self.assertEqual(done.returncode, 3)
        self.assertEqual(done.stdout.splitlines(),
                         ["declined #12 merge-failed: gh pr ready: not allowed to ready"])
        self.assertNotIn(["pr", "merge"], [c[:2] for c in self.calls_args()])
        self.assertEqual(self.bodies(), [])

    def test_merge_failure_names_a_moved_head_and_cleans(self):
        self.stub(merge=1, head=OTHER)
        done = self.run_merge()
        self.assertEqual(done.returncode, 3)
        self.assertEqual(done.stdout.splitlines(),
                         [f"declined #12 merge-failed: gh pr merge: head commit mismatch; "
                          f"head moved from {PIN} to {OTHER}"])
        self.assertEqual(self.bodies(), [])
        self.assertEqual(sum(c[:2] == ["pr", "merge"] for c in self.calls_args()), 1, "no retry")

    def test_merge_failure_at_the_same_head_adds_no_head_note(self):
        self.stub(merge=1)
        done = self.run_merge()
        self.assertEqual(done.stdout.strip(), "declined #12 merge-failed: gh pr merge: head commit mismatch")

    def test_merge_failure_at_a_head_the_short_pin_abbreviates_adds_no_head_note(self):
        self.stub(merge=1, head=PIN)
        done = self.run_merge(pin=PIN[:7])
        self.assertEqual(done.stdout.splitlines(), ["declined #12 merge-failed: gh pr merge: head commit mismatch"])

    def test_silent_prepare_and_clean_failures_name_merge_message_py(self):
        scripts = os.path.join(self.s.root, "scripts")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), scripts, ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(scripts, "merge-message.py"), "w") as f:
            f.write("import os, sys\nsys.exit(int(os.environ['STUB_' + sys.argv[1].upper()]))\n")
        clean_failed = "issue: merge-message.py clean failed"
        # prepare exit, clean exit, ready exit, exit, stdout lines
        rows = [
            ("5", "0", 0, 3, ["declined #12 merge-failed: merge-message.py prepare exited 5"]),
            ("0", "1", 0, 0, [f"merged #12 at {PIN}", clean_failed]),
            ("0", "1", 1, 3, ["declined #12 merge-failed: gh pr ready: not allowed to ready", clean_failed]),
        ]
        for prepare, clean, ready, code, lines in rows:
            with self.subTest(prepare=prepare, clean=clean, ready=ready):
                self.stub(ready=ready)
                done = self.s.run(os.path.join(scripts, "merge.py"), "run", REPO, "12", self.s.project, "squash",
                                  PIN, "false", env={"STUB_PREPARE": prepare, "STUB_CLEAN": clean})
                self.assertEqual((done.returncode, done.stdout.splitlines()), (code, lines), done.stderr)

    def test_prepare_failure_runs_no_ready(self):
        with open(self.view, "w") as f:
            f.write("{}")
        done = self.run_merge()
        self.assertEqual(done.returncode, 3)
        self.assertRegex(done.stdout, r"^declined #12 merge-failed: #12: PR read failed")
        self.assertEqual([c[:2] for c in self.calls_args()], [["pr", "view"]])

    def test_usage_errors_make_no_gh_call(self):
        for args in (("squash", "xyz", "false"), ("squash", PIN, "yes"), ("fast", PIN, "false")):
            done = self.s.run(self.script, "run", REPO, "12", self.s.project, *args)
            self.assertEqual(done.returncode, 2, args)
        self.assertEqual(self.gh_calls(), [])

    def test_a_pr_not_based_on_base_branch_is_declined_before_ready(self):
        # name, PR base (None: the read fails), REPO.md frontmatter line (None: no REPO.md), detail
        rows = [
            ("based on its parent's branch", "eng-1-parent", "baseBranch: main",
             "PR base eng-1-parent is not baseBranch main"),
            ("base read fails", None, "baseBranch: main", "PR base read failed"),
            ("no baseBranch line", "main", "repo: owner/repo", "no baseBranch in REPO.md"),
            ("empty baseBranch", "main", 'baseBranch: ""   # unset', "no baseBranch in REPO.md"),
            ("baseBranch indented", "main", "  baseBranch: main", "no baseBranch in REPO.md"),
            ("no REPO.md", "main", None, "no baseBranch in REPO.md"),
        ]
        for name, base, line, detail in rows:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                if line is None:
                    os.remove(os.path.join(self.s.factory, "REPO.md"))
                else:
                    self.repo_md(line)
                self.stub(base=base)
                done = self.run_merge()
                self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
                self.assertEqual(done.stdout.splitlines(), [f"declined #12 merge-failed: {detail}"])
                self.assertEqual([c[:2] for c in self.calls_args()], [["pr", "view"]], "no ready, no merge")
                self.assertEqual(self.bodies(), [])

    def test_a_pr_based_on_a_quoted_base_branch_is_read_before_ready_and_merges(self):
        self.repo_md('baseBranch: "trunk"   # the base')
        self.stub(base="trunk")
        done = self.run_merge()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"merged #12 at {PIN}"])
        calls = self.all_calls_args()
        read = calls.index(["pr", "view", "12", "--repo", REPO, "--json", "baseRefName", "-q", ".baseRefName"])
        self.assertLess(read, calls.index(next(c for c in calls if c[:2] == ["pr", "ready"])))


class MergeDeclineTest(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.py"

    def log(self, name, *lines):
        with open(os.path.join(self.reports, name), "a") as f:
            f.write("".join(line + "\n" for line in lines))

    def decline(self, cls, *detail):
        done = self.s.run(self.script, "decline", self.s.project, "12", cls, *detail)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def test_first_decline_is_logged_with_its_detail(self):
        self.assertEqual(self.decline("risk", "medium > low"),
                         "needs-you: #12 not auto-merged: risk medium > low")

    def test_same_class_in_a_later_log_is_not_repeated(self):
        self.log("run-20261117-0900.md", "09:01 needs-you: #12 not auto-merged: stack #11 open")
        self.assertEqual(self.decline("stack", "#11 still open"), "")
        self.assertEqual(self.decline("checks-failed"), "needs-you: #12 not auto-merged: checks-failed")

    def test_latest_line_across_logs_decides(self):
        self.log("run-20261117-0900.md", "09:01 needs-you: #12 not auto-merged: stack x")
        self.log("run-20261118-0900.md", "09:01 needs-you: #12 not auto-merged: risk y")
        self.assertEqual(self.decline("risk"), "")
        self.assertNotEqual(self.decline("stack"), "")

    def test_a_later_close_resets_the_rule(self):
        self.log("run-20261117-0900.md", "09:01 needs-you: #12 not auto-merged: gate x",
                 "09:30 resolved: PR #12 unsaved (closed)")
        self.assertNotEqual(self.decline("gate"), "")

    def test_other_prs_and_unreadable_classes(self):
        self.log("run-20261117-0900.md", "09:01 needs-you: #120 not auto-merged: gate x")
        self.assertNotEqual(self.decline("gate"), "")
        self.log("run-20261117-0900.md", "09:02 needs-you: #12 not auto-merged:")
        self.assertNotEqual(self.decline("gate"), "")

    def test_unknown_class_is_a_usage_error(self):
        for cls in ("flaky", "no-green"):
            with self.subTest(cls):
                done = self.s.run(self.script, "decline", self.s.project, "12", cls)
                self.assertEqual(done.returncode, 2)
                self.assertIn(f"unknown class: {cls}", done.stderr)
                self.assertEqual(done.stdout, "")


class MergeDeclineHeadTest(MergeMessageCase):
    """The trailing head argument, the dropped head-ending detail, and the repeat rule's head check."""

    log = MergeDeclineTest.log

    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.py"

    def lines(self, cls, detail="", *head):
        done = self.s.run(self.script, "decline", self.s.project, "12", cls, detail, *head)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def fresh_log(self, *lines):
        for name in os.listdir(self.reports):
            if name.startswith("run-"):
                os.remove(os.path.join(self.reports, name))
        if lines:
            self.log("run-20261128-0900.md", *lines)

    def test_a_head_ends_the_line(self):
        self.assertEqual(self.lines("risk", "medium > low", PIN[:7]),
                         ["needs-you: #12 not auto-merged: risk medium > low head " + PIN[:7]])
        self.assertEqual(self.lines("checks-pending", "", PIN),
                         ["needs-you: #12 not auto-merged: checks-pending head " + PIN])
        self.assertEqual(self.lines("gate", "x", ""), ["needs-you: #12 not auto-merged: gate x"])

    def test_a_head_that_is_not_7_to_40_hex_digits_is_a_usage_error(self):
        for head in ("xyz1234", "abc12", "a" * 41, "ABCDEF1", "abc 1234"):
            with self.subTest(head):
                done = self.s.run(self.script, "decline", self.s.project, "12", "risk", "x", head)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn("bad head", done.stderr)

    def test_head_moved_detail_is_kept(self):
        detail = "gh pr merge: mismatch; head moved from %s to %s" % (PIN, OTHER)
        self.assertEqual(self.lines("merge-failed", detail),
                         ["needs-you: #12 not auto-merged: merge-failed " + detail])

    def test_a_detail_ending_in_a_head_is_dropped_with_an_issue_line(self):
        for detail in ("x head deadbee", "head " + OTHER, "x head deadbee  "):
            for head in ((), (PIN,)):
                with self.subTest(detail=detail, head=head):
                    self.fresh_log()
                    want = self.lines("risk", "", *head)
                    got = self.lines("risk", detail, *head)
                    self.assertEqual(got[0], want[0])
                    self.assertEqual(len(got), 2, got)
                    self.assertRegex(got[1], r"^issue: #12 .*detail dropped")
        self.fresh_log("09:01 needs-you: #12 not auto-merged: checks-pending x")
        got = self.lines("checks-pending", "x head deadbee")
        self.assertRegex("\n".join(got), r"\Aissue: #12 [^\n]*detail dropped[^\n]*\Z")

    def test_a_detail_with_a_head_not_at_its_end_is_kept(self):
        for detail in ("head deadbee moved", "xhead deadbee", "head deadbe"):
            with self.subTest(detail):
                self.assertEqual(self.lines("risk", detail), ["needs-you: #12 not auto-merged: risk " + detail])

    def test_a_gate_line_with_the_old_stale_body_script_name_is_read_like_the_new_one(self):
        for script in ("stale-body.sh", "stale-body.py"):
            with self.subTest(script=script):
                self.fresh_log(f"09:01 needs-you: #12 not auto-merged: gate {script} check exited 7 head " + PIN)
                self.assertEqual(self.lines("gate", "stale-body.py check exited 7", PIN), [])
                self.assertEqual(self.lines("gate", "stale-body.py check exited 7", OTHER),
                                 ["needs-you: #12 not auto-merged: gate stale-body.py check exited 7 head " + OTHER])

    def test_repeat_rule_compares_heads_for_final_classes_and_checks_failed_only(self):
        # class, latest line's reason, head argument (None: none), prints
        rows = []
        for cls in ("stack", "no-head", "checks-pending", "merge-failed"):
            rows += [(cls, cls + " x head " + PIN, OTHER, False), (cls, cls + " x", OTHER, False)]
        for cls in ("risk", "gate", "stale-body", "checks-failed"):
            rows += [
                (cls, cls + " x head " + PIN, OTHER, True),
                (cls, cls + " x", OTHER, True),
                (cls, cls + " x head " + PIN, PIN, False),
                (cls, cls + " x head " + PIN[:7], PIN, False),
                (cls, cls + " x head " + PIN, PIN[:7], False),
                (cls, cls + " x head " + PIN, None, False),
                (cls, cls + " x", None, False),
            ]
        for cls, reason, head, prints in rows:
            with self.subTest(reason=reason, head=head):
                self.fresh_log("09:01 needs-you: #12 not auto-merged: " + reason)
                got = self.lines(cls, "y", *(() if head is None else (head,)))
                self.assertEqual(got != [], prints, got)
                if prints:
                    self.assertTrue(got[0].endswith(" head " + head), got)


DECLINED = "09:01 needs-you: #12 not auto-merged: checks-failed ci red head " + PIN
FORBIDDEN = (["pr", "merge"], ["pr", "ready"], ["pr", "create"], ["pr", "close"])


class MergeRefreshTest(MergeMessageCase):
    """merge.py refresh over a fake gh: PR #12 declined checks-failed at PIN, base main moved to TIP."""

    log = MergeDeclineTest.log

    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.py"
        self.rows(("ENG-091", "none", "in_review", "12"))
        self.log("run-20261128-0900.md", DECLINED)
        self.checkpoint = os.path.join(self.s.project, "checkpoint.json")
        self.write_checkpoint({"lastBaseSha": "e" * 40,
                               "openPRs": {"12": {"headSha": PIN, "rerunTally": 2}, "13": {"headSha": OTHER}}})
        self.stub()

    def rows(self, *rows):
        """rows: (id, milestone, status, pr) or (id, milestone, status, pr, dependsOn)."""
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "w") as f:
            f.write("# Task graph\n\n" + GRAPH_HEADER)
            for tid, milestone, status, pr, *deps in rows:
                f.write(f"| {tid} | x | {milestone} | | scripts | high | {''.join(deps)} | | b | | {status} | 0 | {pr} "
                        "| t.md |\n")

    def write_checkpoint(self, data):
        with open(self.checkpoint, "w") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def read_checkpoint(self):
        with open(self.checkpoint) as f:
            return json.load(f)

    def stub(self, view=None, compare=None, put=0, polled=NEW):
        """A gh that logs each call's arguments (unit-separated). view and compare: the JSON answers
        (False: the call fails); put: the update-branch exit; polled: the head the later reads print."""
        view = {"state": "OPEN", "headRefOid": PIN, "baseRefName": "main"} if view is None else view
        compare = {"behind_by": 3, "ahead_by": 1} if compare is None else compare
        answers = {}
        for name, value in (("view", view), ("compare", compare)):
            path = os.path.join(self.s.root, "gh-" + name)
            with open(path, "w") as f:
                f.write("" if value is False else json.dumps(value))
            answers[name] = ("echo 'HTTP 404: Not Found' >&2; exit 1" if value is False
                             else "cat " + shlex.quote(path))
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    'case "$*" in\n'
                    f"  *update-branch*) [ {put} = 0 ] || echo 'merge conflict between base and head' >&2;"
                    f" exit {put} ;;\n"
                    f"  *compare/*) {answers['compare']} ;;\n"
                    f"  *state,headRefOid,baseRefName*) {answers['view']} ;;\n"
                    f"  *headRefOid*) echo {polled} ;;\n"
                    "  *) exit 99 ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def gh_args(self):
        return [line.rstrip("\x1f").split("\x1f") for line in self.gh_calls()]

    def puts(self):
        return [c for c in self.gh_args() if "PUT" in c]

    def snapshot(self):
        """Every file under the project dir with its bytes."""
        files = {}
        for root, _, names in os.walk(self.s.project):
            for name in names:
                with open(os.path.join(root, name), "rb") as f:
                    files[os.path.relpath(os.path.join(root, name), self.s.project)] = f.read()
        return files

    def refresh(self, *args, tip=TIP, env=None):
        if os.path.exists(self.calls):
            os.remove(self.calls)
        args = args or (REPO, "12", self.s.project, "main", tip)
        done = self.s.run(self.script, "refresh", *args, env={
            "CODE_FACTORY_REFRESH_READS": "3", "CODE_FACTORY_REFRESH_INTERVAL": "0", **(env or {})})
        for call in self.gh_args():
            self.assertNotIn(call[:2], FORBIDDEN, call)
        return done

    def assert_skip(self, done):
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)

    def assert_failed(self, done, reason):
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
        self.assertRegex(done.stdout, r"^refresh: #12 failed at %s: .*%s" % (TIP, reason))

    def test_a_behind_head_gets_one_update_branch_put_and_the_new_head_is_recorded(self):
        done = self.refresh()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), [f"refresh: #12 pushed at {TIP} head {NEW}"])
        self.assertEqual(self.puts(), [["api", "--hostname", "github.com", "-X", "PUT",
                                        "repos/owner/repo/pulls/12/update-branch",
                                        "-f", "expected_head_sha=" + PIN]])
        compare = [c for c in self.gh_args() if c[:1] == ["api"] and "PUT" not in c]
        self.assertEqual(compare, [["api", "--hostname", "github.com", f"repos/owner/repo/compare/{TIP}...{PIN}"]])
        self.assertEqual(self.read_checkpoint(), {
            "lastBaseSha": "e" * 40, "openPRs": {"12": {"headSha": NEW, "rerunTally": 2}, "13": {"headSha": OTHER}}})
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write("---\nautoMerge:\n  maxMergeRisk: high\n---\n")
        picked = self.s.run("scripts/next.py", self.s.project, env={"CODE_FACTORY_DRIVE_PASS": "1"})
        self.assertIn("pick: merge", picked.stdout.splitlines(), picked.stderr)
        self.assertRegex(picked.stdout, r"(?m)^why: .*#12 checks-failed")

    def test_selection_checks_row_and_decline_before_any_gh_call(self):
        # name, graph rows, run-log lines replacing the decline
        one = [("ENG-091", "none", "in_review", "12")]
        rows = [
            ("no row", [("ENG-091", "none", "in_review", "120")], None),
            ("two rows", one + [("ENG-092", "none", "in_review", "12")], None),
            ("row with a live dependent", one + [("ENG-092", "M1", "in_review", "13", "ENG-091")], None),
            ("tested row", [("ENG-091", "none", "tested", "12")], None),
            ("no decline", one, []),
            ("resolved", one, [DECLINED, "09:30 resolved: PR #12 ENG-091 (closed)"]),
            ("checks-pending", one, ["09:01 needs-you: #12 not auto-merged: checks-pending x head " + PIN]),
            ("other class after checks-failed", one,
             [DECLINED, "09:02 needs-you: #12 not auto-merged: risk x head " + PIN]),
            ("checks-failed carrying no head", one, ["09:01 needs-you: #12 not auto-merged: checks-failed ci red"]),
        ]
        for name, graph, lines in rows:
            with self.subTest(name):
                self.rows(*graph)
                if lines is not None:
                    os.remove(os.path.join(self.reports, "run-20261128-0900.md"))
                    self.log("run-20261128-0900.md", *lines)
                before = self.snapshot()
                done = self.refresh()
                self.assert_skip(done)
                self.assertEqual(self.gh_args(), [])
                self.assertEqual(self.snapshot(), before)
                self.rows(*one)
                os.remove(os.path.join(self.reports, "run-20261128-0900.md"))
                self.log("run-20261128-0900.md", DECLINED)
        self.rows(("ENG-091", "none", "awaiting_merge", "12"))
        done = self.refresh()
        self.assertEqual(len(self.puts()), 1, "an awaiting_merge row is refreshed: " + done.stdout + done.stderr)

    def test_a_milestone_row_is_refreshed_unless_a_live_row_with_a_pr_depends_on_it(self):
        row = ("ENG-091", "M1", "in_review", "12")
        # name, graph rows, PUTs sent
        rows = [
            ("milestone in_review", [row], 1),
            ("milestone awaiting_merge", [("ENG-091", "M1", "awaiting_merge", "12")], 1),
            ("dependent with a pr", [row, ("ENG-092", "M1", "in_review", "13", "ENG-091")], 0),
            ("dependent among several deps", [row, ("ENG-092", "M1", "tested", "13", "ENG-090, ENG-091")], 0),
            ("dependent integrated", [row, ("ENG-092", "M1", "integrated", "13", "ENG-091")], 1),
            ("dependent superseded", [row, ("ENG-092", "M1", "superseded", "13", "ENG-091")], 1),
            ("dependent discarded", [row, ("ENG-092", "M1", "discarded", "13", "ENG-091")], 1),
            ("dependent with no pr", [row, ("ENG-092", "M1", "ready", "", "ENG-091")], 1),
            ("row depending on another id", [row, ("ENG-092", "M1", "in_review", "13", "ENG-0910")], 1),
        ]
        for name, graph, puts in rows:
            with self.subTest(name):
                self.rows(*graph)
                self.write_checkpoint({"openPRs": {"12": {"headSha": PIN}}})
                self.assertEqual(self.read_checkpoint()["openPRs"]["12"]["headSha"], PIN)
                before = self.snapshot()
                done = self.refresh()
                self.assertEqual(len(self.puts()), puts, done.stdout + done.stderr)
                if puts:
                    self.assertEqual(done.stdout.splitlines(), [f"refresh: #12 pushed at {TIP} head {NEW}"])
                    self.assertEqual(self.read_checkpoint()["openPRs"]["12"]["headSha"], NEW)
                else:
                    self.assert_skip(done)
                    self.assertIn("ENG-092", done.stderr)
                    self.assertEqual(self.gh_args(), [])
                    self.assertEqual(self.snapshot(), before)

    def test_no_put_for_a_closed_pr_another_base_or_a_head_not_behind(self):
        rows = [
            ("closed", {"state": "CLOSED", "headRefOid": PIN, "baseRefName": "main"}, None),
            ("another base", {"state": "OPEN", "headRefOid": PIN, "baseRefName": "eng-1-parent"}, None),
            ("not behind", None, {"behind_by": 0, "ahead_by": 2}),
        ]
        for name, view, compare in rows:
            with self.subTest(name):
                self.stub(view=view, compare=compare)
                before = self.snapshot()
                self.assert_skip(self.refresh())
                self.assertEqual(self.puts(), [])
                self.assertEqual(self.snapshot(), before)

    def test_a_failed_refresh_at_the_same_base_tip_blocks_only_that_tip(self):
        failed = "10:00 refresh: #12 failed at %s: gh api update-branch: merge conflict"
        # name, refresh lines after the decline, base tip of the call, PUT sent
        rows = [
            ("failed at the tip", [failed % TIP], TIP, False),
            ("failed at the tip, called abbreviated", [failed % TIP], TIP[:7], False),
            ("failed at the abbreviated tip", [failed % TIP[:9]], TIP, False),
            ("failed at another tip", [failed % ("e" * 40)], TIP, True),
            ("pushed after the failure", [failed % TIP, f"10:30 refresh: #12 pushed at {TIP} head {PIN}"], TIP, True),
            ("recorded after the failure", [failed % TIP, f"10:30 refresh: #12 recorded at {TIP} head {PIN}"],
             TIP, True),
            ("another PR's failure", [failed.replace("#12", "#123") % TIP], TIP, True),
            ("failure after a pushed line", [f"10:30 refresh: #12 pushed at {TIP} head {PIN}", failed % TIP],
             TIP, False),
        ]
        for name, lines, tip, put in rows:
            with self.subTest(name):
                for log in os.listdir(self.reports):
                    os.remove(os.path.join(self.reports, log))
                self.log("run-20261128-0900.md", DECLINED)
                self.log("run-20261128-1000.md", *lines)
                self.write_checkpoint({"openPRs": {"12": {"headSha": PIN}}})
                done = self.refresh(tip=tip)
                self.assertEqual(len(self.puts()), int(put), done.stdout + done.stderr)
                if not put:
                    self.assert_skip(done)

    def test_a_rejected_or_unseen_push_and_failed_reads_print_failed(self):
        # name, stub arguments, reason pattern, PUTs sent
        rows = [
            ("put rejected", {"put": 1}, "gh api update-branch: merge conflict between base and head", 1),
            ("head never moves", {"polled": PIN}, f"head stayed {PIN} after 3 reads", 1),
            ("head read prints an abbreviation of the old head", {"polled": PIN[:7]}, "after 3 reads", 1),
            ("view fails", {"view": False}, "gh pr view: HTTP 404", 0),
            ("view prints no head", {"view": {"state": "OPEN", "baseRefName": "main"}}, "no PR head", 0),
            ("compare fails", {"compare": False}, "gh api compare: HTTP 404", 0),
            ("compare has no behind_by", {"compare": {"ahead_by": 1}}, "no behind_by", 0),
        ]
        for name, stub, reason, puts in rows:
            with self.subTest(name):
                self.stub(**stub)
                before = self.snapshot()
                done = self.refresh()
                self.assert_failed(done, reason)
                self.assertEqual(len(self.puts()), puts)
                self.assertEqual(self.snapshot(), before)

    def test_a_head_that_moved_since_the_decline_is_recorded_without_a_put(self):
        self.stub(view={"state": "OPEN", "headRefOid": NEW, "baseRefName": "main"})
        done = self.refresh()
        self.assertEqual((done.returncode, done.stdout.splitlines()),
                         (0, [f"refresh: #12 recorded at {TIP} head {NEW}"]), done.stderr)
        self.assertEqual(self.read_checkpoint()["openPRs"]["12"], {"headSha": NEW, "rerunTally": 2})
        self.assertEqual([c[:2] for c in self.gh_args()], [["pr", "view"]])
        for recorded in (NEW, NEW[:7]):
            with self.subTest(recorded=recorded):
                self.write_checkpoint({"openPRs": {"12": {"headSha": recorded}}})
                before = self.snapshot()
                self.assert_skip(self.refresh())
                self.assertEqual(self.snapshot(), before)

    def test_a_push_creates_an_absent_checkpoint_openprs_or_entry(self):
        # name, checkpoint before (None: no file), checkpoint after
        rows = [
            ("no file", None, {"openPRs": {"12": {"headSha": NEW}}}),
            ("no openPRs", {"lastBaseSha": TIP, "retro": {"at": "x"}},
             {"lastBaseSha": TIP, "retro": {"at": "x"}, "openPRs": {"12": {"headSha": NEW}}}),
            ("no entry", {"openPRs": {"13": {"headSha": OTHER}}, "milestone": None},
             {"openPRs": {"13": {"headSha": OTHER}, "12": {"headSha": NEW}}, "milestone": None}),
        ]
        for name, before, after in rows:
            with self.subTest(name):
                if before is None:
                    os.remove(self.checkpoint)
                else:
                    self.write_checkpoint(before)
                done = self.refresh()
                self.assertEqual(done.stdout.splitlines(), [f"refresh: #12 pushed at {TIP} head {NEW}"], done.stderr)
                self.assertEqual(self.read_checkpoint(), after)

    def test_a_checkpoint_that_cannot_be_written_after_the_push_prints_failed_naming_the_head(self):
        os.chmod(self.s.project, 0o555)
        self.addCleanup(os.chmod, self.s.project, 0o755)
        before = self.snapshot()
        done = self.refresh()
        self.assert_failed(done, f"pushed head {NEW} but did not record it")
        self.assertEqual(len(self.puts()), 1)
        self.assertEqual(self.snapshot(), before)

    def test_an_unreadable_checkpoint_fails_before_any_gh_call(self):
        for name, text in (("not JSON", "{"), ("a list", "[]"), ("openPRs a list", '{"openPRs": ["12"]}'),
                           ("entry a string", '{"openPRs": {"12": "x"}}')):
            with self.subTest(name):
                self.write_checkpoint(text)
                before = self.snapshot()
                done = self.refresh()
                self.assert_failed(done, "checkpoint.json")
                self.assertEqual(self.gh_args(), [])
                self.assertEqual(self.snapshot(), before)

    def test_a_checkpoint_that_is_not_json_names_the_parser_error_and_the_file_once(self):
        self.write_checkpoint("{")
        done = self.refresh()
        self.assert_failed(done, r"checkpoint\.json unreadable: Expecting property name enclosed in double quotes: line 1 column 2 \(char 1\)$")
        self.assertEqual(done.stdout.count("checkpoint.json"), 1, done.stdout)

    def test_usage_errors_exit_2_with_no_gh_call_and_no_file_written(self):
        p = self.s.project
        rows = [
            ("too few", (REPO, "12", p, "main"), None),
            ("too many", (REPO, "12", p, "main", TIP, "x"), None),
            ("pr not a number", (REPO, "12a", p, "main", TIP), None),
            ("no project dir", (REPO, "12", p + "-gone", "main", TIP), None),
            ("empty base branch", (REPO, "12", p, "", TIP), None),
            ("tip too short", (REPO, "12", p, "main", TIP[:6]), None),
            ("tip too long", (REPO, "12", p, "main", TIP + "d"), None),
            ("tip upper-case", (REPO, "12", p, "main", TIP.upper()), None),
            ("tip not hex", (REPO, "12", p, "main", "main"), None),
            ("repo without a host", ("owner/repo", "12", p, "main", TIP), None),
            ("reads not a number", (REPO, "12", p, "main", TIP), {"CODE_FACTORY_REFRESH_READS": "0"}),
            ("interval not a number", (REPO, "12", p, "main", TIP), {"CODE_FACTORY_REFRESH_INTERVAL": "-1"}),
        ]
        before = self.snapshot()
        for name, args, env in rows:
            with self.subTest(name):
                done = self.refresh(*args, env=env)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn("usage:", done.stderr)
                self.assertEqual(self.gh_args(), [])
                self.assertEqual(self.snapshot(), before)

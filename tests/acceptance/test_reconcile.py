import json
import os
import re
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "reconcile.py")
REPO = "github.com/owner/repo"
GH_STUB = """#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.path.join(here, "gh-answers")) as f:
    answers = json.load(f)
key = "list" if sys.argv[2] == "list" else "view:" + sys.argv[3]
code, out = answers.get(key, [1, "no answer for " + key])
sys.stdout.write(out if isinstance(out, str) else json.dumps(out))
sys.exit(code)
"""


def pr(n, head, base="main", state="OPEN", draft=True, merge="CLEAN", **extra):
    return dict(number=n, state=state, isDraft=draft, mergedAt="2026-12-20T00:00:00Z" if state == "MERGED" else None,
                headRefName=head, baseRefName=base, mergeStateStatus=merge, **extra)


class ReconcileCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        with open(os.path.join(self.bin, "gh"), "w") as f:
            f.write(GH_STUB)
        self.answer([])
        self.tip = self.s.git("rev-parse", "origin/main")

    # ---- helpers

    def answer(self, listed, views=None, code=0):
        answers = {"list": [code, listed]}
        for n, v in (views or {}).items():
            answers["view:%d" % n] = [0, v] if not isinstance(v, list) else v
        with open(os.path.join(self.bin, "gh-answers"), "w") as f:
            json.dump(answers, f)

    def gh_calls(self):
        path = os.path.join(self.bin, "gh-calls")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def path(self, name):
        return os.path.join(self.s.project, name)

    def read(self, name):
        with open(self.path(name)) as f:
            return f.read()

    def checkpoint(self, data=None, **kw):
        if data is None:
            data = {"openPRs": {}, "lastBaseSha": self.tip, **kw}
        with open(self.path("checkpoint.json"), "w") as f:
            json.dump(data, f)

    def cp(self):
        return json.loads(self.read("checkpoint.json"))

    def row(self, rid, status="in_review", pr="", branch="", deps="", milestone="M1"):
        self.s.add_row(id=rid, title="t", milestone=milestone, status=status, pr=pr, branch=branch,
                       dependsOn=deps)

    def status(self, rid):
        out = self.s.run("scripts/graph.py", self.path("TASK-GRAPH.md"), "list", "status").stdout
        return dict(line.split("\t")[:2] for line in out.splitlines()).get(rid)

    def move_base(self):
        self.s.commit(self.s.code, "base.txt", "moved %s\n" % os.urandom(4).hex(), "base moves")
        self.s.git("push", "-q", "origin", "main")
        self.tip = self.s.git("rev-parse", "origin/main")

    def set_signal(self, value):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        text = re.sub(r"(?m)^humanReviewSignal:.*$", "humanReviewSignal: %s" % value, text)
        with open(path, "w") as f:
            f.write(text)

    def run_(self, *args, env=None, script=SCRIPT):
        merged = dict(self.s.env)
        merged.update(env or {})
        return subprocess.run(["python3", script, *args], cwd=self.s.code, env=merged, capture_output=True,
                              text=True, timeout=TIMEOUT)

    def reconcile(self, *flags, code=0, env=None):
        done = self.run_("run", self.s.project, REPO, "main", *flags, env=env)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout.splitlines()

    def snapshot(self):
        return {n: self.read(n) for n in ("TASK-GRAPH.md", "checkpoint.json") if os.path.exists(self.path(n))}


class MergeTest(ReconcileCase):
    def test_a_merged_pr_turns_integrated_and_loses_its_entry_and_a_rerun_does_nothing(self):
        self.row("T-1", pr="7", branch="b1")
        self.row("T-9", pr="9", branch="b9", deps="T-1")
        self.checkpoint({"openPRs": {"7": {"headSha": "a" * 40, "rerunTally": {"x": 1}}, "9": {"headSha": "c" * 40}},
                         "lastBaseSha": "0" * 40, "other": 1})
        self.answer([pr(7, "b1", state="MERGED"), pr(9, "b9")])
        out = self.reconcile()
        self.assertEqual(out[0], "integrated T-1 #7 old-tip %s base main" % ("a" * 40))
        self.assertEqual(self.status("T-1"), "integrated")
        cp = self.cp()
        self.assertEqual(cp["openPRs"], {"9": {"headSha": "c" * 40}})
        self.assertEqual(cp["other"], 1)
        before = self.snapshot()
        out = self.reconcile()
        self.assertFalse([l for l in out if l.startswith("integrated")])
        self.assertEqual(self.snapshot(), before)

    def test_closed_with_merged_at_is_not_merged(self):
        self.row("T-1", pr="7", branch="b1")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        p = pr(7, "b1", state="CLOSED")
        p["mergedAt"] = "2026-12-20T00:00:00Z"
        self.answer([p])
        out = self.reconcile()
        self.assertFalse([l for l in out if l.startswith("integrated")])
        self.assertEqual(self.status("T-1"), "in_review")

    def test_no_entry_prints_old_tip_none_and_an_integrated_row_with_a_leftover_entry_finishes(self):
        self.row("T-1", pr="7", branch="b1")
        self.row("T-2", status="integrated", pr="8", branch="b2")
        self.row("T-3", status="integrated", pr="5", branch="b3")
        self.row("T-4", deps="T-2,T-3")
        self.checkpoint({"openPRs": {"8": {"headSha": "b" * 40}}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "b1", state="MERGED"), pr(8, "b2", state="MERGED"), pr(5, "b3", state="MERGED")])
        out = self.reconcile()
        self.assertIn("integrated T-1 #7 old-tip none base main", out)
        self.assertIn("integrated T-2 #8 old-tip %s base main" % ("b" * 40), out)
        self.assertFalse([l for l in out if "T-3" in l])
        self.assertEqual(self.cp()["openPRs"], {})

    def test_rebase_above_lists_children_bottom_up_in_stack_order(self):
        # graph order T-1, T-3 (top), T-2 (lowest), PR numbers opposite to stack order
        self.row("T-1", pr="7", branch="m")
        self.row("T-3", pr="8", branch="top", deps="T-2")
        self.row("T-2", pr="9", branch="low", deps="T-1")
        self.checkpoint({"openPRs": {"7": {"headSha": "a" * 40}}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "m", state="MERGED"), pr(8, "top", base="low"), pr(9, "low", base="main")])
        out = self.reconcile()
        self.assertEqual([l for l in out if l.startswith("rebase-above")],
                         ["rebase-above #7 m %s low top" % ("a" * 40)])

    def test_rebase_above_old_tip_none_and_no_line_without_children_or_for_a_non_base_merge(self):
        self.row("T-1", pr="7", branch="m")
        self.row("T-2", pr="9", branch="low", deps="T-1")
        self.row("T-5", pr="5", branch="alone")
        self.row("T-6", pr="6", branch="mid")
        self.row("T-7", pr="4", branch="up", deps="T-6")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "m", state="MERGED"), pr(9, "low", base="m"), pr(5, "alone", state="MERGED"),
                     pr(6, "mid", base="other", state="MERGED"), pr(4, "up", base="mid")])
        out = self.reconcile()
        self.assertIn("rebase-above #7 m none low", out)
        self.assertIn("integrated T-6 #6 old-tip none base other", out)
        self.assertEqual(len([l for l in out if l.startswith("rebase-above")]), 1)

    def test_skip_rebase_above_drops_only_that_prs_line(self):
        for flags in (("--skip-rebase-above", "7"), ("--always-read", "--skip-rebase-above", "7"),
                      ("--skip-rebase-above", "7", "--always-read")):
            with self.subTest(flags):
                self.setUp()
                self.row("T-1", pr="7", branch="m")
                self.row("T-2", pr="9", branch="low", deps="T-1")
                self.row("T-3", pr="3", branch="n")
                self.row("T-4", pr="4", branch="up", deps="T-3")
                self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
                self.answer([pr(7, "m", state="MERGED"), pr(9, "low"), pr(3, "n", state="MERGED"), pr(4, "up")])
                out = self.reconcile(*flags)
                self.assertIn("integrated T-1 #7 old-tip none base main", out)
                self.assertIn("rebase-above #3 n none up", out)
                self.assertFalse([l for l in out if l.startswith("rebase-above #7")])

    def test_skip_rebase_above_for_a_pr_not_merged_here_changes_nothing(self):
        self.row("T-1", pr="7", branch="m")
        self.row("T-2", pr="9", branch="low", deps="T-1")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "m", state="MERGED"), pr(9, "low")])
        plain = self.reconcile()
        self.setUp()
        self.row("T-1", pr="7", branch="m")
        self.row("T-2", pr="9", branch="low", deps="T-1")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "m", state="MERGED"), pr(9, "low")])
        self.assertEqual([l for l in self.reconcile("--skip-rebase-above", "9") if not l.startswith("base ")],
                         [l for l in plain if not l.startswith("base ")])

    def test_a_write_failure_stops_with_completed_lines_and_a_rerun_finishes(self):
        self.row("T-1", pr="7", branch="b1")
        self.row("T-2", pr="8", branch="b2")
        self.checkpoint({"openPRs": {"7": {"headSha": "a" * 40}, "8": {"headSha": "b" * 40}}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "b1", state="MERGED"), pr(8, "b2", state="MERGED")])
        # A plugin copy whose graph.py fails T-2's set and runs every other call.
        scripts = os.path.join(self.s.root, "plugin", "scripts")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), scripts)
        with open(os.path.join(scripts, "graph.py"), "w") as f:
            f.write("import os, sys\nif sys.argv[2:4] == ['set', 'T-2']:\n    sys.exit('graph.py: injected failure')\n"
                    "os.execv(sys.executable, [sys.executable, %r, *sys.argv[1:]])\n"
                    % os.path.join(PLUGIN_ROOT, "scripts", "graph.py"))
        done = self.run_("run", self.s.project, REPO, "main", script=os.path.join(scripts, "reconcile.py"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["integrated T-1 #7 old-tip %s base main" % ("a" * 40)])
        self.assertIn("graph.py set T-2", done.stderr)
        cp = self.cp()
        self.assertEqual(cp["openPRs"], {"8": {"headSha": "b" * 40}})
        self.assertEqual(cp["lastBaseSha"], "0" * 40)
        out = self.reconcile()
        self.assertIn("integrated T-2 #8 old-tip %s base main" % ("b" * 40), out)
        self.assertFalse([l for l in out if "T-1" in l and l.startswith("integrated")])


class SignalTest(ReconcileCase):
    def test_signal_forms(self):
        cases = {
            "undraft": (None, [pr(7, "b", draft=False), pr(8, "c", draft=True)], {"T-1"}),
            "approve": ("approve", [pr(7, "b", reviewDecision="APPROVED"), pr(8, "c", draft=False, reviewDecision="")], {"T-1"}),
            "label": ("label:ship-it", [pr(7, "b", labels=[{"name": "ship-it"}]),
                                        pr(8, "c", draft=False, labels=[{"name": "ship-it-later"}])], {"T-1"}),
        }
        for name, (signal, listed, want) in cases.items():
            with self.subTest(name):
                self.setUp()
                if signal:
                    self.set_signal(signal)
                self.row("T-1", pr="7", branch="b")
                self.row("T-2", pr="8", branch="c")
                self.checkpoint()
                self.answer(listed)
                out = self.reconcile()
                self.assertEqual([l for l in out if l.startswith("awaiting_merge")],
                                 ["awaiting_merge %s #7" % t for t in sorted(want)])
                self.assertEqual(self.status("T-2"), "in_review")
                fields = self.gh_calls()[0][self.gh_calls()[0].index("--json") + 1]
                extra = {"undraft": None, "approve": "reviewDecision", "label": "labels"}[name]
                self.assertEqual(fields.split(",")[-1] == extra, extra is not None)

    def test_repo_md_without_the_field_is_undraft(self):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^humanReviewSignal:.*\n", "", text))
        self.row("T-1", pr="7", branch="b")
        self.checkpoint()
        self.answer([pr(7, "b", draft=False)])
        self.assertIn("awaiting_merge T-1 #7", self.reconcile())


class ReadFormTest(ReconcileCase):
    def test_unchanged_base_makes_one_open_list_call_and_prints_only_signal_and_base(self):
        for i in range(3):
            self.row("T-%d" % i, pr=str(10 + i), branch="b%d" % i)
        self.checkpoint()
        self.answer([pr(10, "b0", merge="DIRTY"), pr(11, "b1"), pr(12, "b2", draft=False)])
        out = self.reconcile()
        self.assertEqual(out, ["awaiting_merge T-2 #12", "base %s unchanged" % self.tip])
        calls = self.gh_calls()
        self.assertEqual(len(calls), 1)
        c = calls[0]
        self.assertEqual(c[:2], ["pr", "list"])
        self.assertEqual(c[c.index("--state") + 1], "open")
        self.assertEqual(c[c.index("--json") + 1], "number,state,isDraft,headRefName")
        self.assertGreaterEqual(int(c[c.index("--limit") + 1]), 3)
        self.assertEqual(self.cp()["lastBaseSha"], self.tip)

    def test_always_read_makes_the_batched_read_without_archive_or_last_base_rewrite(self):
        self.row("T-1", pr="7", branch="b", status="in_review")
        self.row("T-0", status="integrated")
        self.checkpoint()
        before = self.read("checkpoint.json")
        self.answer([pr(7, "b", merge="BEHIND")])
        out = self.reconcile("--always-read")
        self.assertEqual(out, ["behind #7 b", "refresh #7", "base %s unchanged" % self.tip])
        self.assertEqual(self.read("checkpoint.json"), before)
        self.assertEqual(self.status("T-0"), "integrated")
        c = self.gh_calls()[0]
        self.assertEqual(c[c.index("--state") + 1], "all")

    def test_batched_argv_and_view_fallback(self):
        self.row("T-1", pr="7", branch="b")
        self.row("T-2", pr="8", branch="c")
        self.checkpoint({"openPRs": {"30": {"headSha": "a" * 40}}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "b")], views={8: pr(8, "c", state="MERGED"), 30: pr(30, "x")})
        out = self.reconcile()
        self.assertIn("integrated T-2 #8 old-tip none base main", out)
        calls = self.gh_calls()
        lst = calls[0]
        self.assertEqual(lst[lst.index("--json") + 1],
                         "number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus")
        self.assertGreaterEqual(int(lst[lst.index("--limit") + 1]), 3)
        self.assertEqual(sorted(c[2] for c in calls[1:]), ["30", "8"])
        self.assertTrue(all(c[:2] == ["pr", "view"] for c in calls[1:]))

    def test_unknown_holds_back_last_base_sha_only_for_an_in_review_row(self):
        for status, held in (("in_review", True), ("awaiting_merge", False)):
            for milestone in ("none", "M1"):
                with self.subTest(status=status, milestone=milestone):
                    self.setUp()
                    self.row("T-1", pr="7", branch="b", status=status, milestone=milestone)
                    self.row("T-2", pr="8", branch="c")
                    self.checkpoint({"openPRs": {"8": {"headSha": "a" * 40}}, "lastBaseSha": "0" * 40})
                    self.answer([pr(7, "b", merge="UNKNOWN"), pr(8, "c", state="MERGED")])
                    self.reconcile()
                    cp = self.cp()
                    self.assertEqual(cp["lastBaseSha"], "0" * 40 if held else self.tip)
                    self.assertEqual(cp["openPRs"], {})


class ArchiveTest(ReconcileCase):
    def test_archive_on_a_moved_base_only(self):
        self.row("T-1", status="integrated")
        self.row("T-2", status="integrated")
        self.row("T-3", status="ready", deps="T-2")
        self.row("T-4", pr="7", branch="b")
        self.row("T-5", status="superseded")
        self.row("T-6", status="integrated")
        self.row("T-7", status="discarded", deps="T-6")
        self.checkpoint()
        self.answer([pr(7, "b")])
        self.assertFalse([l for l in self.reconcile() if l.startswith("archived")])
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        self.answer([pr(7, "b", state="MERGED")])
        out = self.reconcile()
        self.assertEqual([l for l in out if l.startswith("archived")], ["archived T-1", "archived T-4", "archived T-6"])
        archive = self.read("ARCHIVE.md")
        for rid in ("T-1", "T-4", "T-6"):
            self.assertIn("| %s |" % rid, archive)
        self.assertEqual(self.status("T-2"), "integrated")
        self.assertEqual(self.status("T-5"), "superseded")
        self.assertEqual(self.cp()["lastBaseSha"], self.tip)


class ArchiveNewTicketTest(ReconcileCase):
    def test_a_row_a_new_ticket_depends_on_is_not_archived(self):
        self.row("ENG-3", status="integrated")
        os.makedirs(self.path("tickets"), exist_ok=True)
        with open(self.path("tickets/ENG-9-x.md"), "w") as f:
            f.write("# ENG-9: t\n\n- **Component**: s\n- **Milestone**: none\n- **Risk**: low\n"
                    "- **Depends on**: ENG-3\n")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        out = self.reconcile()
        self.assertNotIn("archived ENG-3", out)
        self.assertEqual(self.status("ENG-3"), "integrated")
        self.assertEqual(out[-1], "base %s moved" % self.tip)


class TicketRowTest(ReconcileCase):
    def ticket(self, tid, milestone="M1", source="design, M1.2 and M1.4", deps="ENG-1, ENG-2", risk="standard",
               slug="x", title=None):
        os.makedirs(self.path("tickets"), exist_ok=True)
        with open(self.path("tickets/%s-%s.md" % (tid, slug)), "w") as f:
            f.write("# %s: %s\n\n- **Type**: Feature\n- **Component**: scripts\n- **Milestone**: %s\n"
                    "- **Priority**: high\n- **Risk**: %s\n- **Depends on**: %s\n- **Source**: %s\n\n## Scope\n"
                    % (tid, title or "Do the thing", milestone, risk, deps, source))

    def cells(self, rid):
        out = self.s.run("scripts/graph.py", self.path("TASK-GRAPH.md"), "get", rid).stdout
        return dict(line.split("=", 1) for line in out.splitlines())

    def test_rows_for_tickets_without_one(self):
        self.ticket("ENG-10")
        self.ticket("ENG-11", milestone="none", source="backlog", deps="none")
        self.ticket("ENG-12", source="no criterion here")
        self.ticket("ENG-13", risk="")
        self.ticket("ENG-14")
        with open(self.path("ARCHIVE.md"), "w") as f:
            f.write("| id | title |\n|----|-------|\n| ENG-14 | old |\n")
        self.checkpoint()
        done = self.run_("run", self.s.project, REPO, "main")
        self.assertEqual(done.returncode, 0, done.stderr)
        c = self.cells("ENG-10")
        self.assertEqual((c["title"], c["milestone"], c["criteria"], c["component"], c["risk"], c["dependsOn"],
                          c["status"], c["ticket"]),
                         ("Do the thing", "M1", "M1.2,M1.4", "scripts", "standard", "ENG-1,ENG-2", "draft",
                          "tickets/ENG-10-x.md"))
        c = self.cells("ENG-11")
        self.assertEqual((c["criteria"], c["dependsOn"]), ("none", ""))
        self.assertNotIn("| ENG-12 |", self.read("TASK-GRAPH.md"))
        self.assertNotIn("| ENG-13 |", self.read("TASK-GRAPH.md"))
        self.assertNotIn("| ENG-14 |", self.read("TASK-GRAPH.md"))
        self.assertIn("ENG-12", done.stderr)
        self.assertIn("ENG-13", done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["base %s unchanged" % self.tip])


class BehindTest(ReconcileCase):
    def log(self, name, *lines):
        os.makedirs(self.path("reports"), exist_ok=True)
        with open(self.path("reports/%s" % name), "w") as f:
            f.write("".join(l + "\n" for l in lines))

    def selected(self, *logs, merge="DIRTY", status="in_review", milestone="M1", draft=True):
        self.setUp()
        self.row("T-1", pr="12", branch="b", status=status, milestone=milestone)
        self.checkpoint()
        for i, lines in enumerate(logs):
            self.log("run-2026122%d-000000.md" % i, *(l.format(tip=self.tip, tip9=self.tip[:9]) for l in lines))
        self.answer([pr(12, "b", merge=merge, draft=draft)])
        return "behind #12 b" in self.reconcile("--always-read")

    def test_selection(self):
        self.assertTrue(self.selected(merge="DIRTY"))
        self.assertTrue(self.selected(merge="BEHIND", milestone="none"))
        self.assertFalse(self.selected(merge="UNKNOWN"))
        self.assertFalse(self.selected(merge="CLEAN"))
        self.assertFalse(self.selected(status="awaiting_merge"))
        self.assertFalse(self.selected(status="draft"))

    def test_an_awaiting_merge_row_is_selected_only_while_its_latest_decline_is_merge_failed(self):
        failed = "10:00 needs-you: #12 not auto-merged: merge-failed gh pr merge: not mergeable"
        cases = [
            ("merge-failed DIRTY", [failed], {}, True),
            ("merge-failed BEHIND", [failed], {"merge": "BEHIND"}, True),
            ("merge-failed CLEAN", [failed], {"merge": "CLEAN"}, False),
            ("no decline", ["10:00 nothing here"], {}, False),
            ("another class", ["10:00 needs-you: #12 not auto-merged: checks-failed head %s" % ("a" * 40)], {}, False),
            ("merge-failed then another class",
             [failed, "11:00 needs-you: #12 not auto-merged: checks-pending"], {}, False),
            ("another PR's merge-failed", ["10:00 needs-you: #13 not auto-merged: merge-failed x"], {}, False),
            ("cleared by a merge", [failed, "11:00 resolved: PR #12 run-1.md (merged)"], {}, False),
            ("cleared by a close", [failed, "11:00 resolved: PR #12 run-1.md (closed)"], {}, False),
            ("blocked by the dedupe", [failed, "11:00 behind: #12 exit 3 failed at {tip}"], {}, False),
        ]
        for name, lines, kw, want in cases:
            with self.subTest(name):
                self.assertEqual(self.selected(lines, status="awaiting_merge", draft=False, **kw), want)

    def test_a_row_moved_to_awaiting_merge_in_the_same_call_is_selected_on_a_merge_failed_decline(self):
        failed = "10:00 needs-you: #12 not auto-merged: merge-failed gh pr merge: not mergeable"
        self.assertTrue(self.selected([failed], draft=False))
        self.assertEqual(self.status("T-1"), "awaiting_merge")
        self.assertFalse(self.selected(["10:00 nothing"], draft=False))
        self.assertEqual(self.status("T-1"), "awaiting_merge")

    def test_in_review_is_selected_whatever_its_decline_and_other_statuses_are_not(self):
        failed = "10:00 needs-you: #12 not auto-merged: merge-failed x"
        other = "10:00 needs-you: #12 not auto-merged: checks-failed head %s" % ("a" * 40)
        for lines in ([failed], [other], ["10:00 nothing"]):
            with self.subTest(lines=lines):
                self.assertTrue(self.selected(lines))
                self.assertFalse(self.selected(lines, status="draft"))
                self.assertFalse(self.selected(lines, status="tested"))

    def test_dedupe(self):
        t, t9 = "{tip}", "{tip9}"
        self.assertFalse(self.selected(["14:41 behind: #12 exit 3 failed at %s (conflict in x)" % t]))
        self.assertFalse(self.selected(["behind: #12 exit 4 failed at %s" % t9]))
        self.assertFalse(self.selected(["x"], ["09:00 behind: #12 merge failed at %s" % t]))
        for result in ("pushed", "aborted", "deferred"):
            self.assertTrue(self.selected(["behind: #12 exit 3 %s at %s" % (result, t)]))
        self.assertTrue(self.selected(["behind: #12 exit 1 failed at %s" % ("1" * 40)]))
        self.assertTrue(self.selected(["behind: #12 exit 1 failed at %s" % t], ["behind: #12 exit 0 pushed at %s" % t]))
        self.assertFalse(self.selected(["behind: #12 exit 0 pushed at %s" % t], ["behind: #12 exit 1 failed at %s" % t]))
        self.assertTrue(self.selected(["behind: #123 exit 1 failed at %s" % t]))
        self.assertFalse(self.selected(["behind: #12 exit 3 at %s" % t]))
        self.assertTrue(self.selected(["behind: #12 exit 0 at %s" % t]))

    def test_behind_line_round_trips_into_the_dedupe(self):
        done = self.run_("behind", self.s.project, "12", "exit", "4", "failed", self.tip)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "behind: #12 exit 4 failed at %s\n" % self.tip)
        self.assertFalse(self.selected(["10:00 " + done.stdout.strip().replace(self.tip, "{tip}")]))
        done = self.run_("behind", self.s.project, "12", "merge", "pushed", self.tip)
        self.assertEqual(done.stdout, "behind: #12 merge pushed at %s\n" % self.tip)

    def test_behind_rejects_other_forms(self):
        for args in (("12", "exit", "4", "maybe", self.tip), ("12", "rebase", "failed", self.tip),
                     ("12", "exit", "x", "failed", self.tip), ("0", "merge", "failed", self.tip),
                     ("12", "merge", "failed", "zz")):
            with self.subTest(args):
                done = self.run_("behind", self.s.project, *args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")


class FailureTest(ReconcileCase):
    def assert_untouched(self, done, code, before):
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.snapshot(), before)

    def setup_world(self):
        self.row("T-1", pr="7", branch="b")
        self.checkpoint({"openPRs": {}, "lastBaseSha": "0" * 40})
        os.makedirs(self.path("tickets"), exist_ok=True)
        with open(self.path("tickets/ENG-5-x.md"), "w") as f:
            f.write("# ENG-5: t\n\n- **Component**: s\n- **Milestone**: none\n- **Risk**: low\n- **Depends on**: none\n")

    def test_read_failures_exit_1_with_nothing_written(self):
        cases = {
            "gh list fails": lambda: self.answer([], code=1),
            "gh list not a list": lambda: self.answer({"not": "a list"}),
            "gh view fails": lambda: self.answer([], views={7: [1, "boom"]}),
            "fetch fails": lambda: (self.answer([pr(7, "b")]),
                                    self.s.git("remote", "set-url", "origin", "/nonexistent/origin.git")),
        }
        for name, make in cases.items():
            with self.subTest(name):
                self.setUp()
                self.setup_world()
                make()
                before = self.snapshot()
                self.assert_untouched(self.run_("run", self.s.project, REPO, "main"), 1, before)
                self.assertNotIn("| ENG-5 |", self.read("TASK-GRAPH.md"))

    def test_state_and_argument_errors_exit_2_with_nothing_written(self):
        def bad_row():
            with open(self.path("TASK-GRAPH.md"), "a") as f:
                f.write("| broken |\n")

        def bad_cp():
            with open(self.path("checkpoint.json"), "w") as f:
                f.write("{nope")

        def no_repo_md():
            os.remove(os.path.join(self.s.factory, "REPO.md"))

        cases = {
            "malformed row": (bad_row, ()),
            "malformed checkpoint": (bad_cp, ()),
            "no REPO.md": (no_repo_md, ()),
            "unknown signal": (lambda: self.set_signal("thumbs-up"), ()),
            "non-numeric skip": (None, ("--skip-rebase-above", "x")),
            "zero skip": (None, ("--skip-rebase-above", "0")),
            "repeated skip": (None, ("--skip-rebase-above", "7", "--skip-rebase-above", "8")),
            "repeated always-read": (None, ("--always-read", "--always-read")),
        }
        for name, (make, flags) in cases.items():
            with self.subTest(name):
                self.setUp()
                self.setup_world()
                self.answer([pr(7, "b", state="MERGED")])
                if make:
                    make()
                before = self.snapshot()
                self.assert_untouched(self.run_("run", self.s.project, REPO, "main", *flags), 2, before)
                self.assertEqual(self.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()

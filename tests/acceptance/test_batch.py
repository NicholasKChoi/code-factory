import json
import os
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, WORKTREE_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "batch.py")
REPO = "github.com/owner/repo"
GROUP = "M1"
FAKE = "f" * 40
GH_STUB = """#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.path.join(here, "gh-answers")) as f:
    answers = json.load(f)
code, out = answers.get(sys.argv[3] if len(sys.argv) > 3 else "", [1, ""])
sys.stdout.write(out)
sys.exit(code)
"""


def pr_view(sha, state="OPEN"):
    return [0, json.dumps({"headRefOid": sha, "state": state})]


class BatchCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        with open(os.path.join(self.bin, "gh"), "w") as f:
            f.write(GH_STUB)
        self.answer({})
        self.heads = {}
        self.record = os.path.join(self.s.factory, WORKTREE_ROOT, ".batch-sync-test.json")

    def answer(self, answers):
        with open(os.path.join(self.bin, "gh-answers"), "w") as f:
            json.dump(answers, f)

    def gh_calls(self):
        path = os.path.join(self.bin, "gh-calls")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def batch(self, *args):
        return subprocess.run(["python3", SCRIPT, *args], cwd=self.s.code, env=self.s.env,
                              capture_output=True, text=True, timeout=TIMEOUT)

    def order(self, group=GROUP):
        done = self.batch("order", self.s.project, REPO, group)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def members(self, *flags, group=GROUP):
        return self.batch("members", self.s.project, group, *flags)

    def lines(self, *flags):
        done = self.members(*flags)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def checkout(self, branch):
        return os.path.join(self.s.factory, WORKTREE_ROOT, branch)

    def task(self, branch, own=1, origin=True):
        path = self.checkout(branch)
        self.s.git("clone", "-q", self.s.origin, path, cwd=self.s.root)
        self.s.git("checkout", "-q", "-b", branch, cwd=path)
        if origin:
            self.s.commit(path, "pushed-" + branch, "pushed\n", "pushed " + branch)
            self.s.git("push", "-q", "origin", branch, cwd=path)
            self.s.git("rev-parse", "--verify", "refs/remotes/origin/" + branch, cwd=path)
        for n in range(own):
            self.s.commit(path, "own-%d-%s" % (n, branch), "own %d\n" % n, "own %d" % n)
        return self.tip(branch)

    def tip(self, branch):
        return self.s.git("rev-parse", "refs/heads/" + branch, cwd=self.checkout(branch))

    def write_heads(self):
        with open(os.path.join(self.s.project, "checkpoint.json"), "w") as f:
            json.dump({"openPRs": {pr: {"headSha": sha} for pr, sha in self.heads.items()}}, f)

    def row(self, id, status, pr="", deps="", head=None, checkout=True, milestone=GROUP):
        """head: "same" (the tip), "other" (a SHA that is not the tip), or None (no recorded head)."""
        branch = id.lower()
        self.s.add_row(id=id, title="t", milestone=milestone, status=status, branch=branch, pr=pr,
                       dependsOn=deps)
        tip = self.task(branch) if checkout else None
        if pr and head:
            self.heads[pr] = tip if head == "same" else FAKE
            self.write_heads()
        return tip

    def synced_flags(self, order_lines, stopped=()):
        flags = []
        for line in order_lines:
            words = line.split()
            if words[0] == "sync" and not set(words[3:]) & set(stopped):
                flags += ["--stopped" if words[1] in stopped else "--synced", words[1]]
        return flags

    def gate(self, stopped=()):
        """order, then members with every sync id named as a sync that exited 0 or a stopped one."""
        return self.lines(*self.synced_flags(self.order(), stopped))


class OrderTest(BatchCase):
    def test_fills_only_absent_open_heads_of_candidates_and_their_dependencies(self):
        self.row("ENG-1", "in_review", pr="13")
        self.row("ENG-2", "in_review", pr="14")
        self.row("ENG-3", "in_review", pr="15")
        self.row("ENG-4", "tested", pr="11", deps="ENG-1,ENG-3")
        self.row("ENG-5", "tested", pr="12", deps="ENG-2", head="other")
        with open(os.path.join(self.s.project, "checkpoint.json")) as f:
            cp = json.load(f)
        cp["retro"] = {"kept": True}
        cp["openPRs"]["12"]["rerunTally"] = 2
        with open(os.path.join(self.s.project, "checkpoint.json"), "w") as f:
            json.dump(cp, f)
        self.answer({"13": pr_view("1" * 40), "11": pr_view("3" * 40),
                     "14": pr_view("4" * 40, "MERGED"), "15": [1, ""], "12": pr_view("5" * 40)})
        done = self.batch("order", self.s.project, REPO, GROUP)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), [
            "filled #13 " + "1" * 40, "filled #11 " + "3" * 40,
            "sync ENG-4 eng-4", "sync ENG-5 eng-5"])
        with open(os.path.join(self.s.project, "checkpoint.json")) as f:
            after = json.load(f)
        self.assertEqual(after, {"retro": {"kept": True}, "openPRs": {
            "12": {"headSha": FAKE, "rerunTally": 2},
            "13": {"headSha": "1" * 40}, "11": {"headSha": "3" * 40}}})
        self.assertEqual(sorted(c[2] for c in self.gh_calls()), ["11", "13", "14", "15"])
        self.assertIn("#14", done.stderr)
        self.assertIn("#15", done.stderr)

    def test_sync_lines_are_bottom_up_with_dep_ids_through_candidates_only(self):
        self.row("ENG-3", "tested", pr="3", head="other")
        self.row("ENG-2", "tested", deps="ENG-3")
        self.row("ENG-1", "tested", pr="1", deps="ENG-2", head="other")
        self.row("ENG-9", "in_review", pr="9", deps="ENG-3", head="same")
        self.row("ENG-4", "tested", pr="4", deps="ENG-9", head="other")
        self.row("ENG-10", "tested", pr="10", head="other")
        self.assertEqual(self.order(), [
            "sync ENG-3 eng-3", "sync ENG-1 eng-1 ENG-3 ENG-2", "sync ENG-4 eng-4", "sync ENG-10 eng-10"])
        self.assertEqual(self.gh_calls(), [])

    def test_group_without_candidates_prints_none(self):
        self.row("ENG-1", "tested", pr="1", head="other", milestone="M2")
        self.assertEqual(self.order(), ["none"])
        self.assertEqual(self.order("M2"), ["sync ENG-1 eng-1"])

    def test_unwritable_record_stops_before_gh(self):
        self.s.add_row(id="ENG-1", title="t", milestone=GROUP, status="tested", branch="eng-1", pr="1")
        with open(os.path.join(self.s.factory, WORKTREE_ROOT), "w") as f:
            f.write("not a directory\n")
        self.answer({"1": pr_view("1" * 40)})
        done = self.batch("order", self.s.project, REPO, GROUP)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn(".batch-sync-test.json", done.stderr)
        self.assertEqual(self.gh_calls(), [])
        done = self.members("--synced", "ENG-1")
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn(".batch-sync-test.json", done.stderr)

    def test_gh_is_only_asked_for_heads_and_no_ref_moves(self):
        self.row("ENG-1", "in_review", pr="1")
        self.row("ENG-2", "tested", pr="2", deps="ENG-1")
        self.row("ENG-3", "tested", deps="ENG-2")
        self.answer({"1": pr_view(self.tip("eng-1")), "2": pr_view(FAKE)})
        refs = {b: self.s.git("for-each-ref", cwd=self.checkout(b)) for b in ("eng-1", "eng-2", "eng-3")}
        self.assertEqual(self.gate(), [
            "base-only ENG-1 eng-1 #1", "update ENG-2 eng-2 eng-1 #2", "new ENG-3 eng-3 eng-2",
            "batch: ENG-2-ENG-3 ENG-2 ENG-3"])
        self.assertEqual(self.gh_calls(), [["pr", "view", pr, "--repo", REPO, "--json", "headRefOid,state"]
                                           for pr in ("1", "2")])
        for branch, before in refs.items():
            self.assertEqual(self.s.git("for-each-ref", cwd=self.checkout(branch)), before, branch)


class MembersTest(BatchCase):
    def test_design_sample_stack(self):
        for bottom, skip in (("in_review", []), ("tested", ["skip ENG-301 #401"])):
            with self.subTest(bottom=bottom):
                self.setUp()
                self.s.add_row(id="ENG-301", title="t", milestone=GROUP, status=bottom, branch="eng-301-a",
                               pr="401")
                self.s.add_row(id="ENG-302", title="t", milestone=GROUP, status="tested",
                               branch="eng-302-b", pr="402", dependsOn="ENG-301")
                self.s.add_row(id="ENG-303", title="t", milestone=GROUP, status="tested",
                               branch="eng-303-c", dependsOn="ENG-302")
                self.heads = {"401": self.task("eng-301-a"), "402": FAKE}
                self.task("eng-302-b")
                self.task("eng-303-c")
                self.write_heads()
                self.assertEqual(self.gate(), skip + [
                    "base-only ENG-301 eng-301-a #401",
                    "update ENG-302 eng-302-b eng-301-a #402",
                    "new ENG-303 eng-303-c eng-302-b",
                    "batch: ENG-302-ENG-303 ENG-302 ENG-303"])

    def test_decision_table(self):
        cases = [
            ("new on integrated", [("I", "integrated", "", ""), ("A", "tested", "", "I")],
             ["new A a main", "batch: A-A A"]),
            ("new dep-open", [("W", "in_review", "9", "", "same"), ("A", "tested", "", "W")],
             ["leave A dep-open W", "batch: none"]),
            ("new dep-status", [("R", "rework", "", ""), ("A", "tested", "", "R")],
             ["leave A dep-status R rework", "batch: none"]),
            ("new above skipped is dep-open", [("S", "tested", "8", "", "same"), ("A", "tested", "", "S")],
             ["skip S #8", "leave A dep-open S", "batch: none"]),
            ("update other head", [("A", "tested", "1", "", "other")], ["update A a main #1", "batch: A-A A"]),
            ("update no head", [("A", "tested", "1", "", None)], ["update A a main #1", "batch: A-A A"]),
            ("update dep-moved", [("W", "in_review", "9", "", "other"), ("A", "tested", "1", "W", "other")],
             ["leave A dep-moved W", "batch: none"]),
            ("update dep-moved no head", [("W", "awaiting_merge", "9", "", None),
                                          ("A", "tested", "1", "W", "other")],
             ["leave A dep-moved W", "batch: none"]),
            ("update dep-open above member", [("N", "tested", "", ""), ("W", "in_review", "9", "N", "same"),
                                              ("A", "tested", "1", "W", "other")],
             ["new N n main", "leave A dep-open W", "batch: N-N N"]),
            ("update dep-status", [("R", "needs_review", "", ""), ("A", "tested", "1", "R", "other")],
             ["leave A dep-status R needs_review", "batch: none"]),
            ("update base is the member below", [("N", "tested", "", ""), ("A", "tested", "1", "N", "other")],
             ["new N n main", "update A a n #1", "batch: N-A N A"]),
            ("update base is the base-only branch", [("W", "awaiting_merge", "9", "", "same"),
                                                     ("A", "tested", "1", "W", "other")],
             ["base-only W w #9", "update A a w #1", "batch: A-A A"]),
            ("one base-only line for two updates", [("W", "in_review", "9", "", "same"),
                                                    ("A", "tested", "1", "W", "other"),
                                                    ("B", "tested", "2", "W", "other")],
             ["base-only W w #9", "update A a w #1", "update B b w #2", "batch: A-B A B"]),
            ("skip on integrated", [("I", "integrated", "", ""), ("A", "tested", "1", "I", "same")],
             ["skip A #1", "batch: none"]),
            ("skip on an unbatched candidate", [("R", "rework", "", ""), ("C", "tested", "", "R"),
                                                ("A", "tested", "1", "C", "same")],
             ["leave C dep-status R rework", "skip A #1", "batch: none"]),
            ("skip on unchanged open PR", [("W", "in_review", "9", "", "same"), ("A", "tested", "1", "W", "same")],
             ["skip A #1", "batch: none"]),
            ("skip dep-moved", [("W", "in_review", "9", "", "other"), ("A", "tested", "1", "W", "same")],
             ["leave A dep-moved W", "batch: none"]),
            ("skip dep-status", [("R", "rework", "", ""), ("A", "tested", "1", "R", "same")],
             ["leave A dep-status R rework", "batch: none"]),
        ]
        for name, rows, expected in cases:
            with self.subTest(name):
                self.setUp()
                for id, status, pr, deps, *head in rows:
                    self.row(id, status, pr=pr, deps=deps, head=head[0] if head else None,
                             checkout=status != "integrated")
                self.assertEqual(self.gate(), expected)

    def test_stopped_task_and_its_dependents_leave(self):
        self.row("ENG-1", "tested", pr="1", head="other")
        self.row("ENG-2", "tested", pr="2", deps="ENG-1", head="same")
        self.row("ENG-3", "tested", deps="ENG-2")
        self.assertEqual(self.gate(stopped=("ENG-1",)), [
            "leave ENG-1 stopped", "leave ENG-2 dep-stopped ENG-1", "leave ENG-3 dep-stopped ENG-1",
            "batch: none"])

    def test_missing_checkout_is_stopped(self):
        self.row("ENG-1", "tested", checkout=False)
        self.row("ENG-2", "tested", pr="2", deps="ENG-1", head="same")
        self.row("ENG-3", "tested", deps="ENG-2")
        done = self.members(*self.synced_flags(self.order()))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), [
            "leave ENG-1 stopped", "leave ENG-2 dep-stopped ENG-1", "leave ENG-3 dep-stopped ENG-1",
            "batch: none"])
        self.assertIn("ENG-1", done.stderr)

    def test_hand_off_check(self):
        self.row("ENG-1", "tested", pr="1", head="other")
        self.row("ENG-2", "tested", pr="2", deps="ENG-1", head="other")
        self.row("ENG-3", "tested", pr="3", head="other")
        self.order()
        cases = [
            ("a sync id omitted", ["--synced", "ENG-2", "--synced", "ENG-3"], "ENG-1"),
            ("an id in both flags", ["--synced", "ENG-1", "--stopped", "ENG-1", "--stopped", "ENG-2",
                                     "--synced", "ENG-3"], "ENG-1"),
            ("not a sync id", ["--synced", "ENG-1", "--synced", "ENG-2", "--synced", "ENG-3",
                               "--stopped", "ENG-9"], "ENG-9"),
            ("synced above a stopped id", ["--stopped", "ENG-1", "--synced", "ENG-2", "--synced", "ENG-3"],
             "ENG-2"),
        ]
        for name, flags, named in cases:
            with self.subTest(name):
                done = self.members(*flags)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn(named, done.stderr)
        self.assertEqual(self.lines("--stopped", "ENG-1", "--synced", "ENG-3"), [
            "leave ENG-1 stopped", "leave ENG-2 dep-stopped ENG-1", "update ENG-3 eng-3 main #3",
            "batch: ENG-3-ENG-3 ENG-3"])
        all_synced = ["--synced", "ENG-1", "--synced", "ENG-2", "--synced", "ENG-3"]
        with open(self.record) as f:
            record = json.load(f)
        del record["sync"]["ENG-3"]
        with open(self.record, "w") as f:
            json.dump(record, f)
        done = self.members(*all_synced)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn(self.record, done.stderr)
        os.unlink(self.record)
        done = self.members(*all_synced)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn(self.record, done.stderr)

    def own_commit_case(self, sync, origin=True, checkout=True, head="other"):
        self.s.add_row(id="ENG-1", title="t", milestone=GROUP, status="tested", branch="eng-1", pr="1")
        self.s.add_row(id="ENG-2", title="t", milestone=GROUP, status="tested", branch="eng-2",
                       dependsOn="ENG-1")
        self.task("eng-2")
        if checkout:
            self.task("eng-1", own=2, origin=origin)
        self.heads = {"1": FAKE}
        self.write_heads()
        flags = self.synced_flags(self.order())
        sync(self.checkout("eng-1"))
        if head == "same":
            self.heads = {"1": self.tip("eng-1")}
            self.write_heads()
        done = self.members(*flags)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def rewrite(self, path):
        with open(os.path.join(path, "own-1-eng-1"), "w") as f:
            f.write("rewritten\n")
        self.s.git("commit", "-q", "-a", "--amend", "-m", "rewritten", cwd=path)

    def replay(self, path):
        self.s.git("checkout", "-q", "-b", "upstream", "refs/remotes/origin/eng-1", cwd=path)
        moved = self.s.commit(path, "upstream", "upstream\n", "upstream")
        self.s.git("update-ref", "refs/remotes/origin/eng-1", moved, cwd=path)
        self.s.git("checkout", "-q", "eng-1", cwd=path)
        self.s.git("rebase", "-q", "refs/remotes/origin/eng-1", cwd=path)

    def test_own_commit_check(self):
        left = ["leave ENG-1 own-commits", "leave ENG-2 dep-stopped ENG-1", "batch: none"]
        joined = ["update ENG-1 eng-1 main #1", "new ENG-2 eng-2 eng-1", "batch: ENG-1-ENG-2 ENG-1 ENG-2"]
        cases = [
            ("rewritten", self.rewrite, {}, left),
            ("dropped", lambda p: self.s.git("reset", "-q", "--hard", "HEAD~1", cwd=p), {}, left),
            ("added", lambda p: self.s.commit(p, "extra", "extra\n", "extra"), {}, left),
            ("same patches replayed", self.replay, {}, joined),
            ("rewritten onto the recorded head", self.rewrite, {"head": "same"},
             ["skip ENG-1 #1", "leave ENG-2 dep-open ENG-1", "batch: none"]),
            ("no origin ref at order", lambda p: self.s.commit(p, "extra", "extra\n", "extra"),
             {"origin": False}, joined),
            ("no checkout at order", lambda p: self.task("eng-1", own=2), {"checkout": False}, joined),
        ]
        for name, sync, options, expected in cases:
            with self.subTest(name):
                self.setUp()
                done = self.own_commit_case(sync, **options)
                self.assertEqual(done.stdout.splitlines(), expected)
                if expected is left:
                    self.assertIn("eng-1", done.stderr)

    def test_repeat_call_is_stable_and_writes_nothing(self):
        self.row("ENG-1", "tested", pr="1", head="same")
        self.row("ENG-9", "rework", milestone="none")
        self.row("ENG-2", "tested", pr="2", deps="ENG-9", head="other")
        flags = self.synced_flags(self.order())
        files = [os.path.join(self.s.project, "checkpoint.json"), os.path.join(self.s.project, "TASK-GRAPH.md"),
                 self.record]

        def snapshot():
            out = []
            for path in files:
                with open(path, "rb") as f:
                    out.append((f.read(), os.stat(path).st_mtime_ns))
            return out

        before = snapshot()
        first = self.lines(*flags)
        self.assertEqual(first, ["skip ENG-1 #1", "leave ENG-2 dep-status ENG-9 rework", "batch: none"])
        self.assertEqual(self.lines(*flags), first)
        self.assertEqual(snapshot(), before)

    def test_unreadable_state_and_cycles_are_exit_2(self):
        def spoil_graph():
            graph = os.path.join(self.s.project, "TASK-GRAPH.md")
            self.overwrite(graph, self.read(graph).replace("| t |", "| t | x |"))

        cases = [
            ("cycle", None, "ENG-1"),
            ("graph", spoil_graph, "TASK-GRAPH.md"),
            ("checkpoint", lambda: self.overwrite(os.path.join(self.s.project, "checkpoint.json"), "{"),
             "checkpoint.json"),
            ("REPO.md", lambda: self.overwrite(os.path.join(self.s.factory, "REPO.md"), "no frontmatter\n"),
             "REPO.md"),
        ]
        for name, spoil, named in cases:
            with self.subTest(name):
                self.setUp()
                if spoil is None:
                    self.row("ENG-1", "tested", pr="1", deps="ENG-2", head="other")
                    self.row("ENG-2", "tested", pr="2", deps="ENG-1", head="other")
                else:
                    self.row("ENG-1", "tested", pr="1", head="other")
                    spoil()
                for done in (self.batch("order", self.s.project, REPO, GROUP),
                             self.members("--synced", "ENG-1", "--synced", "ENG-2")):
                    self.assertEqual((done.returncode, done.stdout), (2, ""))
                    self.assertIn(named, done.stderr)
                    if spoil is None:
                        self.assertIn("ENG-2", done.stderr)

    @staticmethod
    def read(path):
        with open(path) as f:
            return f.read()

    @staticmethod
    def overwrite(path, text):
        with open(path, "w") as f:
            f.write(text)


if __name__ == "__main__":
    unittest.main()

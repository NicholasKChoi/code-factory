import os
import shlex
import stat

from test_merge_message import REPO, TITLE, TRAILER, MergeMessageCase

PIN = "a" * 40
OTHER = "b" * 40


class MergeRunTest(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.sh"
        self.stub(title=TITLE)

    def stub(self, ready=0, merge=0, head=PIN, title=TITLE):
        """A gh that logs each call's arguments (unit-separated) and answers by subcommand."""
        super().stub_gh(title=title)
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    'case "$1 $2 $*" in\n'
                    f"  'pr ready'*) [ {ready} = 0 ] || echo 'not allowed to ready' >&2; exit {ready} ;;\n"
                    f"  'pr merge'*) [ {merge} = 0 ] || echo 'head commit mismatch' >&2; exit {merge} ;;\n"
                    f"  *headRefOid*) echo {head} ;;\n"
                    f"  *) cat {shlex.quote(self.view)} ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def calls_args(self):
        return [line.rstrip("\x1f").split("\x1f") for line in self.gh_calls()]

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


class MergeDeclineTest(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/merge.sh"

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

import json
import os
import shlex
import stat

import ghstub
from fixture import ScratchCase

REPO = "github.com/owner/repo"
HEAD = "d" * 40
OLD = "e" * 40


class StaleBodyCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.prepare()

    def prepare(self):
        self.reports = os.path.join(self.s.project, "reports")
        os.makedirs(self.reports)
        self.log = os.path.join(self.reports, "run-20261118-1000.md")
        open(self.log, "w").close()
        self.calls = os.path.join(self.s.root, "gh-calls")
        self.gh()

    def gh_text(self, state="OPEN", head=HEAD, patch=0, view=0):
        return ("#!/usr/bin/env bash\n"
                f"echo \"$*\" >> {shlex.quote(self.calls)}\n"
                'case "$*" in\n'
                f"  *PATCH*) exit {patch} ;;\n"
                f"  pr\\ view*|*/pulls/*) [ {view} = 0 ] || {{ echo 'no such PR' >&2; exit 1; }} ;;&\n"
                f"  pr\\ view*) echo '{state} {head}' ;;\n"
                f"  */pulls/*) echo {shlex.quote(json.dumps(ghstub.rest_pr(sha=head, state=state)))} ;;\n"
                "esac\n")

    def gh(self, **world):
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(self.gh_text(**world))
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def saved(self, pr, k, head=HEAD):
        rel = f"reports/pr-{pr}-stale-body-{k}.md"
        with open(os.path.join(self.s.project, rel), "w") as f:
            f.write(f"<!-- stale-body head: {head} -->\nbody\n")
        return rel

    def exists(self, rel):
        return os.path.exists(os.path.join(self.s.project, rel))

    def argv(self, *args):
        cmd, rest = args[0], args[1:]
        if cmd == "check":
            return [cmd, REPO, self.s.project, self.log, *rest]
        if cmd == "open":
            return [cmd, self.s.project, *rest]
        return [cmd, self.s.project, self.log, *rest]

    def sb(self, *args):
        return self.s.run("scripts/stale-body.py", *self.argv(*args))

    def logged(self):
        with open(self.log) as f:
            return [line.split(" ", 1)[1].rstrip("\n") for line in f if line.strip()]

    def gh_calls(self):
        if not os.path.exists(self.calls):
            return []
        with open(self.calls) as f:
            return f.read().splitlines()


class CheckTest(StaleBodyCase):
    def test_matching_head_retries_and_closes(self):
        rel = self.saved(57, 3)
        done = self.sb("check", "57")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(self.exists(rel))
        self.assertEqual(self.logged(), [f"resolved: PR #57 {rel} (retried)"])

    def test_failed_retry_logs_once_and_stays_open(self):
        rel = self.saved(57, 3)
        self.gh(patch=1)
        first = self.sb("check", "57")
        self.sb("check", "57")
        self.assertEqual(first.returncode, 3)
        self.assertIn("open #57 stale-body", first.stdout)
        self.assertTrue(self.exists(rel))
        lines = self.logged()
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith(f"needs-you: PR #57 body retry failed for {rel}: gh api"))

    def test_moved_head_sends_no_patch(self):
        rel = self.saved(57, 3, head=OLD)
        done = self.sb("check", "57")
        self.assertEqual(done.returncode, 3)
        self.assertFalse(any("PATCH" in c for c in self.gh_calls()))
        self.assertTrue(self.logged()[0].startswith(f"needs-you: PR #57 head moved after {rel} was written"))

    def test_older_files_are_superseded(self):
        old = self.saved(57, 2, head=OLD)
        new = self.saved(57, 10)
        self.sb("check", "57")
        self.assertEqual(self.logged(), [f"resolved: PR #57 {old} (superseded)",
                                         f"resolved: PR #57 {new} (retried)"])

    def test_merged_pr_closes_files_and_unsaved_without_patch(self):
        rel = self.saved(57, 3)
        self.sb("unsaved", "57", "1")
        self.gh(state="MERGED")
        done = self.sb("check")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertFalse(self.exists(rel))
        self.assertEqual(self.logged()[1:], [f"resolved: PR #57 {rel} (merged)",
                                             "resolved: PR #57 unsaved (merged)"])
        self.assertFalse(any("PATCH" in c for c in self.gh_calls()))

    def test_failed_read_changes_nothing(self):
        rel = self.saved(57, 3)
        self.gh(view=1)
        done = self.sb("check", "57")
        self.assertEqual(done.returncode, 3)
        self.assertTrue(self.exists(rel))
        self.assertEqual(self.logged(), ["issue: PR #57 state read failed: gh api pulls/57: no such PR"])


class LinesTest(StaleBodyCase):
    def test_sweep_closes_lines_whose_file_the_owner_deleted(self):
        rel = self.saved(57, 3, head=OLD)
        self.sb("check", "57")
        os.remove(os.path.join(self.s.project, rel))
        self.sb("sweep")
        self.sb("sweep")
        self.assertEqual(self.logged()[1:], [f"resolved: PR #57 {rel} (deleted by owner)"])
        self.assertEqual(self.sb("open").stdout, "")

    def test_unsaved_is_logged_once_and_resolved_by_rewrite(self):
        self.sb("unsaved", "57", "1")
        self.sb("unsaved", "57", "1")
        self.assertEqual(len(self.logged()), 1)
        self.assertIn("body rewrite unsaved (next.py exit 1)", self.sb("open", "57").stdout)
        self.sb("resolve", "57", "rewritten")
        self.assertEqual(self.logged()[-1], "resolved: PR #57 unsaved (rewritten)")
        self.assertEqual(self.sb("open").stdout, "")
        self.sb("unsaved", "57", "2")
        self.assertEqual(len(self.logged()), 3, "a failure after a resolved line logs again")

    def test_sweep_skips_unsaved_lines(self):
        self.sb("unsaved", "57", "1")
        self.sb("sweep")
        self.assertEqual(len(self.logged()), 1)

    def test_resolve_superseded_keeps_the_newest_file(self):
        old, new = self.saved(57, 2), self.saved(57, 5)
        self.sb("resolve", "57", "superseded")
        self.assertEqual((self.exists(old), self.exists(new)), (False, True))

    def test_lines_in_an_older_log_count(self):
        older = os.path.join(self.reports, "run-20261117-0900.md")
        with open(older, "w") as f:
            f.write("09:00 needs-you: PR #57 body rewrite unsaved (next.sh exit 1): x\n")
        self.sb("unsaved", "57", "1")
        self.assertEqual(self.logged(), [])
        self.sb("resolve", "57", "replaced")
        self.assertEqual(self.logged(), ["resolved: PR #57 unsaved (replaced by owner)"])

    def test_usage_errors(self):
        for args in (("resolve", "57", "maybe"), ("unsaved", "x", "1")):
            self.assertEqual(self.sb(*args).returncode, 2, args)


class UsageTest(StaleBodyCase):
    def test_usage_errors_name_the_script_and_touch_nothing(self):
        self.saved(57, 3)
        before = os.listdir(self.reports)
        absent = os.path.join(self.s.root, "absent")
        rows = [
            ("no arguments", []),
            ("unknown subcommand", ["frobnicate"]),
            ("check without a log", ["check", REPO, self.s.project]),
            ("check with 100 arguments", self.argv("check", *["57"] * 96)),
            ("check with a zero PR", self.argv("check", "0")),
            ("check with a repo without a slash", ["check", "repo", self.s.project, self.log]),
            ("check with a repo without a slash and a PR", ["check", "repo", self.s.project, self.log, "57"]),
            ("sweep without a log", ["sweep", self.s.project]),
            ("resolve with a bad reason", self.argv("resolve", "57", "maybe")),
            ("unsaved with a bad exit", self.argv("unsaved", "57", "x")),
            ("open with a bad PR", self.argv("open", "x")),
            ("missing project dir", ["sweep", absent, self.log]),
            ("empty log path", ["sweep", self.s.project, ""]),
        ]
        for name, argv in rows:
            with self.subTest(name):
                done = self.s.run("scripts/stale-body.py", *argv)
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertIn("stale-body.py", done.stderr)
                self.assertEqual(done.stdout, "")
        self.assertEqual(self.gh_calls(), [])
        self.assertEqual(sorted(os.listdir(self.reports)), sorted(before))

    def test_check_takes_up_to_99_arguments(self):
        self.assertEqual(self.sb("check", *["57"] * 95).returncode, 0)

    def test_check_reports_an_unsaved_line_written_with_the_old_next_name(self):
        with open(self.log, "w") as f:
            f.write("09:00 needs-you: PR #57 body rewrite unsaved (next.sh exit 1): x\n")
        done = self.sb("check")
        self.assertEqual((done.returncode, done.stdout), (3, "open #57 unsaved\n"))

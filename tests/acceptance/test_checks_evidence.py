import ast
import json
import os
import re
import shlex
import shutil
import stat
import tempfile
import time
import unittest

import ghstub
from fixture import PLUGIN_ROOT, ScratchCase

A, B, C = "a" * 40, "b" * 40, "c" * 40
REPO = "github.com/owner/repo"
HANG = "hang"


class ChecksEvidenceCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.calls = os.path.join(self.s.root, "gh-calls")
        self.reports = os.path.join(self.s.project, "reports")
        os.makedirs(self.reports)
        self.required("[]")

    def required(self, value):
        """Writes REPO.md autoMerge.requiredChecks under the factory the project dir sits in."""
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write(f"---\nautoMerge:\n  maxMergeRisk: high\n  requiredChecks: {value}\n---\n")

    def stub_gh(self, head=A, view_code=0, checks=1, entries=None):
        """A gh that answers the REST reads: the PR with head, and its checks: `entries` when given, else one
        that passes (checks 0) or fails. HANG: the checks read sleeps. self.calls gets each call's arguments."""
        if entries is None:
            entries = [{"name": "ci", "workflow": "", "bucket": "pass" if checks == 0 else "fail"}]
        hang = "  */check-runs*) exec sleep 30 ;;\n" if checks == HANG else ""
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\n' \"$*\" >> {shlex.quote(self.calls)}\n"
                    'case "$*" in\n'
                    f"  */pulls/*) printf '%s\\n' {shlex.quote(json.dumps(ghstub.rest_pr(sha=head)))}; exit {view_code} ;;\n"
                    + hang + ghstub.checks_cases(entries) +
                    "esac\n"
                    "exit 99\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def write_run_log(self, *lines):
        path = os.path.join(self.reports, "run-2026-11-15-1000.md")
        with open(path, "w") as f:
            f.write("# Run\n\n10:00:00 started\n")
            for line in lines:
                f.write(f"10:05:00 {line}\n")
        self.assertTrue(os.path.isfile(path))
        text = open(path).read()
        for line in lines:
            self.assertIn(line, text)
        return text

    def gh_calls(self):
        if not os.path.exists(self.calls):
            return []
        return open(self.calls).read().splitlines()

    def checks_read(self):
        return any("/check-runs" in c for c in self.gh_calls())

    def assert_pin(self, pr, head, out, qualified):
        """The pin is the capture of `^#<pr>: qualified at (\\S+)`; a declined line must not match it
        and must read `not qualified at <head>`."""
        found = re.match(rf"#{pr}: qualified at (\S+)", out)
        if qualified:
            self.assertIsNotNone(found, out)
            self.assertEqual(found.group(1), head, out)
        else:
            self.assertIsNone(found, out)
            self.assertIn(f"not qualified at {head}", out)

    def evidence(self, pr, recorded, *bound):
        return self.s.run("scripts/checks-evidence.py", REPO, pr, recorded, self.s.project, *bound)


class ChecksEvidenceDecisionTest(ChecksEvidenceCase):
    def test_decisions(self):
        # A GREEN that must not count is paired with failing checks, so loosening the GREEN check
        # turns exit 1 into exit 0 without a read of the checks.
        cases = [
            # name, current head, recorded, run-log lines, checks exit, expected exit,
            #   checks read
            ("1 stale recorded head and GREEN at the old head", B, A,
             [f"#12 babysit: GREEN at {A}"], 1, 1, True),
            ("2 GREEN at the current head equal to the recorded head", A, A,
             [f"#12 babysit: GREEN at {A}"], 1, 0, False),
            ("3 GREEN at another SHA", A, A,
             [f"#12 babysit: GREEN at {C}"], 1, 1, True),
            ("4 GREEN for PR 13 and PR 123 only", A, A,
             [f"#13 babysit: GREEN at {A}", f"#123 babysit: GREEN at {A}"], 1, 1, True),
            ("5 GREEN at a prefix of the current head", A, A,
             [f"#12 babysit: GREEN at {A[:-1]}"], 1, 1, True),
            ("5 GREEN at an extension of the current head", A, A,
             [f"#12 babysit: GREEN at {A}a"], 1, 1, True),
            ("6 no logged GREEN, checks pass", A, A,
             ["#12 babysit: started"], 0, 0, True),
            ("6 no logged GREEN, checks fail", A, A,
             ["#12 babysit: started"], 1, 1, True),
            ("GREEN at current head but nothing recorded", A, "",
             [f"#12 babysit: GREEN at {A}"], 1, 1, True),
        ]
        for name, head, recorded, lines, checks, code, checked in cases:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                text = self.write_run_log(*lines)
                if name.startswith("6"):
                    self.assertNotIn("GREEN", text)
                self.stub_gh(head=head, checks=checks)
                done = self.evidence("12", recorded)
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(self.checks_read(), checked, self.gh_calls())
                self.assertTrue(self.gh_calls()[0].endswith("/pulls/12"), self.gh_calls())
                self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
                self.assertIn(head, done.stdout)
                self.assert_pin("12", head, done.stdout, code == 0)

    def test_7_checks_pending_at_the_bound_exit_124_and_leave_no_process(self):
        self.write_run_log("#12 babysit: started")
        self.stub_gh(head=A, checks=HANG)
        start = time.monotonic()
        done = self.evidence("12", A, "2")
        elapsed = time.monotonic() - start
        self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
        self.assertTrue(self.checks_read())
        self.assertIn("pending", done.stdout)
        self.assert_pin("12", A, done.stdout, False)
        self.assertLess(elapsed, 15)

    def test_bound_leaves_no_gh_process_running(self):
        pidfile = os.path.join(self.s.root, "gh-checks-pid")
        self.write_run_log("#12 babysit: started")
        self.stub_gh(head=A, checks=HANG)
        path = os.path.join(self.s.root, "bin", "gh")
        body = open(path).read().replace("exec sleep 30", f"echo $$ > {shlex.quote(pidfile)}; exec sleep 120")
        with open(path, "w") as f:
            f.write(body)
        done = self.evidence("12", A, "2")
        self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
        self.assertTrue(os.path.isfile(pidfile), "the hanging checks read never started")
        with open(pidfile) as f:
            pid = int(f.read())
        self.addCleanup(self._kill_quietly, pid)
        time.sleep(0.5)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    @staticmethod
    def _kill_quietly(pid):
        try:
            os.kill(pid, 9)
        except ProcessLookupError:
            pass

    def test_head_length_matches_what_merge_accepts(self):
        self.write_run_log("#12 babysit: started")
        cases = [
            ("7 digits", "a" * 7, 0, True),
            ("40 digits", A, 0, True),
            ("41 digits", "a" * 41, 1, False),
            ("64 digits", "a" * 64, 1, False),
        ]
        for name, head, code, qualified in cases:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                self.stub_gh(head=head, checks=0)
                done = self.evidence("12", head)
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(self.checks_read(), qualified, self.gh_calls())
                if qualified:
                    self.assert_pin("12", head, done.stdout, True)
                else:
                    self.assertIn("no current head", done.stdout)
                    self.assertNotIn("qualified at", done.stdout)

    def test_8_failed_or_empty_gh_pr_view_fails_closed(self):
        self.write_run_log(f"#12 babysit: GREEN at {A}")
        for name, head, view_code in [("view fails", A, 1), ("empty head", "", 0)]:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                self.stub_gh(head=head, view_code=view_code, checks=0)
                done = self.evidence("12", A)
                self.assertNotEqual(done.returncode, 0, done.stdout)
                self.assertEqual(self.gh_calls(), ["api --hostname github.com repos/owner/repo/pulls/12"])


class RequiredChecksEvidenceTest(ChecksEvidenceCase):
    def test_absent_required_check_is_not_qualified_at_the_bound(self):
        self.required("[ci, e2e]")
        self.write_run_log("#12 babysit: started")
        self.stub_gh(head=A, checks=0, entries=[{"name": "vercel", "workflow": "", "bucket": "pass"},
                                                {"name": "e2e", "workflow": "", "bucket": "pass"}])
        done = self.evidence("12", A, "2")
        self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
        self.assert_pin("12", A, done.stdout, False)
        self.assertIn("required checks absent or pending after 2s: ci)", done.stdout)
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)

    def test_logged_green_does_not_shortcut_a_required_check(self):
        self.write_run_log(f"#12 babysit: GREEN at {A}")
        for value, code, checked in (("[ci]", 124, True), ("[]", 0, False)):
            with self.subTest(value):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                self.required(value)
                self.stub_gh(head=A, checks=0, entries=[{"name": "vercel", "workflow": "", "bucket": "pass"}])
                done = self.evidence("12", A, "2")
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(self.checks_read(), checked, self.gh_calls())

    def test_logged_green_does_not_qualify_a_skipped_required_check(self):
        self.write_run_log(f"#12 babysit: GREEN at {A}")
        for value, code, checked in (("[ci]", 1, True), ("[]", 0, False)):
            with self.subTest(value):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                self.required(value)
                self.stub_gh(head=A, checks=0, entries=[{"name": "ci", "workflow": "", "bucket": "skipping"}])
                done = self.evidence("12", A, "2")
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(self.checks_read(), checked, self.gh_calls())
                self.assert_pin("12", A, done.stdout, code == 0)

    def test_malformed_required_checks_exit_5_before_any_gh_call(self):
        self.write_run_log(f"#12 babysit: GREEN at {A}")
        for name, write in (("scalar", lambda: self.required("ci")),
                            ("no REPO.md", lambda: os.remove(os.path.join(self.s.factory, "REPO.md")))):
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                write()
                self.stub_gh(head=A, checks=0)
                done = self.evidence("12", A)
                self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
                self.assertNotIn("qualified at", done.stdout)
                self.assertIn("autoMerge.requiredChecks", done.stdout)
                self.assertIn("autoMerge.requiredChecks", done.stderr)
                self.assertEqual(self.gh_calls(), [])


STUB_REQUIRED = """import os, sys
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "args"), "a") as f:
    f.write(repr(sys.argv[1:]) + "\\n")
code = int(os.environ["STUB_CODE"])
if code:
    sys.exit(code)
print("ci")
"""


class RequiredChecksCallTest(ChecksEvidenceCase):
    def scripts_dir(self):
        """A scripts dir holding both scripts, ghapi.py, plugin.py, and a stub required-checks.py."""
        d = os.path.join(self.s.root, "scripts-copy")
        os.makedirs(d)
        for name in ("checks-evidence.py", "ci-wait.py", "ghapi.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), d)
        with open(os.path.join(d, "required-checks.py"), "w") as f:
            f.write(STUB_REQUIRED)
        return d

    def run_copy(self, d, code):
        return self.s.run(os.path.join(d, "checks-evidence.py"), REPO, "12", A, self.s.project, "2",
                          env={"STUB_CODE": str(code)})

    def stub_calls(self, d):
        path = os.path.join(d, "args")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return f.read().splitlines()

    def test_the_names_come_from_one_call_of_the_py_with_the_factory_dir(self):
        d = self.scripts_dir()
        self.stub_gh(head=A, checks=0, entries=[{"name": "vercel", "workflow": "", "bucket": "pass"}])
        done = self.run_copy(d, 0)
        self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
        self.assertIn("required checks absent or pending after 2s: ci)", done.stdout)
        calls = self.stub_calls(d)
        # checks-evidence.py reads the names once and its copy of ci-wait.py reads them once more.
        self.assertEqual(calls, [repr([self.s.factory])] * 2)

    def test_exit_5_of_the_py_exits_5_before_any_gh_call(self):
        d = self.scripts_dir()
        self.stub_gh(head=A, checks=0)
        done = self.run_copy(d, 5)
        self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
        self.assertIn("autoMerge.requiredChecks", done.stdout)
        self.assertIn("REPO.md", done.stdout)
        self.assertEqual(self.stub_calls(d), [repr([self.s.factory])])
        self.assertEqual(self.gh_calls(), [])


class StubbedCiWaitTest(ChecksEvidenceCase):
    def run_with_stub(self, body, bound="2"):
        """checks-evidence.py in a scripts dir whose ci-wait.py is a stub running `body`."""
        d = tempfile.mkdtemp(dir=self.s.root)
        for name in ("checks-evidence.py", "required-checks.py", "ghapi.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), d)
        with open(os.path.join(d, "ci-wait.py"), "w") as f:
            f.write("import sys\n" + body)
        self.stub_gh(head=A, checks=0)
        return self.s.run(os.path.join(d, "checks-evidence.py"), REPO, "12", A, self.s.project, *([bound] if bound else []))

    def test_the_py_runs_and_both_names_of_its_bound_line_name_the_absent_checks(self):
        for name in ("ci-wait.sh", "ci-wait.py"):
            with self.subTest(name):
                done = self.run_with_stub(
                    f'print("{name}: bound 2s reached; required checks absent or pending: ci, e2e", file=sys.stderr)\n'
                    "sys.exit(124)\n")
                self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
                self.assertEqual(done.stdout, f"#12: not qualified at {A} (required checks absent or pending after 2s: ci, e2e)\n")

    def test_a_failing_stub_is_named_by_its_py_name(self):
        done = self.run_with_stub("sys.exit(7)\n")
        self.assertEqual(done.returncode, 7, done.stdout + done.stderr)
        self.assertEqual(done.stdout, f"#12: not qualified at {A} (ci-wait.py exited 7)\n")


    def test_a_signal_death_exits_128_plus_the_signal(self):
        done = self.run_with_stub("import os, signal\nos.kill(os.getpid(), signal.SIGTERM)\n")
        self.assertEqual(done.returncode, 143, done.stdout + done.stderr)
        self.assertEqual(done.stdout, f"#12: not qualified at {A} (ci-wait.py exited 143)\n")

    def test_ci_wait_gets_the_repo_pr_interval_factory_and_bound(self):
        for bound, expected in (("7", "7"), (None, "300")):
            with self.subTest(bound):
                done = self.run_with_stub("print(sys.argv[1:])\n", bound)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout, f"#12: qualified at {A} (checks passed)\n")
                self.assertEqual(done.stderr, repr([REPO, "12", "30", "--factory", self.s.factory, "--bound", expected]) + "\n")


class TrailingSlashTest(ChecksEvidenceCase):
    def test_the_factory_is_the_grandparent_of_a_project_dir_with_a_trailing_slash(self):
        os.remove(os.path.join(self.s.factory, "REPO.md"))
        self.stub_gh(head=A, checks=0)
        done = self.s.run("scripts/checks-evidence.py", REPO, "12", A, self.s.project + "/")
        self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
        self.assertIn(f"in {self.s.factory}/REPO.md is unreadable", done.stdout)


class ChecksEvidenceUsageTest(ChecksEvidenceCase):
    def test_usage_errors_exit_2_without_calling_gh(self):
        self.stub_gh(head=A, checks=0)
        project = self.s.project
        cases = [
            ("missing project dir", (REPO, "12", A)),
            ("old shape, babysit true", (REPO, "12", A, project, "true")),
            ("old shape, babysit false", (REPO, "12", A, project, "false")),
            ("old shape with a bound", (REPO, "12", A, project, "true", "2")),
            ("non-numeric pr", (REPO, "x12", A, project)),
            ("zero pr", (REPO, "0", A, project)),
            ("non-ASCII digit pr", (REPO, "\u0661\u0662", A, project)),
            ("non-ASCII digit bound", (REPO, "12", A, project, "\u0661")),
            ("empty repo", ("", "12", A, project)),
            ("empty project dir", (REPO, "12", A, "")),
            ("zero bound", (REPO, "12", A, project, "0")),
        ]
        for name, args in cases:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                done = self.s.run("scripts/checks-evidence.py", *args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("usage: checks-evidence.py ", done.stderr)
                self.assertNotIn(".sh", done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertEqual(self.gh_calls(), [])

    def test_header_lists_arguments_and_exit_codes(self):
        with open(os.path.join(PLUGIN_ROOT, "scripts", "checks-evidence.py")) as f:
            header = ast.get_docstring(ast.parse(f.read()))
        for text in ("<host/owner/repo>", "<pr>", "<recorded-head>", "<project-dir>",
                     "[bound-seconds]", "Exit 0:", "Exit 1:", "Exit 2:", "Exit 124:",
                     "`#<pr> babysit: GREEN at <current head>`"):
            self.assertIn(text, header)
        for text in ("<true|false>", "Exit 3:"):
            self.assertNotIn(text, header)


class ChecksEvidenceAllowTest(ScratchCase):
    def test_plain_allow_adds_the_checks_evidence_rule(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        rule = "Bash(python3 %s/scripts/checks-evidence.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn(rule, out)
        self.assertIn(rule, json.load(open(settings))["permissions"]["allow"])


if __name__ == "__main__":
    unittest.main()

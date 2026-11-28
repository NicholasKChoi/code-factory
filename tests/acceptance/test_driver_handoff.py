import contextlib
import importlib.util
import io
import os
import subprocess
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "driver-handoff.py")

# One valid line per kind, in the forms run-pass.py writes.
RETURN = "h1 ENG-1 return review reports/ENG-1-review-2.md BLOCKER review BLOCKER"
ERROR = "h2 ENG-2 error - - - driver error at review"
STATE = "h3 ENG-3 state - - - usage-limit"
H10 = "h10 ENG-8 state - - - usage-limit"
BATCH = "h4 batch-ENG-4-ENG-5 return tech-lead reports/batch-ENG-4-ENG-5-tech-lead-1.md OPENED pr: lines miss ENG-5"
CI = "h5 ENG-6 ci babysitter - 1 #12"
AUTO_MERGE = "h6 ENG-7 auto-merge - - - #13"
DRIVER_LINES = [RETURN, ERROR, STATE, BATCH, CI, AUTO_MERGE]


class HandoffCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.project = os.path.join(self.s.root, "project")
        os.makedirs(os.path.join(self.project, "reports"))
        self.path = os.path.join(self.project, "reports", "driver-handoff.md")

    def write(self, *lines):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    def content(self):
        with open(self.path, "rb") as f:
            return f.read()

    def handoff(self, *args):
        return subprocess.run(["python3", SCRIPT, *args], capture_output=True, text=True, timeout=TIMEOUT,
                              env=self.s.env)

    def list(self):
        return self.handoff("list", self.project)

    def done(self, key):
        return self.handoff("done", self.project, key)


class ListTest(HandoffCase):
    def test_one_valid_line_of_each_kind_prints_in_file_order(self):
        lines = [AUTO_MERGE, RETURN, ERROR, STATE, CI]
        self.write(lines[0], "", *lines[1:])
        done = self.list()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["line: " + ln for ln in lines])

    def test_no_file_exits_1_with_no_output(self):
        done = self.list()
        self.assertEqual((done.returncode, done.stdout), (1, ""))

    def test_lines_the_driver_writes_are_valid(self):
        for line in DRIVER_LINES:
            with self.subTest(line.split(" ")[0]):
                self.write(line)
                done = self.list()
                self.assertEqual(done.stdout, f"line: {line}\n")
                self.assertEqual(done.returncode, 0)

    def test_malformed_lines_exit_3_and_valid_lines_still_print(self):
        cases = [
            ("too few fields", "h9 ENG-9 error - - -"),
            ("an empty field", "h9 ENG-9 error - -  why"),
            ("a why of only spaces", "h9 ENG-9 error - - -  "),
            ("a key not h<digits>", "x9 ENG-9 error - - - why"),
            ("unknown kind", "h9 ENG-9 retry - - - why"),
            ("unknown agent", "h9 ENG-9 error simplify - - why"),
            ("key reused from an earlier line", "h1 ENG-9 error - - - why"),
            ("return with - agent", "h9 ENG-9 return - reports/r.md APPROVE why"),
            ("return with - report", "h9 ENG-9 return review - APPROVE why"),
            ("return with - word", "h9 ENG-9 return review reports/r.md - why"),
            ("ci whose agent is not babysitter", "h9 ENG-9 ci review - 1 #12"),
            ("ci whose why is not #<n>", "h9 ENG-9 ci babysitter - 1 12"),
            ("auto-merge whose why is not #<n>", "h9 ENG-9 auto-merge - - - 13"),
        ]
        for name, bad in cases:
            with self.subTest(name):
                self.write(RETURN, bad, STATE)
                done = self.list()
                self.assertEqual(done.stdout.splitlines(),
                                 [f"line: {RETURN}", f"malformed: 2 {bad}", f"line: {STATE}"])
                self.assertEqual(done.returncode, 3)


class DoneTest(HandoffCase):
    def test_removes_only_the_keyed_line_keeping_order(self):
        self.write(RETURN, ERROR, H10)
        done = self.done("h1")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.content(), f"{ERROR}\n{H10}\n".encode())

    def test_removing_the_last_line_deletes_the_file(self):
        self.write(STATE, "")
        done = self.done("h3")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(os.path.exists(self.path))

    def test_absent_key_or_no_file_exits_1_and_changes_nothing(self):
        self.write(RETURN, ERROR)
        before = self.content()
        done = self.done("h7")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.content(), before)
        os.remove(self.path)
        done = self.done("h1")
        self.assertEqual(done.returncode, 1)
        self.assertFalse(os.path.exists(self.path))

    def test_rerun_of_a_retired_key_is_a_no_op(self):
        self.write(RETURN, ERROR, STATE)
        self.assertEqual(self.done("h2").returncode, 0)
        listed = self.list()
        self.assertEqual(listed.stdout.splitlines(), [f"line: {RETURN}", f"line: {STATE}"])
        before = self.content()
        again = self.done("h2")
        self.assertEqual(again.returncode, 1)
        self.assertEqual(self.content(), before)

    def test_failed_rewrite_exits_4_and_keeps_the_file(self):
        spec = importlib.util.spec_from_file_location("driver_handoff", SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.write(RETURN, ERROR)
        before = self.content()
        err = io.StringIO()
        with mock.patch.object(mod.os, "replace", side_effect=OSError("disk full")), \
                contextlib.redirect_stderr(err):
            code = mod.main(["done", self.project, "h1"])
        self.assertEqual(code, 4)
        self.assertIn("disk full", err.getvalue())
        self.assertEqual(self.content(), before)
        self.assertEqual(os.listdir(os.path.dirname(self.path)), ["driver-handoff.md"])


class UsageTest(HandoffCase):
    def test_usage_errors_exit_2(self):
        cases = [
            ("no subcommand", ()),
            ("unknown subcommand", ("show", self.project)),
            ("list without PROJECT_DIR", ("list",)),
            ("done without PROJECT_DIR", ("done",)),
            ("done without key", ("done", self.project)),
            ("list with an extra argument", ("list", self.project, "h1")),
        ]
        self.write(RETURN)
        before = self.content()
        for name, args in cases:
            with self.subTest(name):
                done = self.handoff(*args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
        self.assertEqual(self.content(), before)


if __name__ == "__main__":
    unittest.main()

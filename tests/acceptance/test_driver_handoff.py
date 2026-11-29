import contextlib
import importlib.util
import io
import json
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

    def test_two_spaces_in_the_why_are_kept_but_not_before_it(self):
        cases = [
            ("inside the why", "h9 ENG-9 error - - - lint  failed", "line: "),
            ("at the start of the why", "h9 ENG-9 error - - -  lint failed", "line: "),
            ("before the why", "h9 ENG-9 error -  - lint failed", "malformed: 1 "),
        ]
        for name, line, prefix in cases:
            with self.subTest(name):
                self.write(line)
                done = self.list()
                self.assertEqual(done.stdout, f"{prefix}{line}\n")
                self.assertEqual(done.returncode, 0 if prefix == "line: " else 3)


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
        self.write(H10, ERROR)
        before = self.content()
        done = self.done("h1")
        self.assertEqual(self.content(), before)
        self.assertEqual(done.returncode, 1)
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
        self.assertEqual(self.content(), before)
        self.assertEqual(again.returncode, 1)

    def test_removes_a_later_malformed_line_reusing_the_key(self):
        reused = "h1 ENG-9 error - - - reused key"
        self.write(RETURN, ERROR, reused, STATE)
        self.assertIn(f"malformed: 3 {reused}", self.list().stdout.splitlines())
        done = self.done("h1")
        self.assertEqual(done.returncode, 0, done.stderr)
        listed = self.list()
        self.assertEqual(listed.stdout.splitlines(), [f"line: {ERROR}", f"line: {STATE}"])
        self.assertEqual(listed.returncode, 0)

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


class RouteTest(HandoffCase):
    def setUp(self):
        super().setUp()
        self.graph_path = os.path.join(self.project, "TASK-GRAPH.md")
        self.checkpoint_path = os.path.join(self.project, "checkpoint.json")

    def state(self, statuses, open_prs=(), checkpoint=None):
        rows = "".join(f"| {rid} | {status} |\n" for rid, status in statuses.items())
        with open(self.graph_path, "w", encoding="utf-8") as f:
            f.write("# Task graph\n\n| id | status |\n|----|--------|\n" + rows)
        if checkpoint is None:
            checkpoint = json.dumps({"openPRs": {n: {"headSha": "abc"} for n in open_prs}}, indent=2)
        with open(self.checkpoint_path, "w", encoding="utf-8") as f:
            f.write(checkpoint)

    def snapshot(self):
        out = {}
        for path in (self.path, self.graph_path, self.checkpoint_path):
            if os.path.exists(path):
                with open(path, "rb") as f:
                    out[path] = f.read()
        return out

    def route(self, key, *state):
        before = self.snapshot()
        done = self.handoff("route", self.project, key, *state)
        self.assertEqual(self.snapshot(), before, "route changed a file")
        return done

    def assert_retired(self, done, key):
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, rf"\Aretire: {key} \S[^\n]*\n\Z")

    def test_state_line_relaunches_only_an_in_progress_row(self):
        for status in ("in_progress", "ready", "rework", "tested"):
            with self.subTest(status):
                self.write(STATE)
                self.state({"ENG-3": status})
                done = self.route("h3")
                if status == "in_progress":
                    self.assertEqual((done.returncode, done.stdout), (0, "relaunch: h3 ENG-3\n"), done.stderr)
                else:
                    self.assert_retired(done, "h3")

    def test_return_and_error_lines_route_by_kind(self):
        for line, expected in ((RETURN, "route: h1 return\n"), (ERROR, "route: h2 error\n")):
            with self.subTest(expected):
                self.write(line)
                self.state({"ENG-1": "in_review", "ENG-2": "in_review"})
                done = self.route(line.split(" ")[0])
                self.assertEqual((done.returncode, done.stdout), (0, expected), done.stderr)

    def test_ci_and_auto_merge_route_only_a_live_pr(self):
        cases = [
            ("live", "in_review", True, "OPEN"),
            ("merged PR", "in_review", True, "MERGED"),
            ("closed PR", "in_review", True, "CLOSED"),
            ("row moved off in_review", "tested", True, "OPEN"),
            ("no openPRs entry for the PR", "in_review", False, "OPEN"),
        ]
        for line, kind in ((CI, "ci"), (AUTO_MERGE, "auto-merge")):
            key, rid, n = line.split(" ")[0], line.split(" ")[1], line.split(" ")[-1][1:]
            for name, status, recorded, pr_state in cases:
                with self.subTest(kind=kind, case=name):
                    self.write(line)
                    self.state({rid: status}, open_prs=[n if recorded else "99"])
                    done = self.route(key, pr_state)
                    if name == "live":
                        self.assertEqual((done.returncode, done.stdout), (0, f"route: {key} {kind} #{n}\n"),
                                         done.stderr)
                    else:
                        self.assert_retired(done, key)

    def test_exits(self):
        malformed = "h9 ENG-9 retry - - - why"
        cases = [
            ("no handoff file", None, ("h1",), None, 1),
            ("key absent", [RETURN], ("h7",), None, 1),
            ("key only a malformed line holds", [RETURN, malformed], ("h9",), None, 1),
            ("ci without a PR state", [CI], ("h5",), None, 2),
            ("auto-merge without a PR state", [AUTO_MERGE], ("h6",), None, 2),
            ("ci with an unknown PR state", [CI], ("h5", "open"), None, 2),
            ("return given a PR state", [RETURN], ("h1", "OPEN"), None, 2),
            ("state given a PR state", [STATE], ("h3", "OPEN"), None, 2),
            ("state line with no graph row", [H10], ("h10",), None, 4),
            ("unparsable checkpoint.json", [CI], ("h5", "OPEN"), "{not json", 4),
        ]
        for name, lines, args, checkpoint, code in cases:
            with self.subTest(name):
                if os.path.exists(self.path):
                    os.remove(self.path)
                if lines:
                    self.write(*lines)
                self.state({"ENG-1": "in_review", "ENG-3": "in_progress", "ENG-6": "in_review"},
                           open_prs=["12"], checkpoint=checkpoint)
                done = self.route(*args)
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "")


class UsageTest(HandoffCase):
    def test_usage_errors_exit_2(self):
        cases = [
            ("no subcommand", ()),
            ("unknown subcommand", ("show", self.project)),
            ("list without PROJECT_DIR", ("list",)),
            ("done without PROJECT_DIR", ("done",)),
            ("done without key", ("done", self.project)),
            ("list with an extra argument", ("list", self.project, "h1")),
            ("route without key", ("route", self.project)),
            ("route with an extra argument", ("route", self.project, "h7", "OPEN", "x")),
        ]
        self.write(RETURN)
        for name, args in cases:
            with self.subTest(name):
                done = self.handoff(*args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()

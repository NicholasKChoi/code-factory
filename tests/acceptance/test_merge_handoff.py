import os
import subprocess
import sys

from fixture import PLUGIN_ROOT, TIMEOUT
from test_automerge import HEAD, PASS, AutomergeCase
from test_merge_message import REPO

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
TIP = "d" * 40


class HandOffTest(AutomergeCase):
    """merge.py qualify, open, and refresh are their child script's exit code, stdout, and stderr."""

    def child(self, name, *args, env=None):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, name), *args], cwd=self.s.code,
                              env=dict(self.s.env, **(env or {})), capture_output=True, text=True, timeout=TIMEOUT)

    def merge(self, *args, env=None):
        return subprocess.run([sys.executable, os.path.join(SCRIPTS, "merge.py"), *args], cwd=self.s.code,
                              env=dict(self.s.env, **(env or {})), capture_output=True, text=True, timeout=TIMEOUT)

    def same(self, name, merge_args, child_args, code, env=None):
        got = self.merge(*merge_args, env=env)
        want = self.child(name, *child_args, env=env)
        self.assertEqual(got.returncode, code, got.stdout + got.stderr)
        self.assertEqual((got.returncode, got.stdout, got.stderr), (want.returncode, want.stdout, want.stderr))
        return got

    def test_qualify_returns_automerge_output_for_each_of_its_exits(self):
        args = ["qualify", REPO, "12", self.s.project, "batch", self.log]
        for name, world, gate, checks, code in (
                ("qualified", {}, "pass", PASS, 0),
                ("declined", {}, "fail", PASS, 3),
                ("nothing qualifies", {"maximum": ""}, "pass", PASS, 4)):
            with self.subTest(name):
                self.world(**world)
                got = self.same("automerge.py", args + [gate, checks], args + [gate, checks], code)
                if code == 0:
                    self.assertTrue(got.stdout.startswith("qualified #12 "), got.stdout)

    def test_open_lists_an_open_decline_as_automerge_does(self):
        self.logged("09:00 needs-you: #12 not auto-merged: stack")
        got = self.same("automerge.py", ["open", self.s.project], ["open", self.s.project], 0)
        self.assertIn("open #12 needs-you: #12 not auto-merged: stack", got.stdout)

    def test_refresh_returns_the_skip_line_and_the_failed_exit_as_refresh_does(self):
        env = {"CODE_FACTORY_REFRESH_READS": "1", "CODE_FACTORY_REFRESH_INTERVAL": "0"}
        args = [REPO, "12", self.s.project, "main", TIP]
        skip = self.same("refresh.py", ["refresh", *args], args, 0, env)
        self.assertEqual(skip.stdout, "")
        self.assertNotEqual(skip.stderr, "")
        self.graph([("ENG-2", "", "in_review", "12")])
        self.logged("09:01 needs-you: #12 not auto-merged: checks-failed ci red head " + HEAD, name="run-20261220-0901.md")
        self.write(os.path.join(self.s.project, "checkpoint.json"), "{")
        failed = self.same("refresh.py", ["refresh", *args], args, 1, env)
        self.assertIn("refresh: #12 failed at " + TIP, failed.stdout)

import os
import subprocess
import sys

from fixture import PLUGIN_ROOT, ScratchCase
from test_ticket_lint_invariants import TICKET

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py")
FLAGS = ["--graph", "--invariants", "--repo-md"]


class LintArgsCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets)
        self.ok = self.write("T-001-title.md", TICKET.format(inv="none", scope="- `x.py`: edit"))
        self.missing = os.path.join(self.tickets, "absent.md")

    def write(self, name, text, mode="w"):
        path = os.path.join(self.tickets, name)
        with open(path, mode) as f:
            f.write(text)
        return path

    def lint(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.s.root,
                              capture_output=True, text=True, timeout=60)

    def assert_rejected(self, done, name):
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
        self.assertIn(name, done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_missing_ticket_path(self):
        self.assert_rejected(self.lint(self.missing), self.missing)

    def test_missing_flag_file(self):
        for flag in FLAGS:
            with self.subTest(flag=flag):
                self.assert_rejected(self.lint(flag, self.missing, self.ok), self.missing)

    def test_flag_without_value(self):
        for flag in FLAGS + ["--spec"]:
            with self.subTest(flag=flag):
                self.assert_rejected(self.lint(self.ok, flag), flag)
        self.assert_rejected(self.lint(self.ok, "--spec", "repo"), "--spec")

    def test_one_bad_argument_lints_nothing(self):
        bad = self.write("T-002-bad.md", "no sections\n")
        self.assert_rejected(self.lint(bad, self.missing), self.missing)

    def test_non_utf8_ticket(self):
        bad = self.write("T-003-bin.md", b"\xff\xfe\x00bad", mode="wb")
        self.assert_rejected(self.lint(bad), bad)

    def test_valid_inputs_keep_their_results(self):
        self.assertEqual(self.lint(self.ok).returncode, 0)
        self.assertEqual(self.lint(self.tickets).returncode, 0)
        plain = self.write("notes.md", "just text\n")
        done = self.lint(plain)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(": section:", done.stdout)

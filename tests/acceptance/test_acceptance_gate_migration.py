"""migrations/023-acceptance-gate.py adds `acceptanceGate: all` to a REPO.md that lacks it."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "023-acceptance-gate.py")


class AcceptanceGateMigration(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-023-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.path = os.path.join(self.state, "REPO.md")
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md"), "rb") as f:
            self.template = f.read().splitlines(keepends=True)
        self.at = next(i for i, line in enumerate(self.template) if line.startswith(b"acceptanceGate: all "))
        self.field = self.template[self.at:self.at + 3]
        self.before = self.template[:self.at] + self.template[self.at + 3:]

    def migrate(self, lines=None, args=None, code=0):
        if lines is not None:
            with open(self.path, "wb") as f:
                f.writelines(lines)
        done = subprocess.run([sys.executable, MIGRATION, *(args if args is not None else [self.state])],
                              capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout

    def read(self):
        with open(self.path, "rb") as f:
            return f.read().splitlines(keepends=True)

    def test_the_result_is_the_template_and_a_second_run_changes_nothing(self):
        self.assertIn("after acceptanceHarness", self.migrate(self.before))
        self.assertEqual(self.read(), self.template)
        self.assertIn("already set", self.migrate())
        self.assertEqual(self.read(), self.template)

    def test_without_a_harness_line_it_goes_before_the_closing_line(self):
        self.assertIn("at the end", self.migrate([b"---\n", b"host: x \xff\n", b"---\n", b"acceptanceHarness: x\n"]))
        self.assertEqual(self.read(), [b"---\n", b"host: x \xff\n", *self.field, b"---\n", b"acceptanceHarness: x\n"])

    def test_an_owner_value_no_front_matter_and_no_file_are_left_alone(self):
        for lines in ([b"---\n", b"acceptanceGate: high\n", b"---\n"], [b"# Notes\n"], []):
            with self.subTest(lines):
                self.migrate(lines)
                self.assertEqual(self.read(), lines)
        os.remove(self.path)
        self.assertIn("no REPO.md", self.migrate())
        self.assertFalse(os.path.exists(self.path))

    def test_usage(self):
        self.migrate(args=[], code=2)


if __name__ == "__main__":
    unittest.main()

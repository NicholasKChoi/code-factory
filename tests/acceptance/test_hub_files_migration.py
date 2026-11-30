"""migrations/013-hub-files.sh adds `hubFiles: []` to a REPO.md that lacks it."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "013-hub-files.sh")
TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "REPO.md")


def template_lines():
    with open(TEMPLATE) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("hubFiles:"))
    end = at + 1
    while lines[end].startswith("  "):
        end += 1
    return lines, lines[:at - 1] + lines[end:]


FULL, BEFORE = template_lines()


class HubFilesMigration(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-013-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.path = os.path.join(self.state, "REPO.md")

    def write(self, lines):
        with open(self.path, "w") as f:
            f.writelines(lines)

    def read(self):
        with open(self.path) as f:
            return f.readlines()

    def migrate(self, *args):
        done = subprocess.run(["bash", MIGRATION, *(args or (self.state,))], capture_output=True,
                              text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_field_lands_after_criticalPaths_exactly_as_the_template_has_it(self):
        self.assertNotEqual(BEFORE, FULL)
        self.write(BEFORE)
        self.assertIn("after criticalPaths", self.migrate())
        self.assertEqual(self.read(), FULL)

    def test_without_criticalPaths_the_field_goes_at_the_end_of_the_front_matter(self):
        self.write(["---\n", "host: github.com\n", "---\n", "body\n"])
        self.assertIn("at the end of the front matter", self.migrate())
        self.assertEqual(self.read()[:2], ["---\n", "host: github.com\n"])
        self.assertTrue(self.read()[2].startswith("hubFiles: []"))
        self.assertEqual(self.read()[-2:], ["---\n", "body\n"])

    def test_second_run_and_existing_field_leave_the_file_unchanged(self):
        self.write(BEFORE)
        self.migrate()
        first = self.read()
        self.assertEqual(sum(line.startswith("hubFiles:") for line in first), 1)
        self.migrate()
        self.assertEqual(self.read(), first)
        kept = list(BEFORE)
        kept[BEFORE.index("---\n", 1):BEFORE.index("---\n", 1)] = ["hubFiles:\n", "  - docs/guide.md\n"]
        self.write(kept)
        self.migrate()
        self.assertEqual(self.read(), kept)

    def test_missing_file_or_front_matter_is_left_alone(self):
        self.migrate()
        self.assertFalse(os.path.exists(self.path))
        plain = ["# Repo notes\n", "hubFilesless: x\n"]
        self.write(plain)
        self.migrate()
        self.assertEqual(self.read(), plain)

    def test_wrong_argument_count_exits_2(self):
        for args in ([], [self.state, "x"]):
            with self.subTest(args=args):
                done = subprocess.run(["bash", MIGRATION, *args], capture_output=True, text=True,
                                      timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertIn("usage: 013-hub-files.sh <state-dir>", done.stderr)

    def test_headers_mark_it_optional_and_unattended(self):
        with open(MIGRATION) as f:
            head = [line.strip("# \n") for line in f.readlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)


if __name__ == "__main__":
    unittest.main()

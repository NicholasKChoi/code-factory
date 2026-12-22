"""The required-checks migration adds `requiredChecks: []` to a REPO.md autoMerge block that lacks it."""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "REPO.md")


def migration():
    found = glob.glob(os.path.join(PLUGIN_ROOT, "migrations", "[0-9][0-9][0-9]-required-checks.sh"))
    assert len(found) == 1, found
    return found[0]


def template_lines():
    """The template without its requiredChecks line and that line's comment lines, and those lines."""
    with open(TEMPLATE) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("  requiredChecks:"))
    end = at + 1
    while re.match(r"   +#", lines[end]):
        end += 1
    return lines[:at] + lines[end:], lines[at:end]


BEFORE, FIELD = template_lines()


class RequiredChecksMigration(unittest.TestCase):
    def setUp(self):
        self.migration = migration()
        self.state = tempfile.mkdtemp(prefix="cf-migration-required-checks-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.path = os.path.join(self.state, "REPO.md")

    def write(self, lines):
        with open(self.path, "w") as f:
            f.writelines(lines)

    def read(self):
        with open(self.path) as f:
            return f.readlines()

    def migrate(self):
        done = subprocess.run(["bash", self.migration, self.state], capture_output=True, text=True,
                              timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_adds_the_template_line_once_at_each_anchor(self):
        self.assertEqual(len(FIELD), 2, FIELD)
        require = next(i for i, line in enumerate(BEFORE) if line.startswith("  requireChecks:"))
        no_require = BEFORE[:require] + BEFORE[require + 1:]
        last = next(i for i, line in enumerate(no_require) if line.startswith("  admin:")) + 1
        self.assertFalse(no_require[last].startswith(" "), no_require[last])
        commented = BEFORE[:require + 1] + ["                                  #   a continuation\n"] + BEFORE[require + 1:]
        # name, REPO.md lines, index the field goes at, anchor named on stdout
        for name, lines, at, where in [
            ("after requireChecks", BEFORE, require + 1, "after requireChecks"),
            ("after requireChecks' comment lines", commented, require + 2, "after requireChecks"),
            ("at the block's end", no_require, last, "at the end of the autoMerge block"),
        ]:
            with self.subTest(name):
                self.write(lines)
                out = self.migrate()
                self.assertEqual(self.read(), lines[:at] + FIELD + lines[at:])
                self.assertIn(where, out)
                self.migrate()
                self.assertEqual(self.read(), lines[:at] + FIELD + lines[at:])

    def test_existing_value_is_kept(self):
        for value in (" []", " [ci, \"e2e / chrome\"]   # ours", "\n    - ci"):
            with self.subTest(value):
                kept = [line.replace("  requireChecks: true", f"  requireChecks: true\n  requiredChecks:{value}")
                        for line in BEFORE]
                self.write(kept)
                out = self.migrate()
                self.assertEqual(self.read(), "".join(kept).splitlines(keepends=True))
                self.assertIn("already set", out)

    def test_missing_file_or_block_is_left_alone(self):
        self.assertIn("no REPO.md", self.migrate())
        self.assertFalse(os.path.exists(self.path))
        no_block = [line for line in BEFORE if not line.startswith(("autoMerge:", "  maxMergeRisk:",
                                                                   "  requireChecks:", "  method:", "  admin:"))]
        no_block = [line for line in no_block if "risk is at or below this" not in line]
        self.write(no_block)
        self.assertIn("no autoMerge block", self.migrate())
        self.assertEqual(self.read(), no_block)

    def test_listed_pending_one_version_below_and_template_at_least_its_number(self):
        number = int(os.path.basename(self.migration)[:3])
        self.write([re.sub(r"^stateVersion:\s*\d+", f"stateVersion: {number - 1}", line) for line in BEFORE])
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "state-version.py"), self.state],
                              capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("%s optional" % os.path.realpath(self.migration), done.stdout.splitlines())
        with open(self.migration) as f:
            head = [line.strip("# \n") for line in f.readlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)
        with open(TEMPLATE) as f:
            version = int(re.search(r"(?m)^stateVersion:\s*(\d+)", f.read()).group(1))
        self.assertGreaterEqual(version, number)

    def test_wrong_argument_count_exits_2(self):
        for args in ([], [self.state, "x"]):
            with self.subTest(args=args):
                done = subprocess.run(["bash", self.migration, *args], capture_output=True, text=True,
                                      timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertIn("usage: ", done.stderr)


if __name__ == "__main__":
    unittest.main()

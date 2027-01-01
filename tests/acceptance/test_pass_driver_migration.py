"""migrations/012-pass-driver.sh adds `passDriver: session` to a REPO.md that lacks it."""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "012-pass-driver.sh")
TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "REPO.md")


# The lines the frozen migration writes; the template's comment has changed since.
FIELD = [
    "passDriver: session               # session (default): every drive-loop pass is a `drive once` session;\n",
    "                                  #   script: a drive loop without --lean runs scripts/run-pass.py for\n",
    "                                  #   `run` passes, and a session when the driver hands off\n",
]


def template_without_field():
    with open(TEMPLATE) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("passDriver:"))
    end = at + 1
    while lines[end].startswith("  ") and lines[end].lstrip().startswith("#"):
        end += 1
    return lines[:at] + lines[end:]


BEFORE = template_without_field()


def block_end(lines, key):
    """Index just past key's line and its indented lines."""
    i = next(i for i, line in enumerate(lines) if line.startswith(key + ":")) + 1
    while lines[i].startswith((" ", "\t")):
        i += 1
    return i


def without_block(lines, key):
    at = next(i for i, line in enumerate(lines) if line.startswith(key + ":"))
    return lines[:at] + lines[block_end(lines, key):]


class PassDriverMigration(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-012-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.path = os.path.join(self.state, "REPO.md")

    def write(self, lines):
        with open(self.path, "w") as f:
            f.writelines(lines)

    def read(self):
        with open(self.path) as f:
            return f.readlines()

    def run_migration(self, *args):
        return subprocess.run(["bash", MIGRATION, *(args or (self.state,))], capture_output=True,
                              text=True, timeout=TIMEOUT)

    def migrate(self):
        done = self.run_migration()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_inserts_at_each_anchor(self):
        no_upgrade = without_block(BEFORE, "upgrade")
        neither = [line for line in no_upgrade if not line.startswith("worktreeRoot:")]
        close = next(i for i, line in enumerate(neither) if i > 0 and line == "---\n")
        upgrade = BEFORE[next(i for i, line in enumerate(BEFORE) if line.startswith("upgrade:")):
                         block_end(BEFORE, "upgrade")]
        self.assertTrue(re.match(r"\s+#", upgrade[-1]), upgrade)
        # name, REPO.md lines, index the field goes at, anchor named on stdout
        for name, lines, at, where in [
            ("after the upgrade block", BEFORE, block_end(BEFORE, "upgrade"), "after the upgrade block"),
            ("after worktreeRoot", no_upgrade, block_end(no_upgrade, "worktreeRoot"), "after worktreeRoot"),
            ("before the closing ---", neither, close, "at the end of the front matter"),
        ]:
            with self.subTest(name):
                self.write(lines)
                out = self.migrate()
                self.assertEqual(self.read(), lines[:at] + FIELD + lines[at:])
                self.assertIn(where, out)

    def test_second_run_and_existing_field_leave_the_file_unchanged(self):
        self.write(BEFORE)
        self.migrate()
        first = self.read()
        self.assertEqual(first.count(FIELD[0]), 1)
        self.migrate()
        self.assertEqual(self.read(), first)
        kept = list(BEFORE)
        kept.insert(BEFORE.index("---\n", 1), "passDriver: script   # trying the driver\n")
        self.write(kept)
        self.migrate()
        self.assertEqual(self.read(), kept)

    def test_missing_file_or_front_matter_is_left_alone(self):
        self.migrate()
        self.assertFalse(os.path.exists(self.path))
        plain = ["# Repo notes\n", "passDriverless: x\n"]
        self.write(plain)
        self.migrate()
        self.assertEqual(self.read(), plain)

    def test_wrong_argument_count_exits_2(self):
        for args in ([], [self.state, "x"]):
            with self.subTest(args=args):
                done = subprocess.run(["bash", MIGRATION, *args], capture_output=True, text=True,
                                      timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertIn("usage: 012-pass-driver.sh <state-dir>", done.stderr)

    def test_listing_headers_and_template(self):
        self.write([re.sub(r"^stateVersion:\s*\d+", "stateVersion: 11", line) for line in BEFORE])
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "state-version.py"), self.state],
                              capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines()[1:2], ["%s optional" % os.path.realpath(MIGRATION)])
        with open(MIGRATION) as f:
            head = [line.strip("# \n") for line in f.readlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)
        with open(TEMPLATE) as f:
            template = f.read()
        numbers = [int(os.path.basename(f)[:3]) for f in glob.glob(os.path.join(PLUGIN_ROOT, "migrations", "[0-9][0-9][0-9]-*"))]
        self.assertEqual(int(re.search(r"(?m)^stateVersion:\s*(\d+)", template).group(1)), max(numbers))
        self.assertRegex(template, r"(?m)^passDriver: session\b")


if __name__ == "__main__":
    unittest.main()

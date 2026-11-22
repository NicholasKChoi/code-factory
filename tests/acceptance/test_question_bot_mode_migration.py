"""migrations/010-question-bot-mode.sh adds `questionBot: auto` to each project that lacks it."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "010-question-bot-mode.sh")


def template_lines():
    with open(os.path.join(PLUGIN_ROOT, "templates", "PROJECT.md")) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("questionBot:"))
    return lines[:at] + lines[at + 2:], lines[at:at + 2]


BEFORE, FIELD = template_lines()


def without(lines, key):
    return [line for line in lines if not line.startswith(key + ":")]


class QuestionBotModeMigration(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-010-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)

    def write(self, name, lines):
        path = os.path.join(self.state, "projects", name, "PROJECT.md")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.writelines(lines)
        return path

    def run_migration(self):
        done = subprocess.run(["bash", MIGRATION, self.state], capture_output=True, text=True,
                              timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def read(self, path):
        with open(path) as f:
            return f.readlines()

    def test_inserts_after_each_anchor(self):
        no_cap = without(BEFORE, "maxOpenQuestions")
        no_cap = [line for line in no_cap if "always post" not in line and "none or 0" not in line]
        bare = ["---\n", "slug: bare\n", "---\n", "\n", "# Bare\n"]
        cases = {
            "cap": (BEFORE, BEFORE.index(next(l for l in BEFORE if "none or 0: no cap" in l)) + 1),
            "drive": (no_cap, no_cap.index(next(l for l in no_cap if l.startswith("driveOnAnswer:"))) + 1),
            "board": (without(no_cap, "driveOnAnswer"),
                      without(no_cap, "driveOnAnswer").index(
                          next(l for l in no_cap if l.startswith("questionBoard:"))) + 1),
            "bare": (bare, 2),
        }
        paths = {name: self.write(name, lines) for name, (lines, _) in cases.items()}
        self.run_migration()
        for name, (lines, at) in cases.items():
            with self.subTest(name):
                self.assertEqual(self.read(paths[name]), lines[:at] + FIELD + lines[at:])

    def test_existing_field_and_second_run_leave_files_unchanged(self):
        manual = list(BEFORE)
        manual.insert(BEFORE.index("---\n", 1), "questionBot: manual   # I run it\n")
        kept = self.write("kept", manual)
        added = self.write("added", BEFORE)
        self.run_migration()
        self.assertEqual(self.read(kept), manual)
        first = {p: self.read(p) for p in (kept, added)}
        self.assertNotEqual(first[added], BEFORE)
        self.run_migration()
        self.assertEqual({p: self.read(p) for p in (kept, added)}, first)

    def test_no_projects_exits_zero(self):
        self.run_migration()
        os.makedirs(os.path.join(self.state, "projects"))
        self.run_migration()

    def test_headers_in_first_five_lines(self):
        with open(MIGRATION) as f:
            head = [line.strip("# \n") for line in f.readlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)


if __name__ == "__main__":
    unittest.main()

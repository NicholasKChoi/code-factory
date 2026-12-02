"""migrations/017-state-scratch-ignore.sh ignores agent scratch directories in a state dir."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "017-state-scratch-ignore.sh")
RULES = ["scratch/", "scratch-*/"]
SCRATCH_FILES = ["projects/p/scratch/a.txt", "scratch-implementer-5/b.txt"]
TICKET = "projects/p/tickets/X-1-checkout-sh-scratch-and-clean.md"


class ScratchIgnoreMigration(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-017-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        self.ignore = os.path.join(self.state, ".gitignore")

    def write(self, path, text):
        full = os.path.join(self.state, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def read_ignore(self):
        with open(self.ignore, "rb") as f:
            return f.read()

    def migrate(self):
        done = subprocess.run(["bash", MIGRATION, self.state], capture_output=True, text=True,
                              timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def git(self, *args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-C", self.state, *args], capture_output=True, text=True,
                              timeout=TIMEOUT, check=True, env=env).stdout

    def tracked_repo(self):
        self.write(".gitignore", "worktrees/\n")
        for path in SCRATCH_FILES + [TICKET]:
            self.write(path, "x\n")
        self.git("init", "-q")
        self.git("add", "-f", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "s")

    def test_rules_are_added_after_owner_lines_and_a_second_run_changes_nothing(self):
        self.write(".gitignore", "worktrees/\nmine.log\n")
        self.assertIn("added 2 rule(s)", self.migrate())
        self.assertEqual(self.read_ignore().decode().splitlines(), ["worktrees/", "mine.log"] + RULES)
        first = self.read_ignore()
        self.assertIn("nothing to change", self.migrate())
        self.assertEqual(self.read_ignore(), first)

    def test_gitignore_rewrite(self):
        rows = [
            ("only absent rules are added", "scratch/\n", b"scratch/\nscratch-*/\n"),
            ("an owner rule that only contains a scratch rule is not present",
             "my-scratch/\nscratch-*/x\n", b"my-scratch/\nscratch-*/x\nscratch/\nscratch-*/\n"),
            ("no trailing newline does not glue a rule to the last line",
             "worktrees/\nmine.log", b"worktrees/\nmine.log\nscratch/\nscratch-*/\n"),
            ("missing gitignore is created outside a git repo", None, b"scratch/\nscratch-*/\n"),
        ]
        for name, before, expected in rows:
            with self.subTest(name):
                self.state = tempfile.mkdtemp(prefix="cf-migration-017-")
                self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
                self.ignore = os.path.join(self.state, ".gitignore")
                if before is not None:
                    self.write(".gitignore", before)
                self.migrate()
                self.assertEqual(self.read_ignore(), expected)

    def test_tracked_scratch_is_untracked_but_kept_on_disk_and_the_ticket_stays(self):
        self.tracked_repo()
        self.assertIn("untracked 2 path(s)", self.migrate())
        self.assertEqual(sorted(self.git("ls-files").split()), sorted([TICKET, ".gitignore"]))
        for path in SCRATCH_FILES + [TICKET]:
            self.assertTrue(os.path.isfile(os.path.join(self.state, path)), path)
        self.assertIn("nothing to change", self.migrate())

    def test_state_dir_inside_another_repo_untracks_nothing_there(self):
        parent = self.state
        self.write("sub/scratch/a.txt", "x\n")
        self.git("init", "-q")
        self.git("add", "-f", ".")
        self.state = os.path.join(parent, "sub")
        self.migrate()
        self.state = parent
        self.assertEqual(self.git("ls-files").split(), ["sub/scratch/a.txt"])

    def test_wrong_argument_count_exits_2(self):
        done = subprocess.run(["bash", MIGRATION], capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage: 017-state-scratch-ignore.sh <state-dir>", done.stderr)

    def test_headers_mark_it_optional_and_unattended(self):
        with open(MIGRATION) as f:
            head = [line.strip("# \n") for line in f.readlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)


if __name__ == "__main__":
    unittest.main()

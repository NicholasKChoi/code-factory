"""migrations/018-board-links.sh documents `links` in each board's item-shape block."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from board_migration import BoardLockCases
from fixture import PLUGIN_ROOT, TIMEOUT

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "018-board-links.sh")


def template_lines():
    with open(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md")) as f:
        lines = f.readlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("    links:"))
    return lines[:at] + lines[at + 1:], lines[at:at + 1]


BEFORE, FIELD = template_lines()
ITEM = ["## Q4: Pick one\n", "kind: decision\n", "blocks: M2\n", "links: https://x.example/1\n", "\n", "### Answer\n"]


class BoardLinksMigration(BoardLockCases, unittest.TestCase):
    MIGRATION = MIGRATION

    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="cf-migration-018-")
        self.addCleanup(shutil.rmtree, self.state, ignore_errors=True)
        xdg = tempfile.mkdtemp(prefix="cf-migration-018-xdg-")
        self.addCleanup(shutil.rmtree, xdg, ignore_errors=True)
        self.env = dict(os.environ, XDG_STATE_HOME=xdg)

    def changed_board(self):
        board = BEFORE[:-1] + ["next: Q5\n", "\n"] + ITEM
        at = board.index("    research: <report path relative to PROJECT_DIR>\n") + 1
        return board, board[:at] + FIELD + board[at:]

    def write(self, name, lines):
        path = os.path.join(self.state, "projects", name, "QUESTIONS.md")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.writelines(lines)
        return path

    def read(self, path):
        with open(path) as f:
            return f.readlines()

    def migrate(self):
        done = self.run_migration(self.state, self.env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def test_adds_the_field_after_research_once(self):
        board, changed = self.changed_board()
        path = self.write("p", board)
        out = self.migrate()
        self.assertEqual(self.read(path), changed)
        self.assertIn("p: added links to the item shape after research", out)
        self.assertIn("p: links already documented", self.migrate())
        self.assertEqual(self.read(path), changed)

    def test_shape_without_research_gets_the_field_before_thread(self):
        board = [line for line in BEFORE if not line.startswith("    research:")]
        path = self.write("p", board)
        self.assertIn("before thread", self.migrate())
        at = board.index("    thread: <Discord thread id; bot only>\n")
        self.assertEqual(self.read(path), board[:at] + FIELD + board[at:])

    def test_shape_without_research_or_thread_gets_the_field_at_its_end(self):
        board = [line for line in BEFORE if not line.startswith(("    research:", "    thread:"))]
        path = self.write("p", board)
        self.assertIn("at the end of the item shape", self.migrate())
        end = board.index("    answered: <UTC time> <source>\n") + 1
        self.assertEqual(self.read(path), board[:end] + FIELD + board[end:])

    def test_boards_with_the_field_or_without_the_shape_are_byte_identical(self):
        with open(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md")) as f:
            current = f.readlines()
        shapeless = ["# P: Questions\n", "\n", "next: Q3\n", "\n"] + ITEM
        in_an_item = shapeless + ["    ## Q<n>: <the question, one line>\n", "    kind: x\n"]
        paths = {name: self.write(name, lines) for name, lines in
                 [("current", current), ("shapeless", shapeless), ("in-an-item", in_an_item)]}
        before = {name: self.read(p) for name, p in paths.items()}
        out = self.migrate()
        self.assertEqual({name: self.read(p) for name, p in paths.items()}, before)
        self.assertIn("current: links already documented", out)
        self.assertIn("shapeless: QUESTIONS.md has no item-shape block", out)

    def test_no_projects_exits_zero(self):
        self.assertIn("no project boards", self.migrate())

    def test_template_is_at_least_this_migration_and_it_is_listed_pending_one_below(self):
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            template = f.read()
        number = int(os.path.basename(MIGRATION)[:3])
        self.assertGreaterEqual(int(re.search(r"(?m)^stateVersion:\s*(\d+)", template).group(1)), number)
        with open(os.path.join(self.state, "REPO.md"), "w") as f:
            f.write(re.sub(r"(?m)^stateVersion:.*$", "stateVersion: %d" % (number - 1), template))
        done = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "state-version.py"),
                               self.state], capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("%s optional" % os.path.realpath(MIGRATION), done.stdout.splitlines()[1:])


if __name__ == "__main__":
    unittest.main()

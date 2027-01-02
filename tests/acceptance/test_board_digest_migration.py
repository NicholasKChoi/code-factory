"""migrations/025-board-digest-fields.py documents the board's `digest` and `auto` fields in each
projects/*/QUESTIONS.md item-shape block."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch

NAME = "025-board-digest-fields.py"
MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", NAME)
TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md")
ITEMS = ("\n## Q2: q one\nkind: decision\ncriterion: M1.2\nthread: 9\n\nwhy\n\n### Answer\nyes\n"
         "\n## Q3: q two\nkind: repro\n\nbody\n\n### Answer\n")


def read(path):
    with open(path, newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", newline="") as f:
        f.write(text)


def field_lines():
    """The two lines the migration inserts, read from its FIELDS."""
    source = read(MIGRATION)
    lines = re.findall(r'^    "(    (?:digest|auto): .*)\\n",$', source, re.M)
    return [line + "\n" for line in lines]


class DigestMigrationCase(unittest.TestCase):
    def setUp(self):
        self.s = Scratch()
        self.addCleanup(self.s.cleanup)
        self.template = read(TEMPLATE)
        self.board = os.path.join(self.s.project, "QUESTIONS.md")

    def strip(self, *names):
        return "".join(line for line in self.template.splitlines(True)
                       if not line.startswith(tuple(f"    {n}:" for n in names)))

    def migrate(self, code=0, *args):
        args = args if code == 2 else (self.s.factory,)
        done = subprocess.run([sys.executable, MIGRATION, *args], capture_output=True,
                              text=True, timeout=TIMEOUT, env=self.s.env)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done

    def other_board(self, name, text):
        directory = os.path.join(self.s.factory, "projects", name)
        os.makedirs(directory)
        write(os.path.join(directory, "QUESTIONS.md"), text)
        return os.path.join(directory, "QUESTIONS.md")

    def test_the_inserted_lines_equal_the_templates_and_sit_between_criterion_and_thread(self):
        lines = field_lines()
        self.assertEqual(len(lines), 2)
        text = self.template.splitlines(True)
        at = text.index(next(line for line in text if line.startswith("    criterion:")))
        self.assertEqual(text[at + 1:at + 3], lines)
        self.assertTrue(text[at + 3].startswith("    thread:"))

    def test_a_board_lacking_both_fields_gets_them_before_thread_and_a_second_run_changes_nothing(self):
        write(self.board, self.strip("digest", "auto") + ITEMS)
        self.assertNotEqual(read(self.board), self.template + ITEMS)
        self.assertIn("test: documented digest and auto", self.migrate().stdout)
        self.assertEqual(read(self.board), self.template + ITEMS)
        self.assertIn("already documented", self.migrate().stdout)
        self.assertEqual(read(self.board), self.template + ITEMS)

    def test_a_board_with_one_field_gets_only_the_other(self):
        for have, missing in (("digest", "auto"), ("auto", "digest")):
            with self.subTest(have=have):
                write(self.board, self.strip(missing) + ITEMS)
                self.assertIn(f"documented {missing}\n", self.migrate().stdout)
                want = self.template.splitlines(True)
                if have == "auto":
                    at = next(i for i, line in enumerate(want) if line.startswith("    digest:"))
                    want[at], want[at + 1] = want[at + 1], want[at]
                self.assertEqual(read(self.board), "".join(want) + ITEMS)

    def test_a_block_without_thread_gets_the_lines_at_its_end(self):
        old = self.strip("digest", "auto", "thread")
        write(self.board, old)
        self.migrate()
        lines = read(self.board).splitlines(True)
        at = lines.index("    answered: <UTC time> <source>\n")
        self.assertEqual(lines[at + 1:at + 3], field_lines())
        self.assertEqual(lines[at + 3], "\n")
        self.assertEqual("".join(lines[:at + 1] + lines[at + 3:]), old)

    def test_a_board_without_a_block_is_byte_identical(self):
        text = "# P\r\n\r\nnext: Q3\r\n" + ITEMS.replace("\n", "\r\n")
        write(self.board, text)
        self.assertIn("no item-shape block", self.migrate().stdout)
        self.assertEqual(read(self.board), text)

    def test_items_and_next_are_unchanged_and_an_older_template_board_parses_with_the_same_render(self):
        sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
        import board
        self.addCleanup(sys.path.remove, os.path.join(PLUGIN_ROOT, "bot"))
        old = self.strip("digest", "auto") + ITEMS
        write(self.board, old)
        before = board.parse(old)
        self.migrate()
        after = board.parse(read(self.board))
        self.assertEqual([i.id for i in after.items], ["Q2", "Q3"])
        self.assertEqual([i.render() for i in after.items], [i.render() for i in before.items])
        self.assertEqual(re.findall(r"^next: .*$", after.preamble, re.M), re.findall(r"^next: .*$", before.preamble, re.M))
        self.assertEqual(read(self.board)[read(self.board).index("\n## Q2"):], ITEMS)

    def test_a_board_whose_lock_cannot_be_taken_is_left_and_the_others_are_migrated(self):
        old = self.strip("digest", "auto") + ITEMS
        first = self.other_board("a", old)
        blocked = self.other_board("b", old)
        last = self.other_board("c", old)
        key = hashlib.sha1(os.path.realpath(blocked).encode()).hexdigest()[:16]
        os.makedirs(os.path.join(self.s.env["XDG_STATE_HOME"], "code-factory", f"board-{key}.lock"))
        done = self.migrate(1)
        self.assertEqual(read(blocked), old)
        self.assertEqual(read(first), self.template + ITEMS)
        self.assertEqual(read(last), self.template + ITEMS)
        self.assertIn("b: cannot lock", done.stderr)
        self.assertEqual(done.stdout.count("documented digest and auto"), 2)

    def test_wrong_arguments_exit_2(self):
        self.migrate(2, self.s.factory, "extra")
        self.migrate(2)

    def test_the_templates_state_version_is_at_least_the_migrations_number(self):
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            version = int(re.search(r"^stateVersion: (\d+)", f.read(), re.M).group(1))
        self.assertGreaterEqual(version, int(NAME[:3]))


if __name__ == "__main__":
    unittest.main()

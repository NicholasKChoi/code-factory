import os
import unittest

from fixture import ScratchCase

PROJECT = """---
title: Test
---

## Purpose

Something.

## Decisions

<!-- guidance
     over two lines -->

- Never ship on Fridays (2026-01-02)
- Keep the bot on one server

## Open questions

- Not a decision
"""

DESIGN = """# Design

## Defaults

<!-- Choices the doc settled: one line each.
     Second comment line. -->

- Picked polling: gave up webhooks
- Wrapped entry picked A
  and gave up B
    and C

- After a blank line: gave up D

## Owner decisions

- Still open: pick E or F
"""

GRAPH_HEAD = ("| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch |"
              " branchTip | status | reworkCount | pr | ticket |\n"
              "|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|"
              "-----------|--------|-------------|----|--------|\n")


def row(task, milestone):
    return f"| {task} | t | {milestone} | | c | standard | | | b | | ready | 0 | | |\n"


def item(qid, question, blocks, answer=""):
    return (f"## {qid}: {question}\nkind: decision\nblocks: {blocks}\noptions: A) x | B) y\n"
            f"recommendation: A: z\n\nBody.\n\n### Answer\n{answer}\n\n")


class DecidedCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.p = self.s.project
        self.write("PROJECT.md", PROJECT)
        self.write("design/M1.md", DESIGN)
        self.write("TASK-GRAPH.md", GRAPH_HEAD + row("ENG-1", "M1") + row("ENG-2", "none")
                   + row("ENG-3", "M9"))
        self.write("ARCHIVE.md", GRAPH_HEAD + row("ENG-4", "M1"))
        self.write("design/none.md", DESIGN)

    def write(self, name, text):
        path = os.path.join(self.p, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def decided(self, *ids, project=None):
        return self.s.run("scripts/decided.py", project or self.p, *ids)

    def lines(self, *ids):
        done = self.decided(*ids)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def design(self, *ids):
        return [x for x in self.lines(*ids) if x.startswith("design\t")]


class Sources(DecidedCase):
    def test_all_three_sources_for_a_task(self):
        self.write("QUESTIONS.md", "# Q\n\n" + item("Q1", "Which db?", "ENG-1", "Postgres please\nmore")
                   + item("Q2", "Open one?", "ENG-1"))
        self.assertEqual(self.lines("ENG-1"), [
            "project\t-\tNever ship on Fridays (2026-01-02)",
            "project\t-\tKeep the bot on one server",
            "design\tM1\tPicked polling: gave up webhooks",
            "design\tM1\tWrapped entry picked A and gave up B and C",
            "design\tM1\tAfter a blank line: gave up D",
            "answered\tQ1\tWhich db? -> Postgres please",
        ])

    def test_archive_row_resolves_milestone(self):
        self.assertEqual(self.design("ENG-4"), self.design("ENG-1"))
        self.assertEqual(len(self.design("ENG-4")), 3)

    def test_milestone_id_directly(self):
        self.assertEqual(len(self.design("M1")), 3)

    def test_no_design_for_none_unknown_or_missing_file(self):
        for task in ("ENG-2", "ENG-3", "ENG-99", "backlog"):
            with self.subTest(task=task):
                self.assertEqual(self.design(task), [])

    def test_ids_reaching_same_entries_print_once(self):
        both = self.lines("ENG-1", "ENG-4", "M1")
        self.assertEqual(both, self.lines("ENG-1"))


class Blocks(DecidedCase):
    def test_blocks_matches_whole_first_token(self):
        self.write("QUESTIONS.md", "# Q\n\n"
                   + item("Q1", "near", "ENG-17", "no")
                   + item("Q2", "glossed", "ENG-175 (the title)", "yes")
                   + item("Q3", "listed", "ENG-9, ENG-175 (other title)", "yes too"))
        answered = [x for x in self.lines("ENG-175") if x.startswith("answered\t")]
        self.assertEqual(answered, ["answered\tQ2\tglossed -> yes", "answered\tQ3\tlisted -> yes too"])
        shorter = [x for x in self.lines("ENG-17") if x.startswith("answered\t")]
        self.assertEqual(shorter, ["answered\tQ1\tnear -> no"])


class Exits(DecidedCase):
    def test_usage_errors_exit_2(self):
        for args in ((), (self.p,), (self.p, ""), ("", "ENG-1")):
            with self.subTest(args=args):
                self.assertEqual(self.s.run("scripts/decided.py", *args).returncode, 2)

    def test_missing_project_md_exits_1_naming_it(self):
        empty = os.path.join(self.s.root, "empty")
        os.mkdir(empty)
        done = self.decided("ENG-1", project=empty)
        self.assertEqual(done.returncode, 1)
        self.assertIn(os.path.join(empty, "PROJECT.md"), done.stderr)

    def test_finds_board_and_mdtable_from_another_working_directory(self):
        elsewhere = os.path.join(self.s.root, "elsewhere")
        os.mkdir(elsewhere)
        done = self.s.run("scripts/decided.py", self.p, "ENG-1", cwd=elsewhere)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), self.lines("ENG-1"))
        self.assertEqual(len(done.stdout.splitlines()), 5)

    def test_no_entries_exits_0_with_empty_stdout(self):
        self.write("PROJECT.md", "## Decisions\n\n<!-- nothing -->\n\n## Open questions\n")
        done = self.decided("ENG-2")
        self.assertEqual((done.returncode, done.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()

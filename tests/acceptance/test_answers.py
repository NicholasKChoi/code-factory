"""scripts/answers.py applies the board answers whose effect is fixed and leaves the rest as they were;
migration 024 documents the two board fields it reads."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, Scratch

MIGRATION = os.path.join(PLUGIN_ROOT, "migrations", "024-board-answer-fields.py")
TRIAGE = ("A) standalone bug: one small PR | B) standalone chore | C) debug: cause unknown | D) milestone | "
          "E) docs | F) drop: remove it")
CHECK = "A) Done: checked on production | B) Not now"
BACKLOG = ("# Backlog\n\n- (milestone) big idea\n- [follow-up ENG-1] `a.py:3` breaks\n  evidence, line two\n"
           "- another `b.py` item\n")
MILESTONES = ("# M\n\n## M1: first\n\n| id | criterion | kind | covered by | status |\n|----|---|---|---|---|\n"
              "| M1.1 | works | code | ENG-1 | open |\n| M1.2 | owner \\| checks it | evidence | owner | open |\n")


class AnswersCase(unittest.TestCase):
    def setUp(self):
        self.s = Scratch()
        self.addCleanup(self.s.cleanup)
        self.board_path = os.path.join(self.s.project, "QUESTIONS.md")
        self.backlog = os.path.join(self.s.factory, "BACKLOG.md")
        self.milestones = os.path.join(self.s.project, "MILESTONES.md")
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"), self.board_path)
        self.write(self.backlog, BACKLOG)
        self.write(self.milestones, MILESTONES)
        self.s.git("add", "-A", cwd=self.s.factory)
        self.s.git("commit", "-qm", "state", cwd=self.s.factory)

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def board(self, *args, text=""):
        return subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "bot", "board.py"), self.board_path, *args],
                              input=text, capture_output=True, text=True, timeout=TIMEOUT, env=self.s.env)

    def ask(self, answer, question="q", **fields):
        done = self.board("add", f"question={question}", *(f"{k}={v}" for k, v in fields.items()))
        self.assertEqual(done.returncode, 0, done.stderr)
        qid = done.stdout.strip()
        self.assertEqual(self.board("answer", qid, "discord", text=answer).stdout, "set\n")
        return qid

    def apply(self, code=0):
        done = self.s.run("scripts/answers.py", self.s.project)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout.splitlines()

    def ids(self):
        return [line.split("\t")[0] for line in self.board("list").stdout.splitlines()]

    def assert_left(self, qid):
        before = [self.read(p) for p in (self.board_path, self.backlog, self.milestones)]
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        self.assertEqual(self.apply(), [])
        self.assertIn(qid, self.ids())
        self.assertEqual([self.read(p) for p in (self.board_path, self.backlog, self.milestones)], before)
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)


class AnswersTest(AnswersCase):
    def test_a_triage_tap_tags_its_item_and_commits(self):
        q = self.ask("A) standalone bug: one small PR", kind="decision", blocks="backlog", options=TRIAGE,
                     backlog="4", recommendation="A: Priority medium, it breaks saving")
        self.assertEqual(self.apply(), [f"answer: {q} -> BACKLOG.md item tagged (standalone bug) Priority: medium"])
        self.assertEqual(self.read(self.backlog), BACKLOG.replace(
            "- [follow-up ENG-1]", "- (standalone bug) Priority: medium. [follow-up ENG-1]"))
        self.assertEqual(self.ids(), [])
        self.assertEqual(self.s.git("status", "--porcelain", cwd=self.s.factory), "")
        self.assertEqual(self.apply(), [])

    def test_the_item_is_found_after_its_line_moved(self):
        self.ask("C", kind="decision", options=TRIAGE, backlog="4", recommendation="A: low priority")
        self.write(self.backlog, BACKLOG.replace("# Backlog\n\n", "# Backlog\n\n- newer item\n"))
        self.assertEqual(len(self.apply()), 1)
        self.assertIn("- (debug) [follow-up ENG-1] `a.py:3` breaks\n  evidence, line two\n", self.read(self.backlog))
        self.assertIn("- newer item\n", self.read(self.backlog))

    def test_drop_removes_the_whole_item(self):
        self.ask("F) drop: remove it", kind="decision", options=TRIAGE, backlog="4")
        self.assertEqual(len(self.apply()), 1)
        self.assertEqual(self.read(self.backlog), "# Backlog\n\n- (milestone) big idea\n- another `b.py` item\n")

    def test_triage_answers_left_for_a_manager(self):
        for name, answer, options, text in [
            ("prose", "fix it, but only on mobile", TRIAGE, None),
            ("a tap with words after it", "A) standalone bug: one small PR\nand check c.py", TRIAGE, None),
            ("an option with no fixed effect", "A) Pin the snapshot", "A) Pin the snapshot | B) Drop", None),
            ("the item was edited since", "A", TRIAGE, BACKLOG.replace("breaks", "breaks twice")),
            ("the item has a tag by now", "A", TRIAGE, BACKLOG.replace("- [follow-up", "- (docs) [follow-up")),
        ]:
            with self.subTest(name):
                self.write(self.backlog, BACKLOG)
                q = self.ask(answer, kind="decision", options=options, backlog="4")
                self.write(self.backlog, text or BACKLOG)
                self.assert_left(q)
                self.board("delete", q)

    def test_done_closes_an_owner_checked_criterion(self):
        q = self.ask("A) Done: checked on production", kind="handoff", blocks="M1.2", options=CHECK, criterion="M1.2")
        self.assertEqual(self.apply(), [f"answer: {q} -> MILESTONES.md M1.2 done"])
        self.assertEqual(self.read(self.milestones), MILESTONES.replace("| owner | open |", "| owner | done |"))
        self.assertEqual(self.ids(), [])

    def test_criterion_answers_left_for_a_manager(self):
        for name, answer, criterion in [("not now", "B) Not now", "M1.2"), ("a code criterion", "A", "M1.1"),
                                        ("no such criterion", "A", "M1.9")]:
            with self.subTest(name):
                q = self.ask(answer, kind="handoff", options=CHECK, criterion=criterion)
                self.assert_left(q)
                self.board("delete", q)

    def test_a_finished_handoff_is_deleted(self):
        for blocks in ({}, {"blocks": "none"}):
            with self.subTest(blocks):
                q = self.ask("A) Done", kind="handoff", options="A) Done | B) Not now", **blocks)
                self.assertEqual(self.apply(), [f"answer: {q} -> done, deleted"])

    def test_handoffs_left_for_a_manager(self):
        done = {"kind": "handoff", "options": "A) Done | B) Not now"}
        for name, question, fields in [
            ("it blocks a task", "q", {**done, "blocks": "ENG-7"}), ("the retro", "q", {**done, "retro": "M1"}),
            ("its question names a criterion", "M1.2: check it", done), ("a decision", "q", {**done, "kind": "decision"}),
        ]:
            with self.subTest(name):
                q = self.ask("A) Done", question, **fields)
                self.assert_left(q)
                self.board("delete", q)

    def test_an_answer_that_recorded_work_resumes_on_is_left(self):
        q = self.ask("A) Done", kind="handoff", options="A) Done | B) Not now")
        for path, text in [("checkpoint.json", json.dumps({"milestone": {"id": "M1", "waiting": [q]}})),
                           (os.path.join("reports", "B1-rca.md"), f"Status: waiting {q}\n")]:
            with self.subTest(path):
                full = os.path.join(self.s.project, path)
                old = self.read(full) if os.path.exists(full) else None
                os.makedirs(os.path.dirname(full), exist_ok=True)
                self.write(full, text)
                self.assert_left(q)
                os.remove(full) if old is None else self.write(full, old)
        self.assertEqual(len(self.apply()), 1)

    def test_open_items_and_a_missing_board_do_nothing(self):
        self.board("add", "question=q", "kind=handoff", "options=A) Done | B) Not now")
        self.assertEqual(self.apply(), [])
        os.remove(self.board_path)
        self.assertEqual(self.apply(), [])

    def test_a_commit_that_fails_is_an_issue(self):
        q = self.ask("A) Done", kind="handoff", options="A) Done | B) Not now")
        self.write(os.path.join(self.s.factory, ".git", "index.lock"), "")
        lines = self.apply(code=1)
        self.assertEqual(lines[0], f"answer: {q} -> done, deleted")
        self.assertTrue(lines[1].startswith("issue: answers.py: git add"), lines)

    def test_add_refuses_a_bad_backlog_line_or_criterion(self):
        for field in ("backlog=3", "backlog=5", "backlog=99", "backlog=x", "criterion=M1"):
            with self.subTest(field):
                done = self.board("add", "question=q", "kind=decision", field)
                self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertEqual(self.ids(), [])


class MigrationTest(AnswersCase):
    def migrate(self):
        done = subprocess.run([sys.executable, MIGRATION, self.s.factory], capture_output=True, text=True,
                              timeout=TIMEOUT, env=self.s.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_it_gives_an_older_board_the_templates_lines_once(self):
        current = "".join(line for line in self.read(self.board_path).splitlines(True)
                          if not line.startswith(("    digest:", "    auto:")))
        old = "".join(line for line in current.splitlines(True) if not line.startswith(("    backlog:", "    criterion:")))
        self.assertNotEqual(old, current)
        self.write(self.board_path, old)
        self.assertIn("test: documented backlog and criterion", self.migrate())
        self.assertEqual(self.read(self.board_path), current)
        self.assertIn("already documented", self.migrate())
        self.assertEqual(self.read(self.board_path), current)

    def test_a_board_without_the_shape_is_left(self):
        text = "# P\n\nnext: Q3\n\n## Q2: q\nkind: decision\n\n### Answer\n"
        self.write(self.board_path, text)
        self.assertIn("no item-shape block", self.migrate())
        self.assertEqual(self.read(self.board_path), text)


if __name__ == "__main__":
    unittest.main()

"""The manager's board.py calls for a follow-up question, and the bot's reaction to them."""
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

BOT = os.path.join(PLUGIN_ROOT, "bot")
sys.path.insert(0, BOT)
from fake import FakeTransport  # noqa: E402
from sync import Answer, Sync  # noqa: E402


class FollowupBoard(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="cf-followup-")
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "QUESTIONS.md"), self.path)
        self.state = os.path.join(self.dir, "threads.json")
        self.transport = FakeTransport()
        self.sync = Sync(self.path, self.transport, "owner", self.state, self.noted)

    async def noted(self, qid):
        pass

    def board(self, *args, stdin=""):
        return subprocess.run([sys.executable, os.path.join(BOT, "board.py"), self.path, *args],
                              input=stdin, capture_output=True, text=True, timeout=TIMEOUT)

    def add(self, question, *fields):
        done = self.board("add", f"question={question}", *fields)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def read(self):
        with open(self.path) as f:
            return f.read()

    def fields(self, qid):
        done = self.board("get", qid)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [line.split("=", 1)[0] for line in done.stdout.split("--- body")[0].splitlines()[1:]]

    def reconcile(self):
        asyncio.run(self.sync.reconcile())

    def answered_item(self):
        qa = self.add("Net or gross?")
        self.reconcile()
        self.assertEqual(self.board("answer", qa, "terminal", stdin="net").returncode, 0)
        return qa

    def test_add_and_set_place_followup_before_thread(self):
        qa = self.add("Net or gross?", "thread=555")
        qb = self.add("Net of what?", f"followup={qa}", "thread=777")
        self.assertEqual(self.fields(qb), ["followup", "thread"])
        self.assertEqual(self.board("set", qa, f"followup={qb}").returncode, 0)
        self.assertEqual(self.fields(qa), ["followup", "thread"])
        self.assertEqual(self.board("set", qa, "followup=").returncode, 0)
        self.assertEqual(self.fields(qa), ["thread"])

    def test_malformed_followup_is_rejected_and_leaves_the_board_alone(self):
        qa = self.add("Net or gross?")
        before = self.read()
        for bad in ("118", "q118", "Q1,Q2", "Q"):
            with self.subTest(bad=bad):
                for args in (["add", "question=Again?", f"followup={bad}"],
                             ["set", qa, f"followup={bad}"]):
                    done = self.board(*args)
                    self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
                    self.assertIn("followup", done.stderr)
                    self.assertEqual(self.read(), before)

    def test_manager_order_add_then_delete_keeps_the_conversation_in_one_thread(self):
        qa = self.answered_item()
        qb = self.add("Net of what?", f"followup={qa}")
        self.assertEqual(self.board("delete", qa).returncode, 0)
        self.reconcile()
        self.reconcile()
        self.assertIn("thread=1001", self.board("get", qb).stdout.splitlines())
        self.assertEqual(list(self.transport.posts), ["1001"])
        self.assertEqual(self.transport.into, [("1001", qb)])
        self.assertEqual(self.transport.closed, [])
        self.assertEqual(self.board("delete", qb).returncode, 0)
        self.reconcile()
        self.assertEqual(self.transport.closed, [("1001", f"{qb} is closed.")])

    def test_reply_and_stale_button_in_the_handed_over_thread_reach_only_the_followup(self):
        qa = self.add("Net or gross?", "options=A) net | B) gross")
        self.reconcile()
        qb = self.add("Net of what?", f"followup={qa}", "options=A) tax | B) fees")
        self.assertEqual(self.board("delete", qa).returncode, 0)
        self.reconcile()
        self.assertEqual(self.transport.into, [("1001", qb)])
        asyncio.run(self.sync.handle(Answer("1001", "", "owner", option="B", question=qa)))
        self.assertEqual(self.board("get", qb).stdout.split("--- answer")[1].strip(), "")
        self.assertEqual(self.transport.replies, [("1001", f"{qa} is closed; tap an option on {qb} instead.")])
        asyncio.run(self.sync.handle(Answer("1001", "", "owner", option="B", question=qb)))
        self.assertIn("B) fees", self.board("get", qb).stdout.split("--- answer")[1])
        self.assertEqual(self.transport.replies[-1], ("1001", f"Recorded for {qb}."))

    def test_delete_reconciled_before_add_gives_the_followup_a_new_thread(self):
        qa = self.answered_item()
        self.assertEqual(self.board("delete", qa).returncode, 0)
        self.reconcile()
        qb = self.add("Net of what?", f"followup={qa}")
        self.reconcile()
        self.assertEqual(self.transport.closed, [("1001", f"{qa} is closed.")])
        self.assertEqual(list(self.transport.posts), ["1001", "1002"])
        self.assertEqual(self.transport.into, [])
        self.assertIn("thread=1002", self.board("get", qb).stdout.splitlines())


if __name__ == "__main__":
    unittest.main()

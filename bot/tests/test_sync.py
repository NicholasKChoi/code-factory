import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import board  # noqa: E402
from fake import FakeTransport  # noqa: E402
from sync import Answer, Sync  # noqa: E402
from state_home import isolate  # noqa: E402


setUpModule = isolate

BOT = os.path.join(os.path.dirname(__file__), "..")
TEMPLATE = os.path.join(BOT, "..", "templates", "QUESTIONS.md")


def read(path):
    with open(path) as f:
        return f.read()


class SyncTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        self.state = os.path.join(self.dir, "threads.json")
        shutil.copy(TEMPLATE, self.path)
        self.notified = []
        self.t = FakeTransport()
        self.sync = self.new_sync(self.t)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def new_sync(self, transport):
        async def answered(qid):
            self.notified.append(qid)
        return Sync(self.path, transport, "owner", self.state, answered)

    def add(self, question="Which rates?", **fields):
        return board.update(self.path, lambda b: board.add(b, question, fields))

    def item(self, qid):
        return board.parse(read(self.path)).get(qid)

    async def test_posts_new_items_once(self):
        qid = self.add(options="A) net: simple | B) gross: needs walk time")
        await self.sync.reconcile()
        await self.sync.reconcile()
        self.assertEqual(list(self.t.posts), ["1001"])
        self.assertEqual(self.item(qid).fields["thread"], "1001")
        self.assertEqual(self.sync.threads, {"1001": qid})

    async def test_deleted_item_closes_its_thread(self):
        qid = self.add()
        await self.sync.reconcile()
        board.update(self.path, lambda b: board.delete(b, qid))
        await self.sync.reconcile()
        self.assertEqual(self.t.closed, [("1001", f"{qid} is closed.")])
        self.assertEqual(self.sync.threads, {})

    async def test_answer_outside_discord_archives_the_thread_once(self):
        qid = self.add()
        await self.sync.reconcile()
        board.update(self.path, lambda b: board.set_answer(b, qid, "A) net", "terminal"))
        await self.sync.reconcile()
        await self.sync.reconcile()
        self.assertEqual(self.t.closed, [("1001", f"{qid} was answered outside Discord:\n> A) net")])
        self.assertEqual(self.sync.threads, {"1001": qid})  # still mapped until the item goes
        board.update(self.path, lambda b: board.set_answer(b, qid, "B) gross", "terminal"))
        await self.sync.reconcile()
        self.assertEqual(self.t.closed[-1][1], f"{qid} was answered outside Discord:\n> B) gross")
        board.update(self.path, lambda b: board.delete(b, qid))
        await self.sync.reconcile()
        self.assertEqual(self.t.closed[-1], ("1001", f"{qid} is closed."))
        self.assertEqual(self.sync.settled, {})

    async def test_hand_written_answer_without_a_source_counts_as_outside(self):
        qid = self.add()
        await self.sync.reconcile()
        text = read(self.path).replace("### Answer\n", "### Answer\nnet, decided at the desk\n")
        with open(self.path, "w") as f:
            f.write(text)
        await self.sync.reconcile()
        self.assertEqual(len(self.t.closed), 1)
        self.assertIn("decided at the desk", self.t.closed[0][1])

    async def test_discord_answer_leaves_the_thread_open(self):
        qid = self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "net", "owner"))
        await self.sync.reconcile()
        self.assertEqual(self.t.closed, [])
        self.assertTrue(self.item(qid).answer)

    async def test_item_answered_before_posting_is_never_posted(self):
        qid = self.add()
        board.update(self.path, lambda b: board.set_answer(b, qid, "net", "terminal"))
        await self.sync.reconcile()
        self.assertEqual(list(self.t.posts), [])

    async def test_queued_item_is_posted_only_once_promoted(self):
        with open(os.path.join(self.dir, "PROJECT.md"), "w") as f:
            f.write("maxOpenQuestions: 1\n")
        first = board.update(self.path, lambda b: board.add(b, "one", {"kind": "decision"}, cap=1))
        second = board.update(self.path, lambda b: board.add(b, "two", {"kind": "decision"}, cap=1))
        await self.sync.reconcile()
        self.assertEqual(self.sync.threads, {"1001": first})
        board.update(self.path, lambda b: board.set_answer(b, first, "A", "discord", "1001"))
        await self.sync.reconcile()
        self.assertEqual(self.item(second).fields.get("thread"), "1002")

    async def test_settled_threads_survive_a_restart(self):
        qid = self.add()
        await self.sync.reconcile()
        board.update(self.path, lambda b: board.set_answer(b, qid, "net", "terminal"))
        await self.sync.reconcile()
        later = self.new_sync(self.t)
        await later.reconcile()
        self.assertEqual(len(self.t.closed), 1)

    async def test_closed_thread_is_deleted_after_the_delay(self):
        now = [1000.0]
        sync = Sync(self.path, self.t, "owner", self.state, delete_after=3600, clock=lambda: now[0])
        qid = self.add()
        await sync.reconcile()
        board.update(self.path, lambda b: board.delete(b, qid))
        await sync.reconcile()
        now[0] += 3599
        await sync.purge()
        self.assertEqual(self.t.deleted, [])
        now[0] += 1
        later = Sync(self.path, self.t, "owner", self.state, delete_after=3600, clock=lambda: now[0])
        self.assertEqual(later.closed, {"1001": 1000.0})  # the close time survives a restart
        await later.purge()
        await later.purge()
        self.assertEqual((self.t.deleted, later.closed), (["1001"], {}))

    async def test_zero_delay_deletes_at_close_and_none_keeps(self):
        qid = self.add()
        sync = Sync(self.path, self.t, "owner", self.state, delete_after=0)
        await sync.reconcile()
        board.update(self.path, lambda b: board.delete(b, qid))
        await sync.reconcile()
        self.assertEqual(self.t.deleted, ["1001"])
        qid = self.add("Kept?")
        await self.sync.reconcile()
        board.update(self.path, lambda b: board.delete(b, qid))
        await self.sync.reconcile()
        await self.sync.purge()
        self.assertEqual((self.t.deleted, self.sync.closed), (["1001"], {}))

    def test_older_state_file_loads_as_open_threads(self):
        with open(self.state, "w") as f:
            f.write('{"77": "Q1"}')
        sync = self.new_sync(self.t)
        self.assertEqual((sync.threads, sync.closed), ({"77": "Q1"}, {}))

    async def test_owner_reply_records_answer_and_notifies(self):
        qid = self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "Net rate,\nwith walk time later.", "owner"))
        self.assertEqual(self.item(qid).answer, "Net rate,\nwith walk time later.")
        self.assertTrue(self.item(qid).fields["answered"].endswith(" discord"))
        self.assertEqual(self.t.replies, [("1001", f"Recorded for {qid}.")])
        self.assertEqual(self.notified, [qid])

    async def test_same_answer_again_does_not_notify(self):
        qid = self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "A", "owner"))
        await self.sync.handle(Answer("1001", "A", "owner"))
        self.assertEqual(self.notified, [qid])
        self.assertEqual(self.t.replies[-1], ("1001", f"{qid} already has this answer."))

    async def test_stranger_is_ignored(self):
        qid = self.add()
        await self.sync.reconcile()
        before = read(self.path)
        await self.sync.handle(Answer("1001", "A", "stranger"))
        self.assertEqual(read(self.path), before)
        self.assertEqual((self.t.replies, self.notified), ([], []))

    async def test_attachments_are_saved_and_cited(self):
        qid = self.add(kind="repro")
        await self.sync.reconcile()
        files = [("net tab.png", b"png1"), ("../net tab.png", b"png2")]
        await self.sync.handle(Answer("1001", "Reproduced.", "owner", files=files))
        first, second = (f"reports/attachments/{qid}-net_tab.png",
                         f"reports/attachments/{qid}-net_tab-2.png")
        self.assertEqual(self.item(qid).answer,
                         f"Reproduced.\nAttached: {first}\nAttached: {second}")
        with open(os.path.join(self.dir, second), "rb") as f:
            self.assertEqual(f.read(), b"png2")

    async def test_stranger_files_are_not_saved(self):
        self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "x", "stranger", files=[("a.txt", b"x")]))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "reports")))

    async def test_button_stores_option_text(self):
        qid = self.add(options="A) net: simple | B) gross: needs walk time")
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "B", "owner", option="B"))
        self.assertEqual(self.item(qid).answer, "B) gross: needs walk time")

    async def test_reply_to_unknown_or_raced_thread(self):
        qid = self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("999", "A", "owner"))
        self.assertEqual(self.t.replies[-1], ("999", "This thread has no open question."))
        board.update(self.path, lambda b: board.delete(b, qid))  # deleted, not yet reconciled
        await self.sync.handle(Answer("1001", "A", "owner"))
        self.assertEqual(self.t.replies[-1], ("1001", f"{qid} is closed; this answer was not recorded."))
        self.assertEqual(self.notified, [])

    async def test_restart_catches_up_without_reposting(self):
        qid = self.add()
        await self.sync.reconcile()
        later = FakeTransport()
        later.ids = iter(range(2001, 3000))
        later.pending = [Answer("1001", "A", "owner"), Answer("1001", "noise", "stranger")]
        second = self.add("Pinned patch?")
        await self.new_sync(later).start()
        self.assertEqual(list(later.posts), ["2001"])
        self.assertEqual(self.item(second).fields["thread"], "2001")
        self.assertEqual(self.item(qid).answer, "A")
        self.assertEqual(self.notified, [qid])

    async def test_item_deleted_while_posting_is_withdrawn(self):
        qid = self.add()
        post = self.t.post

        async def racing_post(item):
            board.update(self.path, lambda b: board.delete(b, item.id))
            return await post(item)
        self.t.post = racing_post
        await self.sync.reconcile()
        self.assertEqual(self.t.closed, [("1001", f"{qid} was withdrawn.")])
        self.assertEqual(self.sync.threads, {})

    async def test_hand_set_thread_is_adopted(self):
        qid = self.add(thread="555")
        await self.sync.reconcile()
        self.assertEqual((self.t.posts, self.sync.threads), ({}, {"555": qid}))

    async def answered(self):
        """An item posted in thread 1001 and answered there."""
        qid = self.add()
        await self.sync.reconcile()
        await self.sync.handle(Answer("1001", "net", "owner"))
        self.assertTrue(self.item(qid).answer)
        return qid

    async def settled(self):
        """An item posted in thread 1001 and answered outside Discord."""
        qa = self.add()
        await self.sync.reconcile()
        board.update(self.path, lambda b: board.set_answer(b, qa, "net", "terminal"))
        await self.sync.reconcile()
        return qa

    async def reused(self, **fields):
        """An answered item and its follow-up, reconciled into the same thread."""
        qa = await self.answered()
        qb = self.add("Net of what?", followup=qa, **fields)
        await self.sync.reconcile()
        return qa, qb

    def delete(self, qid):
        board.update(self.path, lambda b: board.delete(b, qid))

    def fresh(self):
        self.tearDown()
        self.setUp()

    async def test_followup_is_posted_into_the_followed_items_thread(self):
        qa, qb = await self.reused()
        self.assertEqual(list(self.t.posts), ["1001"])
        self.assertEqual(self.t.into, [("1001", qb)])
        self.assertEqual(self.item(qb).fields.get("thread"), "1001")
        self.assertEqual(self.sync.threads, {"1001": qb})

    async def test_deleting_the_followed_item_keeps_the_thread_open(self):
        for order in ("reconciled before the delete", "deleted before the reconcile"):
            with self.subTest(order):
                self.fresh()
                qa = await self.answered()
                qb = self.add("Net of what?", followup=qa)
                if order == "reconciled before the delete":
                    await self.sync.reconcile()
                self.delete(qa)
                await self.sync.reconcile()
                await self.sync.reconcile()
                self.assertEqual(list(self.t.posts), ["1001"])
                self.assertEqual(self.t.closed, [])

    async def test_followup_of_an_item_closed_or_never_posted_gets_a_new_thread(self):
        async def closed():
            qa = await self.answered()
            self.delete(qa)
            await self.sync.reconcile()
            self.assertEqual(self.t.closed, [("1001", f"{qa} is closed.")])
            self.assertIn("1001", self.sync.closed)
            return qa

        async def never_posted():
            self.add("Other?")
            qa = self.add()
            board.update(self.path, lambda b: board.set_answer(b, qa, "net", "terminal"))
            await self.sync.reconcile()
            self.assertEqual(list(self.t.posts), ["1001"])
            return qa

        async def gone_outside_the_bot():
            qa = await self.answered()
            self.t.deleted.append("1001")
            return qa

        async def unknown():
            await self.answered()
            return "Q99"
        # case, how the followed item stands, the new thread's id
        for name, setup, thread in [("closed", closed, "1002"), ("never posted", never_posted, "1002"),
                                    ("thread gone", gone_outside_the_bot, "1002"),
                                    ("unknown id", unknown, "1002")]:
            with self.subTest(name):
                self.fresh()
                self.sync.delete_after = 3600
                qa = await setup()
                qb = self.add("Net of what?", followup=qa)
                await self.sync.reconcile()
                self.assertEqual(self.t.into, [])
                self.assertEqual(self.item(qb).fields["thread"], thread)
                self.assertEqual(self.sync.threads.get(thread), qb)

    async def test_reply_in_a_reused_thread_answers_the_followup(self):
        qa, qb = await self.reused()
        await self.sync.handle(Answer("1001", "of tax", "owner"))
        self.assertEqual((self.item(qa).answer, self.item(qb).answer), ("net", "of tax"))

    async def test_press_on_the_followed_items_button_is_refused(self):
        qa, qb = await self.reused(options="A) of tax | B) of fees")
        await self.sync.handle(Answer("1001", "", "owner", option="A", question=qa))
        self.assertEqual(self.t.replies[-1], ("1001", f"{qa} is closed; tap an option on {qb} instead."))
        self.assertEqual((self.item(qa).answer, self.item(qb).answer, self.notified), ("net", "", [qa]))

    async def test_press_without_a_question_id_answers_the_threads_current_item(self):
        qa, qb = await self.reused(options="A) of tax | B) of fees")
        await self.sync.handle(Answer("1001", "", "owner", option="B"))
        self.assertEqual((self.item(qa).answer, self.item(qb).answer), ("net", "B) of fees"))

    async def test_last_followup_in_a_chain_closes_the_thread_once(self):
        qa, qb = await self.reused()
        await self.sync.handle(Answer("1001", "of tax", "owner"))
        qc = self.add("Which tax?", followup=qb)
        await self.sync.reconcile()
        self.delete(qa)
        self.delete(qb)
        await self.sync.reconcile()
        self.assertEqual((self.t.into, self.t.closed, self.sync.threads),
                         ([("1001", qb), ("1001", qc)], [], {"1001": qc}))
        self.delete(qc)
        await self.sync.reconcile()
        await self.sync.reconcile()
        self.assertEqual(self.t.closed, [("1001", f"{qc} is closed.")])

    async def test_restart_neither_reposts_a_followup_nor_loses_its_missed_reply(self):
        qa, qb = await self.reused()
        later = FakeTransport()
        later.ids = iter(range(2001, 3000))
        later.pending = [Answer("1001", "of tax", "owner")]
        await self.new_sync(later).start()
        self.assertEqual((later.posts, later.into), ({}, []))
        self.assertEqual((self.item(qa).answer, self.item(qb).answer), ("net", "of tax"))

    async def test_followup_of_a_settled_thread_is_announced_when_answered_outside(self):
        qa = await self.settled()
        self.assertEqual(len(self.t.closed), 1)
        qb = self.add("Net of what?", followup=qa)
        await self.sync.reconcile()
        self.assertEqual(self.t.into, [("1001", qb)])
        board.update(self.path, lambda b: board.set_answer(b, qb, "net", "terminal"))
        await self.sync.reconcile()
        self.assertEqual(self.t.closed[1:], [("1001", f"{qb} was answered outside Discord:\n> net")])

    async def test_followed_item_answered_outside_stays_quiet_after_the_rebind(self):
        qa = await self.settled()
        self.add("Net of what?", followup=qa)
        for _ in range(3):
            await self.sync.reconcile()
        self.assertEqual(self.t.closed, [("1001", f"{qa} was answered outside Discord:\n> net")])
        self.assertEqual(self.new_sync(self.t).settled, {})

    async def test_second_followup_of_one_item_gets_its_own_thread(self):
        for when in ("same reconcile", "later reconcile"):
            with self.subTest(when):
                self.fresh()
                qa = await self.answered()
                qb = self.add("Net of what?", followup=qa)
                if when == "later reconcile":
                    await self.sync.reconcile()
                qc = self.add("Rounded how?", followup=qa)
                await self.sync.reconcile()
                self.assertEqual(self.t.into, [("1001", qb)])
                self.assertEqual(self.sync.threads, {"1001": qb, "1002": qc})

    async def test_thread_owner_comes_from_the_board_not_the_state_file(self):
        # file order, what the state file maps thread 1001 to
        for first, state in [("followup", "followed"), ("followup", None),
                             ("followed", "followed"), ("followed", None)]:
            with self.subTest(first=first, state=state):
                self.fresh()
                if first == "followed":
                    followed = self.add(thread="1001")
                    followup = self.add("Net of what?", followup=followed, thread="1001")
                else:
                    followup = self.add("Net of what?", followup="Q2", thread="1001")
                    followed = self.add(thread="1001")
                if state:
                    with open(self.state, "w") as f:
                        f.write('{"open": {"1001": "%s"}, "closed": {}, "settled": {}}' % followed)
                later = FakeTransport()
                later.pending = [Answer("1001", "of tax", "owner")]
                sync = self.new_sync(later)
                await sync.start()
                self.assertEqual((later.posts, later.into), ({}, []))
                self.assertEqual(sync.threads, {"1001": followup})
                self.assertEqual((self.item(followup).answer, self.item(followed).answer),
                                 ("of tax", ""))

    async def test_followup_withdrawn_while_posting_leaves_the_thread_to_its_owner(self):
        for settled in (False, True):
            with self.subTest(settled=settled):
                self.fresh()
                if settled:
                    qa = await self.settled()
                else:
                    qa = await self.answered()
                closes = len(self.t.closed)
                post_into = self.t.post_into

                async def racing_post_into(thread, item):
                    self.delete(item.id)
                    return await post_into(thread, item)
                self.t.post_into = racing_post_into
                qb = self.add("Net of what?", followup=qa)
                await self.sync.reconcile()
                self.assertEqual(self.sync.threads, {"1001": qa})
                notice = ("1001", f"{qb} was withdrawn.")
                self.assertEqual(self.t.closed[closes:], [notice] if settled else [])
                self.assertEqual(notice in self.t.replies, not settled)
                self.delete(qa)
                await self.sync.reconcile()
                self.assertEqual(self.t.closed[-1], ("1001", f"{qa} is closed."))

    async def test_watch_reacts_to_board_edits(self):
        task = asyncio.create_task(self.sync.watch(0.05))
        await asyncio.sleep(0.1)
        qid = self.add()
        await asyncio.sleep(0.3)
        task.cancel()
        self.assertEqual(self.sync.threads, {"1001": qid})


class Driver(unittest.TestCase):
    def test_terminal_driver_session(self):
        d = tempfile.mkdtemp()
        try:
            path = os.path.join(d, "QUESTIONS.md")
            shutil.copy(TEMPLATE, path)
            board.update(path, lambda b: board.add(b, "Which rates?", {"options": "A) net | B) gross"}))
            r = subprocess.run([sys.executable, os.path.join(BOT, "fake.py"), path,
                                os.path.join(d, "s.json")],
                               input="tap Q1 b\nstranger Q1 hi\nthreads\nbogus\nquit\n",
                               capture_output=True, text=True, timeout=20)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.splitlines(), [
                "post 1001: Q1: Which rates? | blocks:  [A] [B]",
                "reply 1001: Recorded for Q1.",
                "notify manager: Q1 answered",
                "1001\tQ1",
                "unknown: bogus",
            ])
            self.assertEqual(board.parse(read(path)).get("Q1").answer, "B) gross")
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()

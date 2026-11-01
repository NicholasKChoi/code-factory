import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
try:
    import discord  # noqa: F401
    from discord_transport import BUTTON, DiscordTransport, Router  # noqa: E402
except ImportError:
    discord = None
import board  # noqa: E402
from sync import Sync  # noqa: E402

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "..", "templates", "QUESTIONS.md")
CHANNEL, OWNER, ME = 500, "42", 7


class FakeThread:
    def __init__(self, tid, parent_id=CHANNEL, history=()):
        self.id, self.parent_id = tid, parent_id
        self.sent, self.archived, self._history = [], False, list(history)

    async def send(self, text, view=None):
        self.sent.append((text, view))

    async def edit(self, archived):
        self.archived = archived

    async def history(self, limit):
        for m in reversed(self._history):  # newest first, like Discord
            yield m


class FakeParent:
    def __init__(self, client):
        self.client = client

    async def create_thread(self, name, type, auto_archive_duration):
        t = FakeThread(1000 + len(self.client.channels))
        t.name = name
        self.client.channels[t.id] = t
        return t


class FakeClient:
    def __init__(self):
        self.user = NS(id=ME)
        self.channels = {}
        self.channels[CHANNEL] = FakeParent(self)

    def get_channel(self, cid):
        return self.channels.get(cid)

    async def fetch_channel(self, cid):
        raise discord.NotFound(NS(status=404, reason="nf"), "unknown channel")


def msg(author, content, thread):
    return NS(author=NS(id=int(author), bot=int(author) == ME), content=content, channel=thread)


@unittest.skipIf(discord is None, "discord.py not installed")
class DiscordTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(TEMPLATE, self.path)
        self.client = FakeClient()
        self.router = Router(CHANNEL, OWNER)
        self.sync = Sync(self.path, DiscordTransport(self.client, CHANNEL, "sim"), OWNER,
                         os.path.join(self.dir, "threads.json"))
        self.router.syncs.append(self.sync)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def add(self, **fields):
        return board.update(self.path, lambda b: board.add(b, "Which rule?", fields, "Why."))

    def item(self, qid):
        with open(self.path) as f:
            return board.parse(f.read()).get(qid)

    async def posted(self):
        qid = self.add(kind="decision", options="A) one: cheap | B) two: exact",
                       recommendation="B: exact")
        await self.sync.reconcile()
        return qid, self.client.channels[int(self.item(qid).fields["thread"])]

    async def test_post_names_thread_and_adds_a_button_per_option(self):
        qid, thread = await self.posted()
        self.assertEqual(thread.name, f"sim {qid}: Which rule?")
        text, view = thread.sent[0]
        self.assertIn("A) one: cheap", text)
        ids = [b.custom_id for b in view.children]
        self.assertEqual(ids, [BUTTON + "A", BUTTON + "B"])
        styles = [b.style for b in view.children]
        self.assertEqual(styles, [discord.ButtonStyle.secondary, discord.ButtonStyle.primary])

    async def test_owner_reply_in_thread_records_answer(self):
        qid, thread = await self.posted()
        await self.router.on_message(msg(OWNER, "B, but log it", thread))
        self.assertEqual(self.item(qid).answer, "B, but log it")
        self.assertEqual(thread.sent[-1][0], f"Recorded for {qid}.")

    async def test_other_people_and_other_channels_are_ignored(self):
        qid, thread = await self.posted()
        await self.router.on_message(msg("99", "A", thread))
        await self.router.on_message(msg(OWNER, "A", FakeThread(thread.id, parent_id=1)))
        self.assertEqual(self.item(qid).answer, "")

    async def test_button_press_records_the_option_text(self):
        qid, thread = await self.posted()
        deferred = []

        async def defer():
            deferred.append(True)
        interaction = NS(data={"custom_id": BUTTON + "A"}, channel=thread, user=NS(id=int(OWNER)),
                         response=NS(defer=defer))
        await self.router.on_interaction(interaction)
        self.assertEqual(deferred, [True])
        self.assertEqual(self.item(qid).answer, "A) one: cheap")

    async def test_missed_returns_owner_messages_after_the_bots_last_one(self):
        t = FakeThread(77, history=[msg(OWNER, "old", None), msg(ME, "Recorded.", None),
                                    msg(OWNER, "first", None), msg(OWNER, "second", None)])
        self.client.channels[77] = t
        got = await self.sync.transport.missed({"77": "Q1", "404": "Q2"})
        self.assertEqual([a.text for a in got], ["first", "second"])
        self.assertEqual({a.thread for a in got}, {"77"})

    async def test_deleting_an_item_archives_its_thread(self):
        qid, thread = await self.posted()
        board.update(self.path, lambda b: board.delete(b, qid))
        await self.sync.reconcile()
        self.assertTrue(thread.archived)
        self.assertEqual(thread.sent[-1][0], f"{qid} is closed.")


if __name__ == "__main__":
    unittest.main()

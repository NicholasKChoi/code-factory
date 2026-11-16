import asyncio
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
try:
    import discord  # noqa: F401
    import run  # noqa: E402
    from discord_transport import BUTTON, FILE_MAX, DiscordTransport, Router  # noqa: E402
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

    async def send(self, text, view=None, allowed_mentions=None):
        self.sent.append((text, view))
        self.mentions = allowed_mentions

    async def edit(self, archived):
        self.archived = archived

    async def delete(self):
        if getattr(self, "forbidden", False):
            raise discord.Forbidden(NS(status=403, reason="forbidden"), "missing permissions")
        self.deleted = True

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


class FakeAttachment:
    def __init__(self, filename, data, size=None):
        self.filename, self.data = filename, data
        self.size = len(data) if size is None else size

    async def read(self):
        return self.data


def msg(author, content, thread, attachments=()):
    return NS(author=NS(id=int(author), bot=int(author) == ME), content=content, channel=thread,
              attachments=list(attachments))


@unittest.skipIf(discord is None, "discord.py not installed")
class ProxyTest(unittest.TestCase):
    def test_proxy_comes_from_the_environment(self):
        self.assertEqual(run.proxy_from({"HTTPS_PROXY": "http://p:3128"}), "http://p:3128")
        self.assertEqual(run.proxy_from({"https_proxy": "http://q:1"}), "http://q:1")
        self.assertEqual(run.proxy_from({"ALL_PROXY": "http://r:2"}), "http://r:2")

    def test_delete_delay_comes_from_the_environment(self):
        self.assertEqual(run.delete_after({}), 24 * 3600)
        self.assertEqual(run.delete_after({"DISCORD_DELETE_CLOSED_HOURS": "0.5"}), 1800)
        self.assertIsNone(run.delete_after({"DISCORD_DELETE_CLOSED_HOURS": "never"}))
        for bad in ("-1", "soon"):
            with self.assertRaises(ValueError):
                run.delete_after({"DISCORD_DELETE_CLOSED_HOURS": bad})

    def test_no_proxy_without_one_set(self):
        self.assertIsNone(run.proxy_from({}))
        self.assertIsNone(run.proxy_from({"HTTPS_PROXY": ""}))

    def test_client_sends_requests_through_the_proxy(self):
        client = discord.Client(intents=discord.Intents.default(), proxy="http://p:3128")
        self.assertEqual(client.http.proxy, "http://p:3128")


@unittest.skipIf(discord is None, "discord.py not installed")
class DiscordTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "QUESTIONS.md")
        shutil.copy(TEMPLATE, self.path)
        self.client = FakeClient()
        self.router = Router(CHANNEL, OWNER)
        self.sync = Sync(self.path, DiscordTransport(self.client, CHANNEL, "sim", OWNER), OWNER,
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
        self.assertTrue(text.startswith(f"<@{OWNER}> "))  # pings the owner and joins them to the thread
        self.assertEqual([u.id for u in thread.mentions.users], [int(OWNER)])
        self.assertFalse(thread.mentions.everyone)
        ids = [b.custom_id for b in view.children]
        self.assertEqual(ids, [BUTTON + "A", BUTTON + "B"])
        styles = [b.style for b in view.children]
        self.assertEqual(styles, [discord.ButtonStyle.secondary, discord.ButtonStyle.primary])

    async def test_owner_reply_in_thread_records_answer(self):
        qid, thread = await self.posted()
        await self.router.on_message(msg(OWNER, "B, but log it", thread))
        self.assertEqual(self.item(qid).answer, "B, but log it")
        self.assertEqual(thread.sent[-1][0], f"Recorded for {qid}.")

    async def test_attachment_only_reply_is_saved_and_cited(self):
        qid, thread = await self.posted()
        await self.router.on_message(msg(OWNER, "", thread, [FakeAttachment("shot.png", b"img")]))
        self.assertEqual(self.item(qid).answer, f"Attached: reports/attachments/{qid}-shot.png")

    async def test_oversize_attachment_is_noted_not_saved(self):
        qid, thread = await self.posted()
        big = FakeAttachment("huge.log", b"", size=FILE_MAX + 1)
        await self.router.on_message(msg(OWNER, "see log", thread, [big]))
        self.assertIn("not saved", self.item(qid).answer)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "reports")))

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

    async def test_expired_button_press_is_still_recorded(self):
        qid, thread = await self.posted()

        async def defer():
            raise discord.NotFound(NS(status=404, reason="nf"), "Unknown interaction")
        interaction = NS(data={"custom_id": BUTTON + "A"}, channel=thread, user=NS(id=int(OWNER)),
                         response=NS(defer=defer))
        with self.assertLogs("code-factory-bot", "WARNING"):
            await self.router.on_interaction(interaction)
        self.assertEqual(self.item(qid).answer, "A) one: cheap")
        self.assertIn(f"Recorded for {qid}.", [t for t, _ in thread.sent])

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

    async def test_delete_removes_the_thread_and_tolerates_missing_permission(self):
        qid, thread = await self.posted()
        await self.sync.transport.delete(str(thread.id))
        self.assertTrue(thread.deleted)
        other = FakeThread(901)
        other.forbidden = True
        self.client.channels[901] = other
        with self.assertLogs("code-factory-bot", "WARNING"):
            await self.sync.transport.delete("901")
        await self.sync.transport.delete("404")  # already gone


@unittest.skipIf(discord is None, "discord.py not installed")
class DriveHookTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.project = os.path.join(self.dir, "proj")
        os.makedirs(self.project)
        self.called = os.path.join(self.dir, "called")
        stub = os.path.join(self.dir, "drive.sh")
        with open(stub, "w") as f:
            f.write(f'echo "$@" > {self.called}\n')
        self.saved = run.DRIVE, run.STATE_DIR
        run.DRIVE, run.STATE_DIR = stub, self.dir

    def tearDown(self):
        run.DRIVE, run.STATE_DIR = self.saved
        shutil.rmtree(self.dir)

    async def answer(self, project_md):
        with open(os.path.join(self.project, "PROJECT.md"), "w") as f:
            f.write(project_md)
        await run.answered_in(os.path.join(self.project, "QUESTIONS.md"))("Q1")
        for _ in range(50):
            if os.path.exists(self.called):
                break
            await asyncio.sleep(0.05)

    async def test_answer_starts_the_loop_when_the_project_opted_in(self):
        await self.answer("questionBoard: true\ndriveOnAnswer: true  # on\n")
        with open(self.called) as f:
            self.assertEqual(f.read().split(), ["--from-answer", self.project])

    async def test_answer_does_nothing_when_the_project_did_not_opt_in(self):
        await self.answer("driveOnAnswer: false\n")
        self.assertFalse(os.path.exists(self.called))


@unittest.skipIf(discord is None, "discord.py not installed")
class BootDriveTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.called = os.path.join(self.dir, "called")
        stub = os.path.join(self.dir, "drive.sh")
        with open(stub, "w") as f:
            f.write(f'echo "$@" >> {self.called}\n')
        self.saved = run.DRIVE, run.STATE_DIR
        run.DRIVE, run.STATE_DIR = stub, self.dir

    def tearDown(self):
        run.DRIVE, run.STATE_DIR = self.saved
        shutil.rmtree(self.dir)

    def board(self, name, opted_in=True, state="state"):
        project = os.path.join(self.dir, state, "projects", name)
        os.makedirs(project, exist_ok=True)
        with open(os.path.join(project, "PROJECT.md"), "w") as f:
            f.write(f"driveOnAnswer: {'true' if opted_in else 'false'}\n")
        return os.path.join(project, "QUESTIONS.md")

    async def started(self, count):
        for _ in range(100):
            if os.path.exists(self.called):
                with open(self.called) as f:
                    lines = f.read().splitlines()
                if len(lines) >= count:
                    return lines
            await asyncio.sleep(0.05)
        return []

    async def test_each_opted_in_project_starts_once_and_opted_out_never(self):
        a, b, off = self.board("a"), self.board("b"), self.board("off", opted_in=False)
        await run.start_boot_drives([a, off, b, a])
        await self.started(2)
        await asyncio.sleep(0.3)
        with open(self.called) as f:
            lines = f.read().splitlines()
        self.assertEqual(sorted(lines), sorted("--from-answer " + os.path.dirname(x) for x in (a, b)))

    async def test_a_failing_project_does_not_stop_the_next(self):
        a, b = self.board("a"), self.board("b")
        calls = []

        async def flaky(project, why, *flags):
            calls.append(project)
            if len(calls) == 1:
                raise OSError("boom")
        with mock.patch.object(run, "start_drive", flaky):
            await run.start_boot_drives([a, b])
        self.assertEqual(calls, [os.path.dirname(a), os.path.dirname(b)])

    async def test_the_reason_logged_says_boot(self):
        a = self.board("a")
        await run.start_boot_drives([a])
        await self.started(1)
        with open(os.path.join(self.dir, "drive-loop.log")) as f:
            line = f.read()
        self.assertIn(" bot boot: drive-loop --from-answer " + os.path.dirname(a), line)


@unittest.skipIf(discord is None, "discord.py not installed")
class SlashTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        import slash
        self.dir = tempfile.mkdtemp()
        self.project = os.path.join(self.dir, "state", "projects", "pay")
        os.makedirs(self.project)
        self.filed = []

        async def on_filed(project, kind, line):
            self.filed.append((project, kind))
            return "drive started"
        self.tree = slash.install(discord.Client(intents=discord.Intents.none()), OWNER,
                                  {"pay": self.project}, on_filed)

    def tearDown(self):
        shutil.rmtree(self.dir)

    async def call(self, name, user, summary, project=""):
        sent = []

        async def send_message(text, ephemeral=False):
            sent.append((text, ephemeral))
        it = NS(user=NS(id=int(user)), response=NS(send_message=send_message))
        await self.tree.get_command(name).callback(it, summary=summary, project=project)
        return sent

    async def test_owner_files_each_kind_and_the_drive_hook_runs(self):
        self.assertEqual(sorted(c.name for c in self.tree.get_commands()), ["bug", "chore", "docs"])
        [(text, private)] = await self.call("bug", OWNER, "totals wrong")
        self.assertIn("(standalone bug) totals wrong", text)
        self.assertIn("drive started", text)
        self.assertFalse(private)
        self.assertEqual(self.filed, [(self.project, "bug")])
        with open(os.path.join(self.dir, "state", "BACKLOG.md")) as f:
            self.assertIn("- (standalone bug) totals wrong", f.read())

    async def test_others_and_unknown_projects_are_refused_privately(self):
        [(text, private)] = await self.call("docs", "99", "x")
        self.assertTrue(private)
        self.assertIn("Only the owner", text)
        [(text, private)] = await self.call("chore", OWNER, "x", project="nope")
        self.assertTrue(private)
        self.assertIn("no project", text)
        self.assertEqual(self.filed, [])


if __name__ == "__main__":
    unittest.main()

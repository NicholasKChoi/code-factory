import asyncio
import contextlib
import functools
import inspect
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
try:
    import discord  # noqa: F401
    import run  # noqa: E402
    import slash  # noqa: E402
    from discord_transport import BUTTON, FILE_MAX, DiscordTransport, Router  # noqa: E402
except ImportError:
    discord = None
import board  # noqa: E402
import intake  # noqa: E402
from sync import Sync  # noqa: E402
from state_home import isolate  # noqa: E402


setUpModule = isolate

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "..", "templates", "QUESTIONS.md")
GRAPH_TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "..", "templates", "TASK-GRAPH.md")
CONTROL = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "control.py")
LOCK = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "lock.py")
INTERACTIVE = {"CLAUDE_CODE_SESSION_ID": "bob"}
LOOP_HOLDER = {"CODE_FACTORY_LOCK_OWNER": "drive-x"}
FULL_REQUEST = "at=2026-11-18T17:03:00-0800\nsource=Discord\n"
LEAN_REQUEST = "at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=yes\n"
CHANNEL, OWNER, ME = 500, "42", 7


def scripts_dir(parent, drive_loop):
    """A scripts dir for run.SCRIPTS_DIR: a drive-loop.py stub with the given Python body beside copies of the
    real lock.py, the plugin.py and code-repo.py it calls."""
    scripts = os.path.join(parent, "scripts")
    os.makedirs(scripts)
    with open(os.path.join(scripts, "drive-loop.py"), "w") as f:
        f.write(drive_loop)
    for name in ("lock.py", "plugin.py", "code-repo.py"):
        shutil.copy(os.path.join(os.path.dirname(LOCK), name), scripts)
    return scripts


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
        self.guild = NS(id=900)
        self.sent = []

    async def send(self, text, allowed_mentions=None):
        self.sent.append((text, allowed_mentions))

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
        self.assertEqual(ids, [f"{BUTTON}{qid}:A", f"{BUTTON}{qid}:B"])
        styles = [b.style for b in view.children]
        self.assertEqual(styles, [discord.ButtonStyle.secondary, discord.ButtonStyle.primary])

    async def test_post_message_goes_to_the_channel_pinging_only_the_owner(self):
        transport = DiscordTransport(self.client, CHANNEL, "sim", OWNER)
        await transport.post_message("drive stopped")
        sent = self.client.channels[CHANNEL].sent
        self.assertEqual([text for text, _ in sent], [f"<@{OWNER}> drive stopped"])
        mentions = sent[0][1]
        self.assertEqual([u.id for u in mentions.users], [int(OWNER)])
        self.assertIs(mentions.everyone, False)
        self.assertIs(mentions.roles, False)
        self.assertEqual(await transport.thread_url("1234"), "https://discord.com/channels/900/1234")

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

    async def test_followup_reopens_the_archived_thread_and_asks_there(self):
        qa, thread = await self.posted()
        board.update(self.path, lambda b: board.set_answer(b, qa, "A", "terminal"))
        await self.sync.reconcile()
        self.assertTrue(thread.archived)
        threads = len(self.client.channels)
        qb = self.add(options="A) gross | B) net", followup=qa)
        await self.sync.reconcile()
        self.assertFalse(thread.archived)
        text, view = thread.sent[-1]
        self.assertTrue(text.startswith(f"<@{OWNER}> **sim {qb}: Which rule?**"), text)
        self.assertEqual([u.id for u in thread.mentions.users], [int(OWNER)])
        self.assertEqual([b.custom_id for b in view.children], [f"{BUTTON}{qb}:A", f"{BUTTON}{qb}:B"])
        self.assertEqual((len(self.client.channels), thread.name), (threads, f"sim {qa}: Which rule?"))

    def press(self, thread, custom_id):
        async def defer():
            pass
        return self.router.on_interaction(NS(data={"custom_id": custom_id}, channel=thread,
                                             user=NS(id=int(OWNER)), response=NS(defer=defer)))

    async def test_followed_items_button_is_refused_and_the_followups_button_records(self):
        qa, thread = await self.posted()
        old = [b.custom_id for b in thread.sent[0][1].children]
        await self.router.on_message(msg(OWNER, "B", thread))
        qb = self.add(options="A) gross | B) net", followup=qa)
        await self.sync.reconcile()
        new = [b.custom_id for b in thread.sent[-1][1].children]
        await self.press(thread, old[0])
        self.assertEqual(thread.sent[-1][0], f"{qa} is closed; tap an option on {qb} instead.")
        self.assertEqual((self.item(qa).answer, self.item(qb).answer), ("B", ""))
        await self.press(thread, new[1])
        self.assertEqual(self.item(qb).answer, "B) net")

    async def test_button_without_a_question_id_answers_the_threads_current_item(self):
        qa, thread = await self.posted()
        await self.router.on_message(msg(OWNER, "B", thread))
        qb = self.add(options="A) gross | B) net", followup=qa)
        await self.sync.reconcile()
        await self.press(thread, BUTTON + "A")
        self.assertEqual((self.item(qa).answer, self.item(qb).answer), ("B", "A) gross"))

    async def test_followup_of_a_vanished_thread_opens_a_new_one(self):
        qa, thread = await self.posted()
        self.client.channels[thread.id] = None  # deleted outside the bot; fetch_channel finds nothing
        qb = self.add(followup=qa)
        await self.sync.reconcile()
        opened = self.client.channels.get(int(self.item(qb).fields["thread"]))
        self.assertEqual(getattr(opened, "name", None), f"sim {qb}: Which rule?")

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
        stub = scripts_dir(self.dir, f'import sys\nopen({self.called!r}, "w").write(" ".join(sys.argv[1:]) + "\\n")\n')
        self.saved = run.SCRIPTS_DIR, run.STATE_DIR
        run.SCRIPTS_DIR, run.STATE_DIR = stub, self.dir

    def tearDown(self):
        run.SCRIPTS_DIR, run.STATE_DIR = self.saved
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
        stub = scripts_dir(self.dir, f'import sys\nopen({self.called!r}, "a").write(" ".join(sys.argv[1:]) + "\\n")\n')
        self.saved = run.SCRIPTS_DIR, run.STATE_DIR
        run.SCRIPTS_DIR, run.STATE_DIR = stub, self.dir

    def tearDown(self):
        run.SCRIPTS_DIR, run.STATE_DIR = self.saved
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



    async def test_returns_the_dirs_it_started(self):
        a, off, bad = self.board("a"), self.board("off", opted_in=False), self.board("bad")

        async def start(project, why, *flags):
            if project == os.path.dirname(bad):
                raise OSError("boom")
        with mock.patch.object(run, "start_drive", start), self.assertLogs("code-factory-bot", "ERROR"):
            started = await run.start_boot_drives([a, off, bad])
        self.assertEqual(started, {os.path.dirname(a)})


# Each stub appends "<form> <session leader?> <args>" to $CF_RECORD and prints <form>-out/-err.
SH_STUB = ('leader=no; [ "$(ps -o sid= -p $$ | tr -d " ")" = "$$" ] && leader=yes\n'
           'echo "sh $leader $*" >> "$CF_RECORD"\necho sh-out\necho sh-err >&2\nexit 3\n')
PY_STUB = ('import os, sys\nleader = "yes" if os.getsid(0) == os.getpid() else "no"\n'
           'with open(os.environ["CF_RECORD"], "a") as f:\n'
           '    f.write(" ".join(["py", leader, sys.executable, *sys.argv[1:]]) + "\\n")\n'
           'print("py-out")\nprint("py-err", file=sys.stderr)\nsys.exit(4)\n')


@unittest.skipIf(discord is None, "discord.py not installed")
class PluginCmdTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.scripts = os.path.join(self.dir, "scripts")
        os.makedirs(self.scripts)
        self.record = os.path.join(self.dir, "record")
        env = mock.patch.dict(os.environ, CF_RECORD=self.record)
        env.start()
        self.addCleanup(env.stop)
        self.saved = run.SCRIPTS_DIR, run.STATE_DIR
        run.SCRIPTS_DIR, run.STATE_DIR = self.scripts, self.dir

    def tearDown(self):
        run.SCRIPTS_DIR, run.STATE_DIR = self.saved
        shutil.rmtree(self.dir)

    def stub(self, name, text):
        with open(os.path.join(self.scripts, name), "w") as f:
            f.write(text)

    async def records(self, count):
        for _ in range(100):
            if os.path.exists(self.record):
                with open(self.record) as f:
                    lines = f.read().splitlines()
                if len(lines) >= count:
                    return lines
            await asyncio.sleep(0.05)
        self.fail("the stub did not record %d runs" % count)

    async def test_start_drive_runs_the_sh_then_the_py_added_beside_it_detached(self):
        self.stub("drive-loop.sh", SH_STUB)
        await run.start_drive("/p", "why", "--from-answer")
        self.assertEqual(await self.records(1), ["sh yes --from-answer /p"])
        self.stub("drive-loop.py", PY_STUB)
        await run.start_drive("/p", "why", "--lean")
        self.assertEqual((await self.records(2))[1], " ".join(["py", "yes", sys.executable, "--lean", "/p"]))
        for _ in range(100):
            with open(os.path.join(self.dir, "drive-loop.log")) as f:
                log = f.read()
            if "py-err" in log:
                break
            await asyncio.sleep(0.05)
        for line in ("sh-out", "sh-err", "py-out", "py-err"):
            self.assertIn(line + "\n", log)

    async def test_lock_sh_returns_the_sh_then_the_py_added_beside_it(self):
        self.stub("lock.sh", SH_STUB)
        self.assertEqual(await run.lock_sh("status", "/p"), (3, "sh-out\n", "sh-err"))
        self.assertEqual(await self.records(1), ["sh no status /p"])
        self.stub("lock.py", PY_STUB)
        self.assertEqual(await run.lock_sh("status", "/p"), (4, "py-out\n", "py-err"))
        self.assertEqual((await self.records(2))[1], " ".join(["py", "no", sys.executable, "status", "/p"]))

    async def test_a_launch_that_finds_no_file_raises_a_directory_counting_as_none(self):
        os.makedirs(os.path.join(self.scripts, "lock.py"))
        for name, launch in (("drive-loop", run.start_drive("/p", "why")), ("lock", run.lock_sh("status"))):
            with self.subTest(name), self.assertRaisesRegex(FileNotFoundError, "^%s$" % name):
                await launch


STUB_CONTROL ="""import json, os, sys, time
cfg = json.load(open({cfg!r}))
with open({calls!r}, "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open({pid!r}, "w") as f:
    f.write(str(os.getpid()))
time.sleep(cfg["sleep"])
sys.stdout.write(cfg["out"])
sys.stderr.write(cfg["err"])
sys.exit(cfg["code"])
"""


@unittest.skipIf(discord is None, "discord.py not installed")
class SlashTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.project = os.path.join(self.dir, "state", "projects", "pay")
        os.makedirs(self.project)
        self.cfg, self.calls, self.pid = (os.path.join(self.dir, n) for n in ("cfg.json", "calls", "pid"))
        stub = os.path.join(self.dir, "control.py")
        with open(stub, "w") as f:
            f.write(STUB_CONTROL.format(cfg=self.cfg, calls=self.calls, pid=self.pid))
        self.reply("done")
        self.saved = slash.CONTROL, slash.CONTROL_TIMEOUT
        slash.CONTROL = stub
        self.tree = self.install({"pay": self.project})

    def tearDown(self):
        slash.CONTROL, slash.CONTROL_TIMEOUT = self.saved
        shutil.rmtree(self.dir)

    def install(self, projects):
        return slash.install(discord.Client(intents=discord.Intents.none()), OWNER, projects)

    def reply(self, out="", err="", code=0, sleep=0):
        """Sets what the stub control.py prints and exits with."""
        with open(self.cfg, "w") as f:
            json.dump({"out": out, "err": err, "code": code, "sleep": sleep}, f)

    def ran(self):
        """The argv of each stub control.py run so far."""
        if not os.path.exists(self.calls):
            return []
        with open(self.calls) as f:
            return [json.loads(line) for line in f]

    async def call(self, name, user=OWNER, tree=None, **options):
        """Runs a command; returns its interaction events in order: (ephemeral|public, text) per
        send_message, (defer, thinking, whether control.py had run yet), (followup, text)."""
        events = []

        async def send_message(text, ephemeral=False):
            events.append(("ephemeral" if ephemeral else "public", text))

        async def defer(thinking=False):
            events.append(("defer", thinking, bool(self.ran())))

        async def send(text):
            events.append(("followup", text))
        it = NS(user=NS(id=int(user)), response=NS(send_message=send_message, defer=defer),
                followup=NS(send=send))
        await (tree or self.tree).get_command(name).callback(it, **options)
        return events

    def test_the_six_commands_and_their_options(self):
        params = {c.name: [p.name for p in c.parameters] for c in self.tree.get_commands()}
        filing = ["summary", "project"]
        self.assertEqual(params, {"bug": filing, "chore": filing, "docs": filing, "feature": filing,
                                  "drive": ["project"], "status": ["project"]})

    async def test_each_command_defers_runs_control_and_follows_up_publicly(self):
        rows = [
            ("bug", {"summary": "totals wrong"}, ["file", "bug", "totals wrong", "--source", "Discord"]),
            ("chore", {"summary": "tidy logs", "project": "pay"},
             ["file", "chore", "tidy logs", "--source", "Discord"]),
            ("docs", {"summary": "guide stale"}, ["file", "docs", "guide stale", "--source", "Discord"]),
            ("feature", {"summary": "dark mode"}, ["file", "feature", "dark mode", "--source", "Discord"]),
            ("drive", {}, ["drive", "--source", "Discord"]),
            ("status", {"project": "pay"}, ["status"]),
        ]
        for name, options, args in rows:
            with self.subTest(name):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                self.reply(f"{name} reply\n")
                events = await self.call(name, **options)
                self.assertEqual(self.ran(), [[self.project, *args]])
                self.assertEqual(events, [("defer", True, False), ("followup", f"{name} reply")])

    async def test_refusals_are_ephemeral_before_any_defer_and_run_nothing(self):
        two = self.install({"pay": self.project, "ops": self.project + "-ops"})
        rows = [
            ("non-owner", "bug", "99", self.tree, {"summary": "x"}, "Only the owner"),
            ("unknown project", "drive", OWNER, self.tree, {"project": "nope"}, "no project 'nope'"),
            ("empty with several projects", "status", OWNER, two, {}, "more than one project"),
        ]
        for case, name, user, tree, options, text in rows:
            with self.subTest(case):
                if os.path.exists(self.calls):
                    os.remove(self.calls)
                events = await self.call(name, user, tree, **options)
                self.assertEqual([e[0] for e in events], ["ephemeral"])
                self.assertIn(text, events[0][1])
                self.assertEqual(self.ran(), [])

    async def test_reply_is_stdout_else_stderr_cut_to_the_limit(self):
        slash.CONTROL_TIMEOUT = 2
        rows = [
            ("non-zero exit shows stdout", dict(out="held by a manager\n", err="noise", code=3),
             "held by a manager"),
            ("stderr when stdout is empty", dict(err="usage: control.py\n", code=2), "usage: control.py"),
            ("no output at all", dict(code=1), "control.py exited 1 with no output"),
            ("timeout kills control.py", dict(out="late", sleep=30), "control.py timed out"),
            ("over 2000 characters", dict(out="x" * 2500), "x" * 2000),
        ]
        for case, stub, expected in rows:
            with self.subTest(case):
                self.reply(**stub)
                began = time.monotonic()
                events = await self.call("drive")
                self.assertEqual(events[-1], ("followup", expected))
                if stub.get("sleep"):
                    self.assertLess(time.monotonic() - began, 10)
                    with open(self.pid) as f:
                        with self.assertRaises(ProcessLookupError):  # killed and reaped
                            os.kill(int(f.read()), 0)

    async def test_a_filing_writes_no_backlog_and_starts_no_drive_itself(self):
        with open(os.path.join(self.project, "PROJECT.md"), "w") as f:
            f.write("driveOnAnswer: true\n")
        with mock.patch.object(intake, "add") as add, mock.patch.object(run, "start_drive") as start:
            events = await self.call("bug", summary="totals wrong")
        self.assertEqual(events[-1], ("followup", "done"))
        add.assert_not_called()
        start.assert_not_called()
        self.assertFalse(os.path.exists(os.path.join(self.dir, "state", "BACKLOG.md")))

    async def test_real_control_files_refuses_a_repeat_and_reports_status(self):
        slash.CONTROL = self.saved[0]
        shutil.copy(GRAPH_TEMPLATE, os.path.join(self.project, "TASK-GRAPH.md"))
        backlog = os.path.join(self.dir, "state", "BACKLOG.md")
        with mock.patch.dict(os.environ, XDG_STATE_HOME=os.path.join(self.dir, "xdg")):
            [deferred, (kind, first)] = await self.call("bug", summary="totals wrong")
            with open(backlog) as f:
                filed = f.read()
            [_, (again_kind, again)] = await self.call("bug", summary="totals  wrong")
            [_, (_, status)] = await self.call("status")
        [line] = [x for x in filed.splitlines() if x.startswith("- ")]
        self.assertTrue(line.startswith("- (standalone bug) totals wrong (owner via Discord, "), line)
        self.assertEqual((deferred, kind), (("defer", True, False), "followup"))
        self.assertTrue(first.startswith("Filed for pay: " + line), first)
        self.assertEqual(again_kind, "followup")
        self.assertTrue(again.startswith("Already filed for pay: - (standalone bug) totals wrong"), again)
        with open(backlog) as f:
            self.assertEqual(f.read(), filed)
        self.assertEqual(status.splitlines()[0], "pay")


@unittest.skipIf(discord is None, "discord.py not installed")
class StartupTest(unittest.IsolatedAsyncioTestCase):
    async def test_heartbeat_first_boot_drives_before_the_request_loop(self):
        boards = ["/p/a/QUESTIONS.md", "/p/b/QUESTIONS.md"]
        booted = {"/p/a"}
        for failing in (None, "write_alive", "slash"):
            with self.subTest(failing=failing):
                calls, tasks = [], []

                def write_alive(b):
                    calls.append(("write_alive", b))
                    if failing == "write_alive":
                        raise OSError("state dir full")

                async def sync_slash():
                    calls.append("slash")
                    if failing == "slash":
                        raise RuntimeError("missing applications.commands")

                async def start_board(b):
                    calls.append(("board", b))
                    return transports[b]

                async def boot(b):
                    calls.append("boot")
                    return booted

                def requests(b, got, **sweep):
                    calls.append(("requests", got))
                    passed.update(sweep)
                    return asyncio.sleep(0)
                transports, passed = {b: object() for b in boards}, {}
                before = time.time()
                with mock.patch.multiple(run, write_alive=write_alive, start_boot_drives=boot,
                                         request_loop=requests):
                    with self.assertNoLogs("code-factory-bot", "ERROR") if failing is None \
                            else self.assertLogs("code-factory-bot", "ERROR"):
                        try:
                            await run.start_up(boards, sync_slash, start_board, tasks)
                        except Exception as e:
                            self.fail(f"startup stopped at {calls[-1]}: {e!r}")
                self.assertEqual(len(tasks), 1)
                await asyncio.gather(*tasks)
                self.assertEqual(calls, [("write_alive", boards), "slash", ("board", boards[0]),
                                         ("board", boards[1]), "boot", ("requests", booted)])
                self.assertIs(calls[-1][1], booted)
                self.assertEqual(passed["transports"], {"/p/a": transports[boards[0]],
                                                        "/p/b": transports[boards[1]]})
                self.assertTrue(before <= passed["started"] <= time.time())
                self.assertIsInstance(passed["record"], run.NoticeRecord)
                self.assertEqual(passed["record"].path, run.notices_path())

    async def test_a_project_dir_served_by_two_boards_gets_its_first_boards_transport(self):
        boards = ["/p/a/QUESTIONS.md", "/p/b/QUESTIONS.md", "/p/a/../a/QUESTIONS.md", "/p/a/QUESTIONS.md"]
        made, passed, tasks = [], {}, []

        async def start_board(b):
            made.append(object())
            return made[-1]

        def requests(b, got, **sweep):
            passed.update(sweep)
            return asyncio.sleep(0)

        async def boot(b):
            return set()
        with mock.patch.multiple(run, write_alive=lambda b: None, start_boot_drives=boot,
                                 request_loop=requests):
            await run.start_up(boards, lambda: asyncio.sleep(0), start_board, tasks)
        await asyncio.gather(*tasks)
        self.assertEqual(len(made), 4)
        self.assertEqual(passed["transports"], {"/p/a": made[0], "/p/b": made[1], "/p/a/../a": made[2]})


@unittest.skipIf(discord is None, "discord.py not installed")
class RequestLoopTest(unittest.IsolatedAsyncioTestCase):
    def __init__(self, methodName="runTest"):
        super().__init__(methodName)
        body = getattr(self, methodName)
        if inspect.iscoroutinefunction(body):
            # Bound, so the loader resolving a dotted Class.method name accepts the instance.
            setattr(self, methodName, types.MethodType(self.quiescent(body), self))

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.mkdir(os.path.join(self.dir, "state"))
        subprocess.run(["git", "init", "-q", os.path.join(self.dir, "state")], check=True)
        env = mock.patch.dict(os.environ, XDG_STATE_HOME=os.path.join(self.dir, "xdg"))
        env.start()
        self.addCleanup(env.stop)
        stub = scripts_dir(self.dir, f'import sys, time\ntime.sleep(0.3)\nopen({os.path.join(self.dir, "called")!r}, "a").write(" ".join(sys.argv[1:]) + "\\n")\n')
        self.saved = run.SCRIPTS_DIR, run.STATE_DIR
        run.SCRIPTS_DIR, run.STATE_DIR = stub, self.dir
        self.starts, self.sweeps, self.alive_fails, self.fail_start = [], 0, False, set()
        self.real_start, self.real_alive = run.start_drive, run.write_alive
        patch = mock.patch.multiple(run, start_drive=self.start_drive, write_alive=self.write_alive)
        patch.start()
        self.addCleanup(patch.stop)
        self.loop, self.procs = None, []
        real_exec = asyncio.create_subprocess_exec

        async def spawn(*args, **kwargs):
            proc = await real_exec(*args, **kwargs)
            self.procs.append(proc)
            return proc
        spawn_patch = mock.patch.object(asyncio, "create_subprocess_exec", spawn)
        spawn_patch.start()
        self.addCleanup(spawn_patch.stop)

    def quiescent(self, body):
        """Wraps an async test body so the loop is stopped and every spawned drive has exited in the
        body's own event-loop run; a later turn would sweep again and spawn more."""
        @functools.wraps(body)
        async def wrapped(_self, *args, **kwargs):
            try:
                return await body(*args, **kwargs)
            finally:
                await self.stop_loop()
                await asyncio.wait_for(asyncio.gather(*(p.wait() for p in self.procs)), 10)
        return wrapped

    async def asyncTearDown(self):
        running = [p.pid for p in self.procs if p.returncode is None]
        self.assertEqual(running, [], "a spawned drive is still running")
        self.assertIsNone(self.loop, "the request loop outlived the test body")
        sweeps = self.sweeps
        await asyncio.sleep(0.05)
        self.assertEqual(self.sweeps, sweeps, "the loop swept after the body")

    def tearDown(self):
        run.SCRIPTS_DIR, run.STATE_DIR = self.saved
        shutil.rmtree(self.dir)

    def write_alive(self, boards):
        self.sweeps += 1
        if self.alive_fails:
            raise OSError("state dir full")
        self.real_alive(boards)

    async def start_drive(self, project, why, *flags):
        still_there = os.path.lexists(intake.drive_request_path(project))
        self.starts.append((project, why, flags, still_there))
        if project in self.fail_start:
            raise OSError("no bash")
        await self.real_start(project, why, *flags)

    def board(self, name, opted_in=True):
        project = os.path.join(self.dir, "state", "projects", name)
        os.makedirs(project)
        with open(os.path.join(project, "PROJECT.md"), "w") as f:
            f.write(f"driveOnAnswer: {'true' if opted_in else 'false'}\n")
        return os.path.join(project, "QUESTIONS.md")

    def request(self, board, content="at=2026-11-18T17:02:11-0800\nsource=Discord\n"):
        path = intake.drive_request_path(os.path.dirname(board))
        with open(path, "w" if isinstance(content, str) else "wb") as f:
            f.write(content)
        return path

    def started(self):
        return [s[0] for s in self.starts]

    async def run_loop(self, boards, booted=(), sweeps=1):
        await self.stop_loop()
        self.sweeps = 0
        self.loop = asyncio.create_task(run.request_loop(boards, set(booted), interval=0.01))
        await self.after(sweeps)

    async def after(self, sweeps):
        """Waits until the loop has finished that many sweeps: the next one has begun."""
        for _ in range(500):
            if self.sweeps > sweeps:
                return
            await asyncio.sleep(0.01)
        self.fail(f"request_loop began {self.sweeps} sweeps; waited for {sweeps + 1}")

    async def stop_loop(self):
        if self.loop:
            self.loop.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):  # after() reports a dead loop
                await self.loop
            self.loop = None

    async def test_a_request_is_removed_then_started_once(self):
        for opted_in in (True, False):
            with self.subTest(driveOnAnswer=opted_in):
                b = self.board(f"p-{opted_in}", opted_in)
                path = self.request(b)
                self.starts.clear()
                with self.assertNoLogs("code-factory-bot", "ERROR"):
                    await self.run_loop([b], sweeps=3)
                self.assertFalse(os.path.lexists(path))
                self.assertEqual(self.starts, [(os.path.dirname(b), "drive request via Discord",
                                                ("--from-answer",), False)])

    async def test_booted_covers_a_request_on_the_first_sweep_only(self):
        a = self.board("a")
        self.request(a)
        await self.run_loop([a], booted={os.path.dirname(a)})
        self.assertEqual(self.starts, [])
        self.request(a)
        await self.after(self.sweeps + 1)
        self.assertEqual(self.started(), [os.path.dirname(a)])

    async def test_an_unserved_request_is_left_alone(self):
        a, other = self.board("a"), self.board("other")
        path = self.request(other)
        await self.run_loop([a], sweeps=2)
        self.assertEqual(self.starts, [])
        self.assertTrue(os.path.isfile(path))

    def unblock_after(self, fifo, seconds):
        """Opens and closes the fifo's write end later, so a reader blocked on it gets EOF instead of
        hanging the test; with no reader the open fails and nothing happens."""
        def unblock():
            with contextlib.suppress(OSError):
                os.close(os.open(fifo, os.O_WRONLY | os.O_NONBLOCK))
        timer = threading.Timer(seconds, unblock)
        timer.start()
        self.addCleanup(timer.cancel)

    async def test_one_failing_project_does_not_stop_the_next(self):
        for case in ("request path is a directory", "request path is a fifo", "start_drive raises"):
            with self.subTest(case):
                n = len(case)
                bad, good = self.board(f"bad-{n}"), self.board(f"good-{n}")
                bad_path = intake.drive_request_path(os.path.dirname(bad))
                if case == "request path is a directory":
                    os.mkdir(bad_path)
                elif case == "request path is a fifo":
                    os.mkfifo(bad_path)
                    self.unblock_after(bad_path, 2)
                else:
                    self.request(bad)
                    self.fail_start.add(os.path.dirname(bad))
                self.request(good)
                self.starts.clear()
                with self.assertLogs("code-factory-bot", "ERROR"):
                    await self.run_loop([bad, good], sweeps=3)
                bad_starts = 1 if case == "start_drive raises" else 0
                if bad_starts:
                    self.assertFalse(os.path.lexists(bad_path))
                self.assertEqual(self.started(), [os.path.dirname(bad)] * bad_starts + [os.path.dirname(good)])

    async def test_a_write_alive_failure_still_takes_every_request(self):
        a, b = self.board("a"), self.board("b")
        self.request(a)
        self.request(b)
        self.alive_fails = True
        with self.assertLogs("code-factory-bot", "ERROR"):
            await self.run_loop([a, b], sweeps=2)
        self.assertEqual(self.started(), [os.path.dirname(a), os.path.dirname(b)])

    async def test_unparseable_content_starts_with_source_unknown(self):
        for i, content in enumerate([b"\xff\xfe\x00", "garbage without fields\n", "source=\n"]):
            with self.subTest(content=content):
                b = self.board(f"u{i}")
                self.request(b, content)
                self.starts.clear()
                await self.run_loop([b])
                self.assertEqual([s[:2] for s in self.starts],
                                 [(os.path.dirname(b), "drive request via unknown")])

    async def test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one(self):
        # request content, flags the drive starts with
        for i, (content, flags) in enumerate([
            ("at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=yes\n", ("--from-answer", "--lean")),
            ("at=2026-11-18T17:02:11-0800\nsource=drive-loop\n", ("--from-answer",)),
            ("at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=no\n", ("--from-answer",)),
            ("garbage lean yes\n", ("--from-answer",)),
            (b"\xff\xfelean=yes\x00", ("--from-answer",)),
        ]):
            with self.subTest(content=content):
                b = self.board(f"lean{i}")
                self.request(b, content)
                self.starts.clear()
                await self.run_loop([b])
                self.assertEqual([s[:3] for s in self.starts],
                                 [(os.path.dirname(b), "drive request via drive-loop" if i < 3 else
                                   "drive request via unknown", flags)])

    async def test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept(self):
        b = self.board("landing")
        project = os.path.dirname(b)
        lean = "at=2026-11-18T17:02:11-0800\nsource=drive-loop\nlean=yes\n"
        full = "at=2026-11-18T17:03:00-0800\nsource=Discord\n"
        path = self.request(b, lean)
        name = os.path.basename(path)

        def requests():
            return sorted(n for n in os.listdir(os.path.dirname(path)) if n.startswith(name))
        with open(path) as f:
            self.assertEqual(f.read(), lean)
        self.assertEqual(requests(), [name])
        real_open = open

        class LandAfterRead:
            def __init__(self, f):
                self.f = f

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return self.f.__exit__(*exc)

            def read(self):
                text = self.f.read()
                with real_open(path + ".landing", "w") as g:
                    g.write(full)
                os.replace(path + ".landing", path)
                return text

        def open_landing(file, *args, **kwargs):
            f = real_open(file, *args, **kwargs)
            return LandAfterRead(f) if str(file).startswith(path) else f
        with mock.patch("builtins.open", open_landing):
            await run.take_request(project, covered=False)
        self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean")])
        self.assertEqual(requests(), [name])
        with open(path) as f:
            self.assertEqual(f.read(), full)
        await run.take_request(project, covered=False)
        self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean"), ("--from-answer",)])
        self.assertEqual(requests(), [])

    async def test_a_request_that_vanishes_before_the_remove_starts_nothing(self):
        a = self.board("a")
        self.request(a)
        with mock.patch.object(run.os, "remove", side_effect=FileNotFoundError), \
                self.assertNoLogs("code-factory-bot", "ERROR"):
            await self.run_loop([a], sweeps=2)
        self.assertEqual(self.starts, [])

    async def test_duplicate_and_symlinked_boards_are_served_once(self):
        a = self.board("a")
        link = os.path.join(self.dir, "link")
        os.symlink(os.path.dirname(a), link)
        via_link = os.path.join(link, "QUESTIONS.md")
        rows = [("duplicate and symlinked boards", [a, a, via_link], os.path.dirname(a)),
                ("symlinked board only", [via_link], link)]
        for case, boards, project in rows:
            with self.subTest(case):
                self.request(a)
                self.starts.clear()
                await self.run_loop(boards, sweeps=2)
                self.assertEqual(self.started(), [project])
                with open(intake.alive_path()) as f:
                    self.assertEqual(f.read(), os.path.realpath(os.path.dirname(a)) + "\n")

    def lock(self, *args, holder):
        """Runs lock.py in the test's state dir as holder (an owner env)."""
        env = {k: v for k, v in os.environ.items()
               if k not in ("CODE_FACTORY_LOCK_OWNER", "CLAUDE_CODE_SESSION_ID", "CODE_FACTORY_DRIVE_PASS")}
        done = subprocess.run([sys.executable, LOCK, *args], env={**env, **holder}, capture_output=True,
                              text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    @staticmethod
    def yield_path(project):
        return intake.drive_request_path(project).removesuffix(".request") + ".yield"

    def unblock(self, project, how, holder):
        if how == "release":
            self.lock("release", project, holder=holder)
        elif how == "lapse":
            path = os.path.join(intake.state_dir(), os.path.basename(
                intake.drive_request_path(project)).replace("drive-", "manager-").replace(".request", ".json"))
            with open(path) as f:
                record = json.load(f)
            record["renewedEpoch"] = 0
            with open(path, "w") as f:
                json.dump(record, f)
        else:
            os.remove(self.yield_path(project))

    async def test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock(self):
        # name, manager lock holder (None: free), live yield request, what ends the wait (None: no wait)
        for name, holder, waiting, how in [
            ("interactive holder that releases", INTERACTIVE, False, "release"),
            ("interactive holder whose lease lapses", INTERACTIVE, False, "lapse"),
            ("yield request with the lock free", None, True, "yield ends"),
            ("yield request with a drive-loop holder", LOOP_HOLDER, True, "yield ends"),
            ("drive-loop holder without a yield request", LOOP_HOLDER, False, None),
        ]:
            with self.subTest(name):
                b = self.board(name.replace(" ", "-"))
                project = os.path.dirname(b)
                if holder:
                    self.lock("acquire", project, "retro", holder=holder)
                if waiting:
                    open(self.yield_path(project), "w").close()
                path = self.request(b)
                self.starts.clear()
                with self.assertNoLogs("code-factory-bot", "WARNING"):
                    await self.run_loop([b], sweeps=3)
                    if how:
                        self.assertEqual(self.starts, [])
                        self.assertTrue(os.path.isfile(path))
                        self.unblock(project, how, holder)
                        await self.after(self.sweeps + 2)
                self.assertEqual(self.started(), [project])
                self.assertFalse(os.path.lexists(path))

    async def test_a_failed_lock_read_does_not_hold_the_request_back(self):
        # name, lock.py status stdout and exit, lock.py yield-requested exit, the warning logged
        status_failed, yield_failed = "lock.py status failed for ", "lock.py yield-requested failed for "
        for name, out, status_rc, yield_rc, logged in [
            ("status exits 1", "", 1, 3, status_failed),
            ("status prints a line that is not JSON", "HELD interactive\n", 0, 3, status_failed),
            ("status prints JSON that is not a lock record", "[1]\n", 0, 3, status_failed),
            ("yield-requested exits 2", "", 0, 2, yield_failed),
        ]:
            with self.subTest(name):
                stub = os.path.join(self.dir, "lock-stub")
                shutil.rmtree(stub, ignore_errors=True)
                os.makedirs(stub)
                shutil.copy(os.path.join(run.SCRIPTS_DIR, "drive-loop.py"), stub)
                with open(os.path.join(stub, "lock.py"), "w") as f:
                    f.write(f'import sys\ncmd = sys.argv[1:2]\nif cmd == ["status"]:\n'
                            f'    sys.stdout.write({out!r})\n    sys.exit({status_rc})\n'
                            f'if cmd == ["yield-requested"]:\n    sys.exit({yield_rc})\nsys.exit(99)\n')
                b = self.board(f"f{status_rc}{yield_rc}{len(out)}")
                path = self.request(b)
                self.starts.clear()
                with mock.patch.object(run, "SCRIPTS_DIR", stub), \
                        self.assertLogs("code-factory-bot", "WARNING") as logs:
                    await self.run_loop([b], sweeps=2)
                    await self.stop_loop()
                self.assertTrue(any(logged in line for line in logs.output), logs.output)
                self.assertEqual(self.started(), [os.path.dirname(b)])
                self.assertFalse(os.path.lexists(path))

    async def test_the_drive_resumes_once_the_interactive_holder_releases(self):
        """The bot half of the bot-to-loop chain, joined to the loop half (DeferredDriveTest in
        tests/acceptance/test_drive_loop.py) at the request path: the stub start stands in for the
        loop's exit at a held interactive lock, which leaves the request at that path again."""
        b = self.board("chain")
        project = os.path.dirname(b)
        path = self.request(b)
        starts = []

        async def loop_meets_the_holder(project, why, *flags):
            starts.append(project)
            if len(starts) == 1:
                self.lock("acquire", project, "retro", holder=INTERACTIVE)
                self.request(b, "at=2026-11-18T17:02:11-0800\nsource=drive-loop\n")
        with mock.patch.object(run, "start_drive", loop_meets_the_holder):
            await self.run_loop([b], sweeps=4)
            self.assertEqual(starts, [project])
            self.assertTrue(os.path.isfile(path))
            self.lock("release", project, holder=INTERACTIVE)
            await self.after(self.sweeps + 2)
            await self.stop_loop()
        self.assertEqual(starts, [project, project])
        self.assertFalse(os.path.lexists(path))

    @staticmethod
    def dead_pid():
        proc = subprocess.Popen(["true"])
        proc.wait()
        return proc.pid

    def running(self):
        """The pid of a live process, killed at cleanup."""
        proc = subprocess.Popen(["sleep", "60"])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc.pid

    @staticmethod
    def identities(fakes):
        """Patches run.start_identity to return fakes[pid] for each pid fakes holds, the real
        identity for any other."""
        real = run.start_identity

        def fake(pid, source=None):
            return fakes[pid] if pid in fakes else real(pid, source)
        return mock.patch.object(run, "start_identity", fake)

    def leftover(self, board, pid, content=FULL_REQUEST, identity=None):
        """Writes a taken file of the board's drive request, as a bot of that pid, and of that start
        identity when one is given, leaves it."""
        taker = pid if identity is None else f"{pid}.{identity}"
        path = f"{intake.drive_request_path(os.path.dirname(board))}.{taker}.taken"
        if content is None:
            os.mkdir(path)
        else:
            with open(path, "w") as f:
                f.write(content)
        return path

    @staticmethod
    def contents(path):
        """The text of the file at path, or None when there is none."""
        try:
            with open(path) as f:
                return f.read()
        except FileNotFoundError:
            return None

    @staticmethod
    def request_files(board):
        """The board's drive request and every taken file of it."""
        path = intake.drive_request_path(os.path.dirname(board))
        return sorted(n for n in os.listdir(os.path.dirname(path)) if n.startswith(os.path.basename(path)))

    def other_bot(self, project, mode):
        """Runs take_request for the project in a separate process, as a second bot would; its
        starts go to a file, returned as one line of flags each. Mode die exits at the first open of a
        taken file, as a bot killed mid-take."""
        called = os.path.join(self.dir, "other-called")
        script = (
            "import asyncio, os, sys\n"
            f"sys.path.insert(0, {os.path.dirname(os.path.abspath(run.__file__))!r})\n"
            "import run\n"
            "async def start(project, why, *flags):\n"
            f"    with open({called!r}, 'a') as f:\n"
            "        f.write(' '.join(flags) + '\\n')\n"
            "run.start_drive = start\n"
            "def dying(file, *args, **kwargs):\n"
            "    if str(file).endswith('.taken'):\n"
            "        os._exit(9)\n"
            "    return open(file, *args, **kwargs)\n"
            f"if {mode!r} == 'die':\n"
            "    run.open = dying\n"
            f"asyncio.run(run.take_request({project!r}, False))\n")
        done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 9 if mode == "die" else 0, done.stderr)
        if not os.path.exists(called):
            return []
        with open(called) as f:
            return f.read().splitlines()

    async def test_a_leftover_of_a_dead_bot_starts_its_drive_once(self):
        for content, flags in [(FULL_REQUEST, ("--from-answer",)), (LEAN_REQUEST, ("--from-answer", "--lean"))]:
            with self.subTest(flags=flags):
                b = self.board(f"dead{len(flags)}")
                self.leftover(b, self.dead_pid(), content)
                self.starts.clear()
                await self.run_loop([b], sweeps=3)
                self.assertEqual([s[:3] for s in self.starts],
                                 [(os.path.dirname(b), f"drive request via {run.request_source(content)}",
                                   flags)])
                self.assertEqual(self.request_files(b), [])

    async def test_a_leftover_of_a_running_process_is_left_alone(self):
        real_kill = os.kill
        for case in ("this test process", "a pid the bot cannot signal"):
            with self.subTest(case):
                b = self.board(case.replace(" ", "-"))
                pid = os.getpid() if case == "this test process" else self.dead_pid()

                def kill(target, sig):
                    if target == pid and case != "this test process":
                        raise PermissionError(1, "Operation not permitted")
                    return real_kill(target, sig)
                path = self.leftover(b, pid)
                self.starts.clear()
                with mock.patch.object(run.os, "kill", kill):
                    await self.run_loop([b], sweeps=2)
                    await self.stop_loop()
                self.assertEqual(self.contents(path), FULL_REQUEST)
                self.assertEqual(self.starts, [])

    async def test_a_leftover_and_a_newer_request_start_one_full_drive(self):
        for left, newer in [(LEAN_REQUEST, FULL_REQUEST), (FULL_REQUEST, LEAN_REQUEST)]:
            with self.subTest(leftover_lean=left == LEAN_REQUEST):
                b = self.board(f"both-{left == LEAN_REQUEST}")
                self.leftover(b, self.dead_pid(), left)
                self.request(b, newer)
                self.starts.clear()
                await self.run_loop([b], sweeps=3)
                self.assertEqual([s[1:3] for s in self.starts], [("drive request via Discord", ("--from-answer",))])
                self.assertEqual(self.request_files(b), [])

    async def test_a_waiting_leftover_survives_until_the_hold_ends(self):
        for how in ("release", "yield ends"):
            with self.subTest(how):
                b = self.board(how.replace(" ", "-"))
                project = os.path.dirname(b)
                if how == "release":
                    self.lock("acquire", project, "retro", holder=INTERACTIVE)
                else:
                    open(self.yield_path(project), "w").close()
                path = self.leftover(b, self.dead_pid())
                self.starts.clear()
                await self.run_loop([b], sweeps=3)
                self.assertEqual(self.starts, [])
                self.assertIn(FULL_REQUEST, [self.contents(path),
                                             self.contents(intake.drive_request_path(project))])
                self.unblock(project, how, INTERACTIVE)
                await self.after(self.sweeps + 2)
                self.assertEqual(self.started(), [project])
                self.assertEqual(self.request_files(b), [])

    async def test_a_taken_file_not_named_for_a_pid_is_skipped(self):
        for pid in ("abc", "99999999999999999999"):
            with self.subTest(pid=pid):
                a, other = self.board(f"bad-{len(pid)}"), self.board(f"other-{len(pid)}")
                path = self.leftover(a, pid)
                self.request(a)
                self.request(other)
                self.starts.clear()
                with self.assertLogs("code-factory-bot", "WARNING"):
                    await self.run_loop([a, other], sweeps=2)
                    await self.stop_loop()
                self.assertEqual(self.started(), [os.path.dirname(a), os.path.dirname(other)])
                self.assertEqual(self.contents(path), FULL_REQUEST)

    async def test_an_unserved_projects_leftover_is_left_in_place(self):
        a, other = self.board("a"), self.board("other")
        path = self.leftover(other, self.dead_pid())
        await self.run_loop([a], sweeps=2)
        self.assertEqual(self.contents(path), FULL_REQUEST)

    async def test_an_unreadable_leftover_is_logged_and_the_sweep_goes_on(self):
        for case in ("a directory", "a file without read permission"):
            with self.subTest(case):
                bad, good = self.board(f"bad-{len(case)}"), self.board(f"good-{len(case)}")
                path = self.leftover(bad, self.dead_pid(), None if case == "a directory" else FULL_REQUEST)
                if case != "a directory":
                    os.chmod(path, 0)
                self.request(bad)
                self.request(good)
                self.starts.clear()
                with self.assertLogs("code-factory-bot", "ERROR"):
                    await self.run_loop([bad, good], sweeps=2)
                    await self.stop_loop()
                self.assertEqual(self.started(), [os.path.dirname(bad), os.path.dirname(good)])
                self.assertTrue(os.path.lexists(path))

    async def test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken(self):
        b = self.board("unreadable-request")
        self.leftover(b, self.dead_pid(), LEAN_REQUEST)
        path = self.request(b)
        os.chmod(path, 0)
        self.starts.clear()
        await self.run_loop([b], sweeps=2)
        await self.stop_loop()
        self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean")])
        self.assertEqual(self.request_files(b), [os.path.basename(path)])

    async def test_concurrent_recoveries_of_one_leftover_start_one_drive(self):
        b = self.board("race")
        project = os.path.dirname(b)
        self.leftover(b, self.dead_pid())
        other_starts = []
        real_open = open

        def open_racing(file, *args, **kwargs):
            f = real_open(file, *args, **kwargs)
            if str(file).endswith(".taken") and not other_starts:
                other_starts.append(self.other_bot(project, "take"))
            return f
        with mock.patch.object(run, "open", open_racing, create=True):
            await run.take_request(project, covered=False)
        self.assertEqual(len(other_starts), 1, "the second bot never ran mid-take")
        self.assertEqual(len(self.starts) + len(other_starts[0]), 1)
        self.assertEqual(self.request_files(b), [])

    async def test_a_bot_killed_mid_recovery_leaves_a_leftover_a_later_sweep_takes(self):
        b = self.board("killed")
        project = os.path.dirname(b)
        first = self.leftover(b, self.dead_pid(), LEAN_REQUEST)
        self.other_bot(project, "die")
        files = self.request_files(b)
        self.assertEqual(len(files), 1)
        self.assertNotEqual(files[0], os.path.basename(first))
        await self.run_loop([b], sweeps=2)
        self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean")])
        self.assertEqual(self.request_files(b), [])

    async def test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone(self):
        b = self.board("reused")
        pid = self.running()
        same, other = run.start_identity(pid), run.start_identity(os.getpid())
        self.assertNotIn(None, (same, other))
        self.assertNotEqual(same, other)
        self.leftover(b, pid, LEAN_REQUEST, identity=other)
        kept = self.leftover(b, pid, LEAN_REQUEST, identity=same)
        await self.run_loop([b], sweeps=3)
        await self.stop_loop()
        self.assertEqual([s[1:3] for s in self.starts], [("drive request via drive-loop", ("--from-answer", "--lean"))])
        self.assertEqual(self.request_files(b), [os.path.basename(kept)])

    async def test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover(self):
        b = self.board("unreadable-identity")
        unreadable, reused = self.running(), self.running()
        kept = [self.leftover(b, unreadable, LEAN_REQUEST, identity="aaaa"),
                self.leftover(b, unreadable, LEAN_REQUEST)]
        self.leftover(b, reused, LEAN_REQUEST, identity="bbbb")
        with self.identities({unreadable: None, reused: "cccc"}):
            await self.run_loop([b], sweeps=3)
            await self.stop_loop()
        self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean")])
        self.assertEqual(self.request_files(b), sorted(os.path.basename(k) for k in kept))

    async def test_a_take_is_named_for_the_takers_identity_or_its_pid_alone_when_unreadable(self):
        for readable in (True, False):
            with self.subTest(readable=readable):
                b = self.board(f"own-{readable}")
                project = os.path.dirname(b)
                path = self.request(b)
                own = run.start_identity(os.getpid())
                self.assertIsNotNone(own)
                names, other_starts = [], []
                real_open = open

                def open_watching(file, *args, **kwargs):
                    if str(file).endswith(".taken"):
                        names.append(os.path.basename(file))
                        other_starts.append(self.other_bot(project, "take"))
                    return real_open(file, *args, **kwargs)
                self.starts.clear()
                with self.identities({} if readable else {os.getpid(): None}), \
                        mock.patch.object(run, "open", open_watching, create=True):
                    await run.take_request(project, covered=False)
                taker = f"{os.getpid()}.{own}" if readable else f"{os.getpid()}"
                self.assertEqual(names, [f"{os.path.basename(path)}.{taker}.taken"])
                self.assertEqual(other_starts, [[]])
                self.assertEqual(len(self.starts), 1)
                self.assertEqual(self.request_files(b), [])

    async def test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered(self):
        for identity in ("a.b", ""):
            with self.subTest(identity=identity):
                bad, good = self.board(f"bad-{len(identity)}"), self.board(f"good-{len(identity)}")
                path = self.leftover(bad, self.dead_pid(), identity=identity)
                self.leftover(good, self.dead_pid(), LEAN_REQUEST, identity="abc123")
                self.starts.clear()
                with self.assertLogs("code-factory-bot", "WARNING") as logs:
                    await self.run_loop([bad, good], sweeps=2)
                    await self.stop_loop()
                self.assertIn(os.path.basename(path), "\n".join(logs.output))
                self.assertEqual(self.contents(path), FULL_REQUEST)
                self.assertEqual([s[:3] for s in self.starts],
                                 [(os.path.dirname(good), "drive request via drive-loop", ("--from-answer", "--lean"))])

    async def test_a_recoverers_own_claim_is_recovered_once_its_pid_is_reused_and_left_alone_while_it_runs(self):
        real_kill = os.kill
        for reused in (True, False):
            with self.subTest(reused=reused):
                b = self.board(f"claim-{reused}")
                project = os.path.dirname(b)
                self.leftover(b, self.dead_pid(), LEAN_REQUEST)
                self.other_bot(project, "die")
                files = self.request_files(b)
                self.assertEqual(len(files), 1)
                taker = files[0][len(os.path.basename(intake.drive_request_path(project))) + 1:-len(".taken")]
                parts = taker.split(".")
                self.assertEqual(len(parts), 2, files)
                pid = int(parts[0])

                def kill(target, sig):
                    return None if target == pid else real_kill(target, sig)
                self.starts.clear()
                with mock.patch.object(run.os, "kill", kill), \
                        self.identities({pid: "ffff" if reused else parts[1]}):
                    await self.run_loop([b], sweeps=2)
                    await self.stop_loop()
                if reused:
                    self.assertEqual([s[2] for s in self.starts], [("--from-answer", "--lean")])
                    self.assertEqual(self.request_files(b), [])
                else:
                    self.assertEqual(self.starts, [])

    def test_a_method_runs_by_dotted_name(self):
        done = subprocess.run(
            [sys.executable, "-m", "unittest", "test_discord.RequestLoopTest.test_an_unserved_request_is_left_alone"],
            cwd=os.path.dirname(os.path.abspath(__file__)), capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_write_alive_lists_resolved_dirs_atomically_and_control_sees_them(self):
        a, b = self.board("a"), self.board("b")
        shutil.copy(GRAPH_TEMPLATE, os.path.join(os.path.dirname(a), "TASK-GRAPH.md"))
        link = os.path.join(self.dir, "link")
        os.symlink(os.path.dirname(a), link)
        state = os.path.join(self.dir, "xdg", "code-factory")
        self.assertEqual(intake.alive_path(), os.path.join(state, "bot.alive"))
        with open(intake.alive_path(), "w") as f:
            f.write("/stale/project\n")
        self.real_alive([os.path.join(link, "QUESTIONS.md"), b, b])
        self.assertEqual(os.listdir(state), ["bot.alive"])
        with open(intake.alive_path()) as f:
            self.assertEqual(f.read().splitlines(),
                             [os.path.realpath(os.path.dirname(a)), os.path.realpath(os.path.dirname(b))])
        done = subprocess.run([sys.executable, CONTROL, link, "drive"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.real_alive([os.path.join(link, "QUESTIONS.md"), a, b])
        with open(intake.alive_path()) as f:
            self.assertEqual(f.read().splitlines(),
                             [os.path.realpath(os.path.dirname(a)), os.path.realpath(os.path.dirname(b))])


if __name__ == "__main__":
    unittest.main()

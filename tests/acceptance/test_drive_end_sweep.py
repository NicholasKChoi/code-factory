"""bot/run.py request_loop posts a drive's end to the owner once, and records what it posted.

The bot runs in a subprocess with a stand-in for the discord package and bot/fake.py's FakeTransport,
against fixture drive logs, the real scripts/drive-end.py, lock.py, and a stub drive-loop.py.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

BOT = os.path.join(PLUGIN_ROOT, "bot")
TEXT_MAX = 1900
MENTION = "<@owner> "

# argv: a config JSON path. Runs request_loop for config["sweeps"] sweeps and writes the messages each
# project's transport sent, the record at the start of each sweep, and the post attempts to config["out"].
DRIVER = r"""
import asyncio, json, logging, os, sys, threading
from unittest import mock
stub = mock.MagicMock()
sys.modules["discord"] = stub
sys.modules["discord.app_commands"] = stub.app_commands
sys.path.insert(0, os.environ["CF_BOT"])
import run
from fake import FakeTransport
with open(sys.argv[1]) as f:
    cfg = json.load(f)
run.SCRIPTS_DIR = os.path.dirname(cfg["drive"])
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
out = {"messages": {}, "records": {}, "attempts": 0, "summarized": 0, "lock_reads": []}
count = 0


def act(action):
    kind, path = action[0], action[1]
    if kind == "append":
        with open(path, "a") as f:
            f.write("".join(line + "\n" for line in action[2]))
    elif kind == "delete":
        os.remove(path)
    elif kind == "chmod":
        os.chmod(path, action[2])
    elif kind == "lock":
        lock(path, action[2])


def lock(project, verb):
    import subprocess
    done = subprocess.run(run.plugin_cmd("lock", verb, project, *(["drive"] if verb == "acquire" else [])),
                          env=dict(os.environ, CODE_FACTORY_LOCK_OWNER="drive-host-1-2"),
                          capture_output=True, text=True)
    if done.returncode:
        raise SystemExit("lock.py " + verb + " failed: " + done.stderr)


class Transport(FakeTransport):
    async def post_message(self, text):
        out["attempts"] += 1
        if count in cfg.get("fail_post", []):
            raise RuntimeError("injected post failure")
        await super().post_message(text)


transports = {}
for b in cfg["boards"]:
    project = os.path.dirname(b)
    if project not in cfg.get("no_transport", []):
        transports.setdefault(project, Transport())
record = run.NoticeRecord(run.notices_path())
real_summarize = run.drive_end.summarize
gate = threading.Event()
ticks = [0, None]


real_live_locks = run.drive_end.live_locks


def live_locks(project):
    out["lock_reads"].append(count)
    return real_live_locks(project)


run.drive_end.live_locks = live_locks


def summarize(log, board=None, locks=None):
    out["summarized"] += 1
    fail = cfg.get("fail_summarize", {}).get(log)
    if fail and count in fail["sweeps"]:
        error = run.drive_end.DriveEndError if fail["kind"] == "DriveEndError" else KeyError
        raise error("injected")
    if cfg.get("block"):
        ticks[1] = ticks[0]
        out["unblocked"] = gate.wait(5)
    end = real_summarize(log, board, locks)
    for path, qid in cfg.get("drop_after_summarize", []):
        import board as boardlib
        boardlib.update(path, lambda bd: bd.items.remove(bd.get(qid)) if bd.get(qid) else None)
    return end


run.drive_end.summarize = summarize
real_sweep = run.drive_end_sweep


async def sweep(project, *args):
    if project in cfg.get("sweep_raises", []):
        raise RuntimeError("injected sweep failure")
    await real_sweep(project, *args)


run.drive_end_sweep = sweep
if cfg.get("die_on_record_replace"):
    real_replace = os.replace

    def replace(src, dst):
        if str(dst).endswith("drive-notices.json"):
            os._exit(9)
        real_replace(src, dst)
    os.replace = replace
real_alive = run.write_alive


def alive(b):
    global count
    count += 1
    out["records"][str(count)] = json.loads(json.dumps(record.entries))
    if count > cfg["sweeps"]:
        raise asyncio.CancelledError
    for action in cfg.get("actions", {}).get(str(count), []):
        act(action)
    real_alive(b)


run.write_alive = alive


async def ticker():
    while True:
        ticks[0] += 1
        if ticks[1] is not None and ticks[0] - ticks[1] >= 3:
            gate.set()
        await asyncio.sleep(0.005)


async def main():
    tick = asyncio.create_task(ticker())
    try:
        if cfg.get("plain"):
            await run.request_loop(cfg["boards"], set(), interval=0.01)
        else:
            await run.request_loop(cfg["boards"], set(), interval=0.01, transports=transports,
                                   started=cfg["started"], record=record)
    except asyncio.CancelledError:
        pass
    except Exception as e:
        out["crashed"] = repr(e)
    tick.cancel()
    await asyncio.sleep(0.5)
asyncio.run(main())
out["messages"] = {p: t.messages for p, t in transports.items()}
out["sweeps"] = count
with open(cfg["out"], "w") as f:
    json.dump(out, f)
"""

STUB_DRIVE = ('import os, sys\nwith open(os.environ["CF_CALLED"], "a") as f:\n'
              '    f.write(" ".join(sys.argv[1:]) + "\\n")\n')
PASS = "10:01 pass 1: ok changed=yes total=0.1 s"
PASS2 = "10:31 pass 2: ok changed=yes total=0.1 s"
ENDED = ["10:40 total cost: 1.92", "10:40 ended"]


def stopped(why):
    return f"10:30 stopped: {why}"


def pause(until, n=1):
    return f"10:20 pass {n} hit the usage limit; paused until {until}"


def drained(why):
    return f"10:30 pass 2 not run: next.sh pick drained ({why})"


YIELD = "10:30 stopped before pass 2: an interactive session is waiting for the manager lock"
WAIT = "10:25 pass 2 not run: next.sh pick wait (every ticket waits)"


class SweepCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        root = self.s.root
        scripts = os.path.join(root, "scripts")
        os.makedirs(scripts)
        for name in ("lock.py", "plugin.py", "code-repo.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        self.drive = self.write(os.path.join(scripts, "drive-loop.py"), STUB_DRIVE)
        self.called = os.path.join(root, "called")
        self.env = dict(self.s.env, CF_BOT=BOT, CF_CALLED=self.called)
        self.state = os.path.join(root, "state", "code-factory")
        os.makedirs(self.state)
        os.makedirs(os.path.join(root, "projects"))
        self.s.git("init", "-q", os.path.join(root, "projects"))
        self.logs = 0

    @staticmethod
    def write(path, text):
        with open(path, "w") as f:
            f.write(text)
        return path

    def board(self, name, title=None, items=(), mark=1):
        """A project with a board holding items, each (id number, question, fields, answer)."""
        project = os.path.join(self.s.root, "projects", name)
        os.makedirs(os.path.join(project, "reports"))
        text = (f"# {title}: Questions\n\n" if title else "") + f"next: Q{mark + 100}\n\n"
        for n, question, fields, answer in items:
            text += f"## Q{n}: {question}\n" + "".join(f"{k}: {v}\n" for k, v in fields.items())
            text += f"\n### Answer\n{answer}\n\n" if answer else "\n### Answer\n\n"
        return self.write(os.path.join(project, "QUESTIONS.md"), text)

    def log(self, board, lines, age=0, mark=1):
        self.logs += 1
        path = os.path.join(os.path.dirname(board), "reports", "drive-20261201-1000%02d.md" % self.logs)
        self.write(path, "\n".join([f"10:00 board: Q{mark} {board}", *lines]) + "\n")
        then = time.time() - age
        os.utime(path, (then, then))
        return path

    def run_bot(self, boards, sweeps=2, started=None, env=None, expect=0, **cfg):
        out = os.path.join(self.s.root, "out.json")
        if os.path.exists(out):
            os.remove(out)
        conf = os.path.join(self.s.root, "config.json")
        self.write(conf, json.dumps(dict(cfg, boards=boards, sweeps=sweeps, drive=self.drive, out=out,
                                         started=time.time() - 60 if started is None else started)))
        done = subprocess.run([sys.executable, "-I", "-c", DRIVER, conf], env=dict(self.env, **(env or {})),
                              capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, expect, done.stderr)
        if expect:
            return None, done.stderr
        with open(out) as f:
            return json.load(f), done.stderr

    def messages(self, result, board):
        return result["messages"].get(os.path.dirname(board), [])

    def record_file(self, state=None):
        path = os.path.join(state or self.state, "drive-notices.json")
        if not os.path.exists(path):
            return {}
        with open(path) as f:
            return json.load(f)


class FirstSweepTest(SweepCase):
    def test_logs_written_before_the_start_are_recorded_silently_and_a_restart_posts_nothing(self):
        b = self.board("old", "Old", [(3, "Pick one?", {"kind": "decision"}, "")])
        logs = [self.log(b, [PASS, stopped("alpha"), *ENDED], age=300),
                self.log(b, ["10:30 stopped at the 20-pass cap", *ENDED], age=300),
                self.log(b, [PASS, drained("beta"), *ENDED], age=300)]
        # The restart's start time is before the logs' last write, so only the record keeps it quiet.
        for run, started in (("first", time.time()), ("restart", time.time() - 400)):
            with self.subTest(run):
                result, _ = self.run_bot([b], sweeps=1, started=started)
                self.assertEqual(self.messages(result, b), [])
                self.assertEqual(sorted(self.record_file()), sorted(logs))
                self.assertTrue(all(e["ended"] for e in self.record_file().values()))


class PostTest(SweepCase):
    def test_each_end_after_the_start_posts_once_and_only_the_ones_the_owner_needs(self):
        items = [(5, "Which way?", {"kind": "decision", "thread": "305"}, "")]
        rows = [("stop", [PASS, stopped("alpha"), *ENDED], 0, ["drive stopped**: stopped: alpha"]),
                ("interrupted", [PASS, stopped("gamma")], 200, ["drive interrupted**: stopped: gamma"]),
                ("yield with new items", [PASS, YIELD, *ENDED], 0, []),
                ("drain with new items", [PASS, drained("beta"), *ENDED], 0, ["drive ended**: beta"]),
                ("running without a pause", [PASS], 0, [])]
        boards = {}
        for name, lines, age, _ in rows:
            boards[name] = self.board(name.replace(" ", "-"), name, items, mark=5)
            self.log(boards[name], lines, age=age, mark=5)
        result, err = self.run_bot(list(boards.values()), sweeps=3, started=time.time() - 400)
        for name, _, _, expected in rows:
            with self.subTest(name):
                got = self.messages(result, boards[name])
                self.assertEqual(len(got), len(expected), got)
                for text, part in zip(got, expected):
                    self.assertIn(part, text)

    def test_each_pause_posts_once_with_its_own_time_and_a_non_pause_running_log_posts_nothing(self):
        paused, after, other = self.board("paused", "P"), self.board("after", "A"), self.board("other", "O")
        log = self.log(paused, [PASS, pause("12:30")])
        self.log(after, [PASS, pause("09:00"), PASS2, pause("11:15", 2), PASS2])
        grows = self.log(other, [PASS, pause("08:00"), WAIT])
        actions = {"4": [["append", log, [pause("14:45", 2)]], ["append", grows, [pause("08:30", 2), WAIT]]]}
        result, _ = self.run_bot([paused, after, other], sweeps=5, actions=actions)
        self.assertEqual([m.split("\n")[0] for m in self.messages(result, after)],
                         [MENTION + "**A: drive paused**: paused until 11:15 (usage limit)"])
        self.assertEqual([m.split("\n")[0] for m in self.messages(result, paused)],
                         [MENTION + "**P: drive paused**: paused until 12:30 (usage limit)",
                          MENTION + "**P: drive paused**: paused until 14:45 (usage limit)"])
        self.assertEqual(result["records"]["5"].get(grows, {}).get("pauses"), 2)
        self.assertEqual(self.messages(result, other), [])

    def test_an_interrupted_log_that_later_ends_posts_again_only_when_its_end_notifies(self):
        rows = [("stop", stopped("late"), 2), ("yield", YIELD, 1),
                ("drain without new items", drained("x"), 1)]
        boards, logs = {}, {}
        for name, line, _ in rows:
            boards[name] = self.board(name.replace(" ", "-"), name)
            logs[name] = self.log(boards[name], [PASS, line], age=200)
        actions = {"4": [["append", logs[name], ENDED] for name, _, _ in rows]}
        result, _ = self.run_bot(list(boards.values()), sweeps=5, started=time.time() - 400, actions=actions)
        for name, _, posts in rows:
            with self.subTest(name):
                got = self.messages(result, boards[name])
                self.assertEqual(len(got), posts, got)
                self.assertIn("drive interrupted**", got[0])
                if posts == 2:
                    self.assertIn("drive stopped**: stopped: late", got[1])
                self.assertTrue(result["records"]["6"][logs[name]]["ended"])

    def test_another_drives_lock_never_reposts_a_crash_and_a_superseded_log_never_posts_one(self):
        # Each project's lock is held from sweep 2 or 1 and released before sweep 4; an old log
        # without an ended line reads running while it is held and interrupted after.
        rows = [("posted before another drive", 200, False, "2", 1),
                ("superseded and older than the start", 300, True, "1", 0),
                ("superseded and newer than the start", 200, True, "1", 0),
                ("newest at the start", 300, False, "1", 1)]
        boards, logs, actions = {}, {}, {}
        for name, age, newer, held, _ in rows:
            boards[name] = self.board(name.replace(" ", "-"), name)
            logs[name] = self.log(boards[name], [PASS, stopped("gamma")], age=age)
            if newer:
                self.log(boards[name], [PASS])
            project = os.path.dirname(boards[name])
            actions.setdefault(held, []).append(["lock", project, "acquire"])
            actions.setdefault("4", []).append(["lock", project, "release"])
        result, err = self.run_bot(list(boards.values()), sweeps=5, started=time.time() - 250,
                                   actions=actions)
        self.assertNotIn("not read", err)
        self.assertEqual(result["records"]["4"][logs["newest at the start"]],
                         {"ended": False, "interrupted": False, "pauses": 0})
        for name, _, _, _, posts in rows:
            with self.subTest(name):
                got = self.messages(result, boards[name])
                self.assertEqual(len(got), posts, got)
                for text in got:
                    self.assertIn("drive interrupted**: stopped: gamma", text)

    def test_two_projects_ending_in_one_sweep_post_one_message_each_under_their_own_title(self):
        titled, bare = self.board("alpha", "Alpha Project"), self.board("beta")
        for b in (titled, bare):
            self.log(b, [PASS, stopped("done"), *ENDED])
        result, _ = self.run_bot([titled, bare], sweeps=1)
        self.assertEqual([len(self.messages(result, b)) for b in (titled, bare)], [1, 1])
        (a,), (b,) = self.messages(result, titled), self.messages(result, bare)
        self.assertTrue(a.startswith(MENTION + "**Alpha Project: drive stopped**"), a)
        self.assertTrue(b.startswith(MENTION + "**beta: drive stopped**"), b)


class LockReadTest(SweepCase):
    def broken_mutex(self):
        """Makes every lock call that takes the mutex fail: manager.mutex becomes a directory."""
        path = os.path.join(self.state, "manager.mutex")
        if os.path.isfile(path):
            os.remove(path)
        os.makedirs(path)

    def old_logs(self, name, n):
        b = self.board(name, name)
        return b, [self.log(b, [PASS, stopped("gamma")], age=200) for _ in range(n)]

    def test_one_sweep_reads_the_lock_once_for_all_of_a_projects_old_logs_and_again_in_the_next(self):
        b, logs = self.old_logs("crashed", 3)
        other, _ = self.old_logs("other", 2)
        result, _ = self.run_bot([b, other], sweeps=2, started=time.time() - 400)
        self.assertEqual(result["summarized"], 10)
        self.assertEqual(len(result["lock_reads"]), 4)

    def test_a_sweep_where_no_log_needs_the_lock_never_reads_it(self):
        b = self.board("quiet", "quiet")
        self.log(b, [PASS, stopped("x"), *ENDED], age=300)
        self.log(b, [PASS], age=0)
        result, _ = self.run_bot([b], sweeps=2, started=time.time() - 400)
        self.assertEqual(result["summarized"], 3)
        self.assertEqual(result["lock_reads"], [])

    def test_a_lock_released_between_sweeps_is_read_again(self):
        b, _ = self.old_logs("released", 1)
        project = os.path.dirname(b)
        actions = {"1": [["lock", project, "acquire"]], "3": [["lock", project, "release"]]}
        result, _ = self.run_bot([b], sweeps=5, started=time.time() - 400, actions=actions)
        self.assertEqual(len(self.messages(result, b)), 1)
        self.assertEqual((len(result["lock_reads"]), len(set(result["lock_reads"]))), (5, 5))

    def test_a_failed_read_fails_every_log_that_needed_it_and_posts_nothing(self):
        b, logs = self.old_logs("failing", 2)
        self.broken_mutex()
        result, err = self.run_bot([b], sweeps=1, started=time.time() - 400)
        self.assertEqual(len(result["lock_reads"]), 1)
        self.assertEqual(self.messages(result, b), [])
        for path in logs:
            self.assertIn(f"drive log {path} not read", err)
            self.assertNotIn(path, result["records"]["2"])


class FailureTest(SweepCase):
    def test_a_failed_read_posts_nothing_keeps_the_record_and_posts_once_when_it_reads(self):
        kinds = ("DriveEndError", "other")
        boards = {k: self.board(k, k) for k in (*kinds, "recorded")}
        logs = {k: self.log(boards[k], [PASS, stopped(k), *ENDED]) for k in kinds}
        self.log(boards["DriveEndError"], [PASS, stopped("healthy"), *ENDED])
        logs["recorded"] = self.log(boards["recorded"], [PASS])
        fail = {logs[k]: {"kind": k, "sweeps": [1, 2]} for k in kinds}
        fail[logs["recorded"]] = {"kind": "other", "sweeps": [2]}
        actions = {"2": [["append", logs["recorded"], [stopped("recorded"), *ENDED]]]}
        result, err = self.run_bot(list(boards.values()), sweeps=4, fail_summarize=fail, actions=actions)
        self.assertEqual(result["records"]["3"][logs["recorded"]],
                         {"ended": False, "interrupted": False, "pauses": 0})
        self.assertEqual(len(self.messages(result, boards["recorded"])), 1)
        self.assertEqual([m.split("\n")[0] for m in self.messages(result, boards["DriveEndError"])],
                         [MENTION + "**DriveEndError: drive stopped**: stopped: healthy",
                          MENTION + "**DriveEndError: drive stopped**: stopped: DriveEndError"])
        for k in kinds:
            with self.subTest(k):
                self.assertIn(f"drive log {logs[k]} not read", err)
                self.assertNotIn(logs[k], result["records"]["3"])

    def test_a_failed_post_keeps_the_record_and_the_next_sweep_posts_once(self):
        b = self.board("post", "Post")
        log = self.log(b, [PASS, stopped("x"), *ENDED])
        result, err = self.run_bot([b], sweeps=4, fail_post=[1])
        self.assertIn("not posted", err)
        self.assertNotIn(log, result["records"]["2"])
        self.assertEqual(len(self.messages(result, b)), 1)

    def test_a_record_that_cannot_be_written_posts_once_and_logs_the_failure_once(self):
        os.mkdir(os.path.join(self.state, "drive-notices.json"))
        b = self.board("unwritable", "U")
        self.log(b, [PASS, stopped("x"), *ENDED])
        result, err = self.run_bot([b], sweeps=4)
        self.assertEqual(len(self.messages(result, b)), 1)
        self.assertEqual(err.count("drive notice record not written"), 1, err)

    def test_a_deleted_log_loses_its_entry_and_an_unlistable_folder_keeps_its_entries(self):
        a, other, locked, d = (self.board(n, n) for n in ("a", "other", "locked", "d"))
        gone, kept = self.log(a, [PASS, *ENDED], age=300), self.log(a, [PASS, *ENDED], age=300)
        others = self.log(other, [PASS, *ENDED], age=300)
        hidden = self.log(locked, [PASS, *ENDED], age=300)
        d_gone = self.log(d, [PASS, *ENDED], age=300)
        folder = os.path.dirname(hidden)
        self.addCleanup(os.chmod, folder, 0o755)
        actions = {"2": [["delete", gone], ["chmod", folder, 0], ["delete", d_gone]]}
        result, err = self.run_bot([a, other, locked, d], sweeps=2, started=time.time(), actions=actions)
        self.assertIn("drive logs of " + os.path.dirname(folder) + " not listed", err)
        before, after = result["records"]["2"], result["records"]["3"]
        self.assertTrue({gone, kept, others, hidden, d_gone} <= set(before))
        self.assertEqual(set(after), {kept, others, hidden})
        self.assertEqual(result["messages"], {os.path.dirname(x): [] for x in (a, other, locked, d)})

    def test_a_failing_sweep_and_a_project_without_a_transport_still_take_every_request(self):
        boards = [self.board(n, n) for n in ("raises", "bare", "later")]
        for b in boards:
            key = hashlib.sha1(os.path.realpath(os.path.dirname(b)).encode()).hexdigest()[:16]
            self.write(os.path.join(self.state, f"drive-{key}.request"), "source=Discord\n")
        self.log(boards[2], [PASS, stopped("x"), *ENDED])
        result, err = self.run_bot(boards, sweeps=2, sweep_raises=[os.path.dirname(boards[0])],
                                   no_transport=[os.path.dirname(boards[1])])
        self.assertEqual(len(self.messages(result, boards[2])), 1)
        with open(self.called) as f:
            self.assertEqual(sorted(line.split()[-1] for line in f.read().splitlines()),
                             sorted(os.path.dirname(b) for b in boards))
        self.assertEqual(result["sweeps"], 3)
        self.assertIn("drive-end sweep failed for " + os.path.dirname(boards[0]), err)
        self.assertIn("drive-end sweep failed for " + os.path.dirname(boards[1]), err)

    def test_summarize_runs_off_the_event_loop(self):
        b = self.board("slow", "S")
        self.log(b, [PASS, stopped("x"), *ENDED])
        result, _ = self.run_bot([b], sweeps=1, block=True)
        self.assertIs(result["unblocked"], True)

    def test_a_loop_given_only_its_old_arguments_runs_no_sweep(self):
        b = self.board("plain", "Plain")
        self.log(b, [PASS, stopped("x"), *ENDED])
        result, _ = self.run_bot([b], sweeps=2, plain=True)
        self.assertEqual(result["summarized"], 0)


class NoticeTest(SweepCase):
    def test_the_list_holds_new_items_open_first_then_open_handoffs_each_once(self):
        items = [(3, "Run the retro", {"kind": "handoff", "thread": "303"}, ""),
                 (4, "Old answered handoff", {"kind": "handoff", "thread": "304"}, "done"),
                 (5, "Open new", {"kind": "decision", "thread": "305"}, ""),
                 (6, "Answered new", {"kind": "decision", "thread": "306"}, "yes"),
                 (7, "New handoff", {"kind": "handoff", "thread": "307"}, ""),
                 (8, "No thread yet", {"kind": "decision"}, ""),
                 (9, "Deleted before the notice", {"kind": "decision", "thread": "309"}, "")]
        b = self.board("list", "List", items, mark=5)
        self.log(b, [PASS, stopped("x"), *ENDED], mark=5)
        empty = self.board("empty", "Empty", [(2, "Older decision", {"kind": "decision"}, "")], mark=5)
        self.log(empty, [PASS, stopped("x"), *ENDED], mark=5)
        result, _ = self.run_bot([b, empty], sweeps=1, drop_after_summarize=[[b, "Q9"]])
        (text,) = self.messages(result, b)
        url = "https://discord.test/channels/fake/"
        self.assertEqual(text.split("\n")[2:], [
            "Waiting on you:",
            f"- Q5 Open new {url}305",
            f"- Q7 New handoff {url}307",
            "- Q8 No thread yet",
            f"- Q6 Answered new (answered) {url}306",
            f"- Q3 Run the retro {url}303"])
        (bare,) = self.messages(result, empty)
        self.assertEqual(bare, MENTION + "**Empty: drive stopped**: stopped: x\n1 pass, $1.92")

    def test_items_past_the_cap_are_counted_in_a_closing_line(self):
        items = [(n, f"Question number {n} " + "x" * 43, {"kind": "decision", "thread": str(n)}, "")
                 for n in range(10, 70)]
        b = self.board("many", "Many", items, mark=10)
        self.log(b, [PASS, stopped("x"), *ENDED], mark=10)
        result, _ = self.run_bot([b], sweeps=1)
        (text,) = self.messages(result, b)
        self.assertLessEqual(len(text), TEXT_MAX)
        self.assertTrue(text.startswith(MENTION + "**Many: drive stopped**: stopped: x\n1 pass, $1.92\n"))
        listed = [line for line in text.splitlines() if line.startswith("- Q")]
        last = re.fullmatch(r"…and (\d+) more", text.splitlines()[-1])
        self.assertIsNotNone(last, text[-80:])
        self.assertEqual(len(listed) + int(last.group(1)), len(items))

    def test_an_overlong_header_is_cut_to_the_cap_keeping_the_mention(self):
        reason, title = "r" * 3000, "Head" + "T" * 2500
        rows = [("long reason", "Short Title", reason, "**Short Title: drive stopped**: stopped: rrr"),
                ("long title", title, "why", "**HeadTTT")]
        for name, heading, why, start in rows:
            with self.subTest(name):
                b = self.board(name.replace(" ", "-"), heading)
                self.log(b, [PASS, stopped(why), *ENDED])
                result, _ = self.run_bot([b], sweeps=1)
                (text,) = self.messages(result, b)
                self.assertLessEqual(len(text), TEXT_MAX)
                self.assertTrue(text.startswith(MENTION + start), text[:60])
                self.assertGreater(len(text), TEXT_MAX - 5)
                self.assertTrue(text.endswith("…\n1 pass, $1.92"), text[-60:])


class RecordFileTest(SweepCase):
    def test_the_record_lives_in_the_per_user_state_dir_whatever_tmpdir_is(self):
        b = self.board("state", "State")
        self.log(b, [PASS, stopped("x"), *ENDED])
        tmps = [os.path.join(self.s.root, t) for t in ("tmp-a", "tmp-b")]
        posts = []
        for tmp in tmps:
            os.mkdir(tmp)
            result, _ = self.run_bot([b], sweeps=1, env={"TMPDIR": tmp})
            posts.append(len(self.messages(result, b)))
            self.assertEqual(os.listdir(tmp), [])
        self.assertEqual(posts, [1, 0])

    def test_without_xdg_state_home_the_record_is_under_home(self):
        b = self.board("home", "Home")
        self.log(b, [PASS, stopped("x"), *ENDED])
        home = os.path.join(self.s.root, "home")
        os.mkdir(home)
        self.run_bot([b], sweeps=1, env={"XDG_STATE_HOME": "", "HOME": home})
        self.assertTrue(os.path.isfile(os.path.join(home, ".local", "state", "code-factory",
                                                    "drive-notices.json")))

    def test_an_unparseable_record_is_logged_without_a_crash_and_an_interrupted_write_keeps_the_old_file(self):
        path = os.path.join(self.state, "drive-notices.json")
        rows = [("not json", "{not json", "unreadable"),
                ("wrong shape", '{"/x/drive-1.md": {"ended": "yes", "interrupted": false, "pauses": 0}}',
                 "is not a map of log states")]
        for name, text, warning in rows:
            with self.subTest(name):
                self.write(path, text)
                b = self.board(name.replace(" ", "-"), name)
                self.log(b, [PASS, stopped("x"), *ENDED])
                _, err = self.run_bot([b], sweeps=1)
                self.assertIn(warning, err)
        with open(path) as f:
            old = f.read()
        self.log(b, [PASS, stopped("y"), *ENDED])
        self.run_bot([b], sweeps=1, die_on_record_replace=True, expect=9)
        with open(path) as f:
            self.assertEqual(f.read(), old)


if __name__ == "__main__":
    unittest.main()

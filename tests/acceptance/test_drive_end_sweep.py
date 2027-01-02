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
# project's transport sent, the record and the pending digest file at the start of each sweep, and the
# post attempts to config["out"]. With config["digest"] the loop gets a DriveDigest whose clock reads
# config["times"][<sweep> - 1] (the last entry past the list's end); config["journal"] names a file
# each post is appended to as it happens, so posts outlive an os._exit.
DRIVER = r"""
import asyncio, json, logging, os, sys, threading, time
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
out = {"messages": {}, "records": {}, "pending": {}, "posts": [], "flushes": [], "attempts": 0,
       "summarized": 0, "lock_reads": []}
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
    elif kind == "sub":
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(text.replace(action[2], action[3]))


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
        during = cfg.get("add_during_post")
        if during and count == during["sweep"]:
            digest.add(during["log"], during["project"], run.drive_end.End(**during["end"]))
        if count in cfg.get("fail_post", []):
            raise RuntimeError("injected post failure")
        await super().post_message(text)
        out["posts"].append([count, self.mention + text])
        if cfg.get("journal"):
            with open(cfg["journal"], "a") as f:
                f.write(json.dumps(self.mention + text) + "\n")


transports = {}
for b in cfg["boards"]:
    project = os.path.dirname(b)
    if project not in cfg.get("no_transport", []):
        transports.setdefault(project, Transport())
record = run.NoticeRecord(run.notices_path())


def clock():
    times = cfg["times"]
    return times[min(count, len(times)) - 1]


digest = run.DriveDigest(run.digest_path(), clock=clock) if cfg.get("digest") else None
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
real_flush = run.flush_digest


async def flush(*args):
    out["flushes"].append(count)
    await real_flush(*args)


run.flush_digest = flush
if cfg.get("die_on_record_replace"):
    real_replace = os.replace

    def replace(src, dst):
        if str(dst).endswith("drive-notices.json"):
            os._exit(9)
        real_replace(src, dst)
    os.replace = replace
if cfg.get("die_on"):
    real_replace = os.replace
    name, at = cfg["die_on"]

    def replace(src, dst):
        if count >= at and os.path.basename(str(dst)) == name:
            os._exit(9)
        real_replace(src, dst)
    os.replace = replace
real_alive = run.write_alive


def alive(b):
    global count
    count += 1
    out["records"][str(count)] = json.loads(json.dumps(record.entries))
    try:
        with open(run.digest_path()) as f:
            out["pending"][str(count)] = json.load(f)
    except FileNotFoundError:
        out["pending"][str(count)] = None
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
                                   started=cfg["started"], record=None if cfg.get("no_record") else record,
                                   digest=digest)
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

    def pending_file(self):
        with open(os.path.join(self.state, "drive-digest.json")) as f:
            return json.load(f)

    def write_pending(self, data):
        self.write(os.path.join(self.state, "drive-digest.json"), json.dumps(data))

    def journal(self):
        path = os.path.join(self.s.root, "journal.jsonl")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def run_digest(self, boards, times, **cfg):
        """run_bot with a digest, its clock reading times, and the journal of posts."""
        return self.run_bot(boards, digest=True, times=times,
                            journal=os.path.join(self.s.root, "journal.jsonl"), **cfg)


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


T0 = 1_800_000_000
QUIET, HOLD = 900, 3600
URL = "https://discord.test/channels/fake/"
OPEN5 = (5, "Open new", {"kind": "decision", "thread": "305"}, "")


def held(project, reason, new=(), passes=1, cost="-"):
    """A pending-file entry for an ended drive with the given news."""
    return {"project": project, "end": "ended", "cls": "drained", "reason": reason, "passes": passes,
            "cost": cost, "new": list(new), "pauses": 0}


class DigestRestartTest(SweepCase):
    def test_an_urgent_end_stopped_at_its_drop_write_leaves_the_held_entry_for_one_digest_post(self):
        b = self.board("drop", "Drop")
        log = self.log(b, [PASS, pause("12:30")])
        self.run_digest([b], [T0], sweeps=1, die_on=["drive-notices.json", 1], expect=9)
        self.assertEqual(list(self.pending_file()["logs"]), [log])
        with open(log, "a") as f:
            f.write("".join(line + "\n" for line in [stopped("x"), *ENDED]))
        self.run_digest([b], [T0 + 10], sweeps=1, started=time.time() - 60,
                        die_on=["drive-digest.json", 1], expect=9)
        self.assertEqual(self.journal(), [])
        self.run_digest([b], [T0 + 10 + QUIET], sweeps=2, started=time.time() + 1)
        self.assertEqual([p.split("\n")[0] for p in self.journal()],
                         [MENTION + "**Drop: drive paused**: paused until 12:30 (usage limit)"])
        self.assertEqual(self.pending_file()["logs"], {})

    def test_an_urgent_end_stopped_after_its_post_leaves_no_entry_for_a_digest(self):
        b = self.board("posted", "Posted")
        log = self.log(b, [PASS, pause("12:30")])
        actions = {"2": [["append", log, [stopped("x"), *ENDED]]]}
        self.run_digest([b], [T0], sweeps=2, actions=actions, die_on=["drive-notices.json", 2], expect=9)
        self.assertEqual(self.pending_file()["logs"], {})
        stop = MENTION + "**Posted: drive stopped**: stopped: x"
        self.assertEqual([p.split("\n")[0] for p in self.journal()], [stop])
        self.run_digest([b], [T0 + HOLD], sweeps=2, started=time.time() + 1)
        self.assertEqual({p.split("\n")[0] for p in self.journal()}, {stop})

    def test_a_held_end_stopped_at_its_record_write_posts_once_after_the_restart(self):
        b = self.board("held", "Held", [OPEN5], mark=5)
        log = self.log(b, [PASS, drained("beta"), *ENDED], mark=5)
        self.run_digest([b], [T0], sweeps=1, die_on=["drive-notices.json", 1], expect=9)
        self.assertEqual(self.journal(), [])
        self.assertEqual(list(self.pending_file()["logs"]), [log])
        # The log is newer than the restart's start, so the restart holds it again, from T0 + QUIET.
        self.run_digest([b], [T0 + QUIET, T0 + 2 * QUIET], sweeps=3, started=time.time() - 60)
        self.assertEqual([p.split("\n")[0] for p in self.journal()], [MENTION + "**Held: drive ended**: beta"])

    def test_a_restart_flushes_the_stored_digest_by_its_stored_first_and_last(self):
        b = self.board("stored", "Stored")
        gone = os.path.join(os.path.dirname(b), "reports", "drive-20261130-100000.md")
        rows = [("quiet not yet", T0, T0 + 100, T0 + 100 + QUIET - 1, 0),
                ("quiet", T0, T0 + 100, T0 + 100 + QUIET, 1),
                ("hold not yet", T0, T0 + 3000, T0 + HOLD - 1, 0),
                ("hold", T0, T0 + 3000, T0 + HOLD, 1)]
        for name, first, last, now, posts in rows:
            with self.subTest(name):
                self.write_pending({"first": first, "last": last,
                                    "logs": {gone: held(os.path.dirname(b), "held", passes=2, cost="0.50")}})
                result, _ = self.run_digest([b], [now], sweeps=1)
                self.assertEqual(self.messages(result, b),
                                 [MENTION + "**Stored: drive ended**: held\n2 passes, $0.50"][:posts])


class DigestPathTest(SweepCase):
    def test_a_failed_urgent_post_drops_the_entry_keeps_the_record_and_posts_once_next_sweep(self):
        b = self.board("urgent", "Urgent")
        log = self.log(b, [PASS, pause("12:30")])
        actions = {"2": [["append", log, [stopped("x"), *ENDED]]]}
        result, err = self.run_digest([b], [T0, T0 + 10, T0 + HOLD], sweeps=4, fail_post=[2], actions=actions)
        self.assertIn("not posted", err)
        self.assertIn(log, result["pending"]["2"]["logs"])
        self.assertEqual(result["pending"]["3"]["logs"], {})
        self.assertEqual(result["records"]["3"][log], result["records"]["2"][log])
        self.assertEqual([(c, p.split("\n")[0]) for c, p in result["posts"]],
                         [(3, MENTION + "**Urgent: drive stopped**: stopped: x")])

    def test_a_later_end_replaces_its_entry_and_first_stays_until_the_digest_empties(self):
        b = self.board("again", "Again")
        log = self.log(b, [PASS, pause("12:30")])
        actions = {"2": [["append", log, [PASS2, pause("13:30", 2)]]],
                   "4": [["append", log, [PASS2, pause("15:00", 3)]]]}
        times = [T0, T0 + 100, T0 + 100 + QUIET, T0 + 5000]
        result, _ = self.run_digest([b], times, sweeps=4, actions=actions)
        replaced = result["pending"]["3"]
        self.assertEqual(list(replaced["logs"]), [log])
        self.assertEqual(replaced["logs"][log]["pauses"], 2)
        self.assertEqual((replaced["first"], replaced["last"]), (T0, T0 + 100))
        self.assertEqual(result["pending"]["4"]["logs"], {})
        again = result["pending"]["5"]
        self.assertEqual((again["first"], again["last"], [(p, e["pauses"]) for p, e in again["logs"].items()]),
                         (T0 + 5000, T0 + 5000, [(log, 3)]))

    def test_the_digest_posts_after_the_quiet_window_since_the_last_add_or_the_hold_since_the_first(self):
        rows = [("quiet", [T0, T0 + QUIET - 1, T0 + QUIET, T0 + QUIET + 5000], 0, [3]),
                ("hold", [T0, T0 + 800, T0 + 1600, T0 + 2400, T0 + 3200, T0 + HOLD - 1, T0 + HOLD], 5, [7])]
        for name, times, appends, posted in rows:
            with self.subTest(name):
                b = self.board(name, name)
                log = self.log(b, [PASS, pause("12:00")])
                actions = {str(n): [["append", log, [PASS2, pause(f"13:{n:02}", n)]]]
                           for n in range(2, 2 + appends)}
                result, _ = self.run_digest([b], times, sweeps=len(times), actions=actions)
                self.assertEqual([c for c, _ in result["posts"]], posted)

    def test_the_flush_runs_once_per_sweep_of_all_projects_and_only_with_a_record_and_a_digest(self):
        boards = [self.board(n, n) for n in ("one", "two", "three")]
        rows = [("digest", dict(digest=True, times=[T0 + HOLD]), [1, 2, 3]),
                ("no digest", {}, []),
                ("no record", dict(digest=True, times=[T0 + HOLD], no_record=True), [])]
        for name, cfg, flushes in rows:
            with self.subTest(name):
                result, _ = self.run_bot(boards, sweeps=3, **cfg)
                self.assertEqual(result["flushes"], flushes)
                self.assertEqual(result["posts"], [])

    def test_a_failed_digest_post_keeps_the_file_and_the_next_sweep_posts_it_once(self):
        b = self.board("retry", "Retry", [OPEN5], mark=5)
        log = self.log(b, [PASS, drained("beta"), *ENDED], mark=5)
        result, err = self.run_digest([b], [T0, T0 + QUIET], sweeps=4, fail_post=[2])
        self.assertIn("drive digest of 1 notices not posted", err)
        self.assertIn(log, result["pending"]["2"]["logs"])
        self.assertEqual(result["pending"]["3"], result["pending"]["2"])
        self.assertEqual([c for c, _ in result["posts"]], [3])
        self.assertEqual(result["pending"]["4"]["logs"], {})

    def test_an_entry_held_or_replaced_while_the_digest_posts_stays_pending(self):
        for name in ("new log", "posted log"):
            with self.subTest(name):
                self.write_pending({"first": 0, "last": 0, "logs": {}})
                b = self.board(name.replace(" ", "-"), name)
                log = self.log(b, [PASS, pause("12:00")])
                other = os.path.join(os.path.dirname(b), "reports", "drive-late.md")
                late = log if name == "posted log" else other
                end = dict(held(os.path.dirname(b), "late"), notify=True)
                del end["project"]
                during = {"sweep": 2, "log": late, "project": os.path.dirname(b), "end": end}
                result, _ = self.run_digest([b], [T0, T0 + QUIET], sweeps=3, add_during_post=during)
                self.assertEqual([c for c, _ in result["posts"]], [2])
                self.assertEqual([(p, e["reason"]) for p, e in result["pending"]["3"]["logs"].items()],
                                 [(late, "late")])


class DigestRepostTest(SweepCase):
    def test_a_posted_digest_is_not_posted_again_on_later_sweeps(self):
        b = self.board("once", "Once", [OPEN5], mark=5)
        self.log(b, [PASS, drained("beta"), *ENDED], mark=5)
        result, _ = self.run_digest([b], [T0, T0 + QUIET, T0 + 2 * HOLD], sweeps=5)
        self.assertEqual([c for c, _ in result["posts"]], [2])
        self.assertEqual(self.pending_file()["logs"], {})


class DigestTextTest(SweepCase):
    def test_a_digest_of_one_entry_posts_the_text_of_its_notice_without_a_digest(self):
        items = [OPEN5, (6, "Answered new", {"kind": "decision", "thread": "306"}, "yes"),
                 (3, "Run the retro", {"kind": "handoff", "thread": "303"}, "")]
        base, digested = (self.board(name, "Same", items, mark=5) for name in ("base", "digested"))
        for b in (base, digested):
            self.log(b, [PASS, drained("beta"), *ENDED], mark=5)
        plain, _ = self.run_bot([base], sweeps=1)
        (expected,) = self.messages(plain, base)
        self.assertIn("\nWaiting on you:\n", expected)
        result, _ = self.run_digest([digested], [T0, T0 + QUIET], sweeps=2)
        self.assertEqual(self.messages(result, digested), [expected])

    def test_several_entries_post_one_message_with_one_list_deduped_per_project(self):
        retro = (3, "Run the retro", {"kind": "handoff", "thread": "303"}, "")
        rows = [("two projects", True), ("one project", False)]
        for name, with_beta in rows:
            with self.subTest(name):
                tag = name.replace(" ", "-")
                alpha = self.board(f"alpha-{tag}", "Alpha", [OPEN5, retro], mark=5)
                beta_q = (5, "Beta open", {"kind": "decision", "thread": "405"}, "")
                beta = self.board(f"beta-{tag}", "Beta", [beta_q], mark=5)
                boards = [beta, alpha] if with_beta else [alpha]
                if with_beta:
                    self.log(beta, [PASS, drained("three"), *ENDED], mark=5)
                for why in ("one", "two"):
                    self.log(alpha, [PASS, drained(why), *ENDED], mark=5)
                result, _ = self.run_digest(boards, [T0, T0 + QUIET], sweeps=2)
                pre = "Alpha: " if with_beta else ""
                drives = ([f"**Beta: drive ended**: three, 1 pass, $1.92"] if with_beta else []) + [
                    f"**Alpha: drive ended**: {why}, 1 pass, $1.92" for why in ("one", "two")]
                waits = ([f"- Beta: Q5 Beta open {URL}405"] if with_beta else []) + [
                    f"- {pre}Q5 Open new {URL}305", f"- {pre}Q3 Run the retro {URL}303"]
                self.assertEqual(self.messages(result, boards[0]),
                                 [MENTION + "\n".join([*drives, "Waiting on you:", *waits])])

    def test_waiting_lines_are_read_from_the_board_at_flush_time(self):
        b = self.board("answered", "Answered", [OPEN5], mark=5)
        log = self.log(b, [PASS, drained("beta"), *ENDED], mark=5)
        answer ="## Q5: Open new\nkind: decision\nthread: 305\n\n### Answer\n"
        actions = {"2": [["sub", b, answer + "\n", answer + "yes\n\n"]]}
        result, _ = self.run_digest([b], [T0, T0 + QUIET], sweeps=2, actions=actions)
        self.assertEqual(result["pending"]["2"]["logs"][log]["new"], ["Q5"])
        self.assertEqual([m.split("\n")[2:] for m in self.messages(result, b)],
                         [["Waiting on you:", f"- Q5 Open new (answered) {URL}305"]])

    def test_an_overlong_digest_cuts_waiting_lines_first_then_drive_lines(self):
        many = [(n, f"Question number {n} " + "x" * 43, {"kind": "decision", "thread": str(n)}, "")
                for n in range(10, 70)]
        rows = [("waiting lines", 1, 0), ("drive lines", 40, 80)]
        for name, logs, width in rows:
            with self.subTest(name):
                tag = name.replace(" ", "-")
                crowd = self.board(f"crowd-{tag}", "Crowd", many, mark=10)
                other = self.board(f"other-{tag}", "Other")
                for n in range(logs):
                    self.log(crowd, [PASS, drained(f"{n:02}" + "r" * width), *ENDED], mark=10)
                self.log(other, [PASS, pause("12:00")])
                result, _ = self.run_digest([crowd, other], [T0, T0 + QUIET], sweeps=2)
                (text,) = [t for _, t in result["posts"]]
                lines = text[len(MENTION):].split("\n")
                self.assertTrue(text.startswith(MENTION) and len(text) <= TEXT_MAX, len(text))
                drives = [line for line in lines if line.startswith("**")]
                more_drives = re.fullmatch(r"…and (\d+) more drives", lines[len(drives)])
                listed = [line for line in lines if line.startswith("- ")]
                more = re.fullmatch(r"…and (\d+) more", lines[-1])
                self.assertEqual(len(listed) + int(more.group(1)), len(many))
                if logs == 1:
                    self.assertEqual((len(drives), more_drives), (2, None))
                    self.assertGreater(len(listed), 0)
                else:
                    self.assertEqual((len(listed), len(drives) + int(more_drives.group(1))), (0, logs + 1))
                    self.assertGreater(len(drives), 1)


class DigestFileTest(SweepCase):
    def test_a_missing_or_unusable_pending_file_starts_empty_and_the_next_add_replaces_it(self):
        wrong = {"/x/r/drive-1.md": dict(held("/x", "old"), passes="1")}
        rows = [("missing", None, None),
                ("not json", "{not json", "unreadable"),
                ("wrong entry", json.dumps({"first": 1, "last": 2, "logs": wrong}), "is not in the digest layout"),
                ("extra key", json.dumps({"first": 1, "last": 2, "logs": {}, "more": 1}),
                 "is not in the digest layout")]
        for name, text, warning in rows:
            with self.subTest(name):
                path = os.path.join(self.state, "drive-digest.json")
                if text is None and os.path.exists(path):
                    os.remove(path)
                elif text is not None:
                    self.write(path, text)
                b = self.board(name.replace(" ", "-"), name)
                log = self.log(b, [PASS, pause("12:00")])
                _, err = self.run_digest([b], [T0], sweeps=1)
                self.assertEqual(err.count("WARNING drive digest"), 0 if warning is None else 1, err)
                if warning:
                    self.assertIn(warning, err)
                pending = self.pending_file()
                self.assertEqual((pending["first"], list(pending["logs"])), (T0, [log]))

    def test_a_deleted_log_and_an_unserved_project_still_post(self):
        served = self.board("served", "Served", [OPEN5], mark=5)
        log = self.log(served, [PASS, drained("beta"), *ENDED], mark=5)
        result, _ = self.run_digest([served], [T0, T0 + QUIET], sweeps=2, actions={"2": [["delete", log]]})
        self.assertEqual(result["pending"]["2"]["logs"][log]["new"], ["Q5"])
        self.assertEqual(self.messages(result, served), [MENTION + "**Served: drive ended**: beta\n1 pass, $1.92\n"
                                                         f"Waiting on you:\n- Q5 Open new {URL}305"])
        other_q = (5, "Other open", {"kind": "decision", "thread": "505"}, "")
        other = os.path.dirname(self.board("other", "Other", [other_q]))
        gone = os.path.join(self.s.root, "projects", "gone")
        bare = self.board("bare", "Bare")
        rows = [("two unserved", {other: held(other, "one", ["Q5"]), gone: held(gone, "two")},
                 "**Other: drive ended**: one, 1 pass\n**gone: drive ended**: two, 1 pass\n"
                 f"Waiting on you:\n- Other: Q5 Other open {URL}505"),
                ("one without a board", {gone: held(gone, "two")}, "**gone: drive ended**: two\n1 pass")]
        for name, projects, text in rows:
            with self.subTest(name):
                logs = {os.path.join(p, "reports", "drive-20261130-100000.md"): e for p, e in projects.items()}
                self.write_pending({"first": T0, "last": T0, "logs": logs})
                result, _ = self.run_digest([bare, served], [T0 + QUIET], sweeps=1,
                                            no_transport=[os.path.dirname(bare)])
                self.assertEqual(self.messages(result, served), [MENTION + text])


class DigestUrgentTest(SweepCase):
    def test_a_cap_or_interrupted_end_posts_in_its_own_sweep_and_drops_its_held_pause_entry(self):
        rows = [("cap", ["10:30 stopped at the 20-pass cap", *ENDED], 0,
                 "**cap: drive stopped**: stopped at the 20-pass cap"),
                ("interrupted", [PASS, pause("12:30")], 200, "**interrupted: drive interrupted**")]
        for name, lines, age, heading in rows:
            with self.subTest(name):
                b = self.board(name, name)
                log = self.log(b, lines, age=age)
                pending = dict(held(os.path.dirname(b), "paused until 12:30 (usage limit)"),
                               end="running", cls="pause", pauses=1)
                self.write_pending({"first": T0, "last": T0, "logs": {log: pending}})
                result, _ = self.run_digest([b], [T0], sweeps=1, started=time.time() - 400)
                self.assertEqual([m.split("\n")[0] for m in self.messages(result, b)], [MENTION + heading])
                self.assertEqual(self.pending_file()["logs"], {})


if __name__ == "__main__":
    unittest.main()

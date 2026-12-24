"""bot/run.py request_loop takes a drive request, and a taken file a dead bot left, as one drive.

The bot runs in a subprocess with a stand-in for the discord package, against the real lock.py and
intake modules and a stub drive-loop.py that records its arguments.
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
FULL = "at=2026-11-18T17:02:11-0800\nsource=Discord\n"
LEAN = FULL + "lean=yes\n"
FULL_FLAGS = ["--from-answer"]
LEAN_FLAGS = ["--from-answer", "--lean"]

# argv: mode, sweeps, drive script, then the served boards. Modes: loop (sweeps full sweeps), die
# (exit the process at the first open of a taken file), race (start a second bot at that open).
DRIVER = r"""
import asyncio, logging, os, subprocess, sys
from unittest import mock
stub = mock.MagicMock()
sys.modules["discord"] = stub
sys.modules["discord.app_commands"] = stub.app_commands
sys.path.insert(0, os.environ["CF_BOT"])
import run
mode, sweeps, drive, boards = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:]
run.SCRIPTS_DIR = os.path.dirname(drive)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
real_open, raced = open, []
def hooked(file, *args, **kwargs):
    taken = str(file).endswith(".taken")
    if taken and mode == "die":
        os._exit(9)
    f = real_open(file, *args, **kwargs)
    if taken and mode == "race" and not raced:
        raced.append(subprocess.run([sys.executable, "-I", "-c", os.environ["CF_DRIVER"], "loop", "1",
                                     drive, *boards], timeout=60).returncode)
    return f
run.open = hooked
count, real_alive = 0, run.write_alive
def alive(b):
    global count
    count += 1
    if count > sweeps:
        raise asyncio.CancelledError
    real_alive(b)
run.write_alive = alive
async def main():
    try:
        await run.request_loop(boards, set(), interval=0.01)
    except asyncio.CancelledError:
        pass
    await asyncio.sleep(1)
asyncio.run(main())
if mode == "race":
    assert raced == [0], raced
"""

STUB_DRIVE = ('import os, sys\nwith open(os.environ["CF_CALLED"], "a") as f:\n'
              '    f.write(" ".join(sys.argv[1:]) + "\\n")\n')

# argv: bot dir, a run.py source function name or default, then pids; prints their identities as JSON.
IDENTITIES = r"""
import json, sys
from unittest import mock
sys.modules["discord"] = mock.MagicMock()
sys.modules["discord.app_commands"] = mock.MagicMock()
sys.path.insert(0, sys.argv[1])
import run
source = None if sys.argv[2] == "default" else getattr(run, sys.argv[2])
print(json.dumps([run.start_identity(int(pid), source) for pid in sys.argv[3:]]))
"""
ODD_NAME = "a b) c"  # a comm field holding a space and ")"


def request_hash(project):
    return hashlib.sha1(os.path.realpath(project).encode()).hexdigest()[:16]


class TakeRequestCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        root = self.s.root
        self.called = os.path.join(root, "called")
        scripts = os.path.join(root, "scripts")
        os.makedirs(scripts)
        for name in ("lock.py", "plugin.py", "code-repo.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        self.drive = os.path.join(scripts, "drive-loop.py")
        with open(self.drive, "w") as f:
            f.write(STUB_DRIVE)
        os.makedirs(os.path.join(root, "state", "code-factory"))
        os.makedirs(os.path.join(root, "projects"))
        self.s.git("init", "-q", os.path.join(root, "projects"))
        self.env = dict(self.s.env, CF_BOT=BOT, CF_DRIVER=DRIVER, CF_CALLED=self.called)
        self.state = os.path.join(root, "state", "code-factory")

    def board(self, name):
        project = os.path.join(self.s.root, "projects", name)
        os.makedirs(project)
        board = os.path.join(project, "QUESTIONS.md")
        open(board, "w").close()
        return board

    def request_path(self, board):
        return os.path.join(self.state, f"drive-{request_hash(os.path.dirname(board))}.request")

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)
        return path

    def request(self, board, text=FULL):
        return self.write(self.request_path(board), text)

    def leftover(self, board, pid, text=FULL, identity=None):
        taker = pid if identity is None else f"{pid}.{identity}"
        return self.write(f"{self.request_path(board)}.{taker}.taken", text)

    def sleeper(self, executable=None):
        """The pid of a live sleep, run from executable when given (its file name becomes the
        process's comm field), killed at cleanup."""
        child = subprocess.Popen(["sleep", "60"], executable=executable)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child.pid

    def identities(self, source, *pids, **env):
        done = subprocess.run([sys.executable, "-I", "-c", IDENTITIES, BOT, source, *map(str, pids)],
                              env=dict(self.env, **env), capture_output=True, text=True, timeout=TIMEOUT,
                              check=True)
        return json.loads(done.stdout)

    def dead_pid(self):
        child = subprocess.Popen(["true"])
        child.wait()
        return child.pid

    def files(self, board):
        prefix = os.path.basename(self.request_path(board))
        return sorted(n for n in os.listdir(self.state) if n.startswith(prefix))

    def bot(self, boards, sweeps=2, mode="loop"):
        return subprocess.Popen(
            [sys.executable, "-I", "-c", DRIVER, mode, str(sweeps), self.drive, *boards],
            env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def run_bot(self, boards, sweeps=2, mode="loop"):
        proc = self.bot(boards, sweeps, mode)
        out, err = proc.communicate(timeout=TIMEOUT)
        return proc.returncode, err

    def starts(self):
        """The drives started, each as (flags, project dir), in order."""
        if not os.path.exists(self.called):
            return []
        with open(self.called) as f:
            lines = [line.split() for line in f.read().splitlines()]
        return [(words[:-1], words[-1]) for words in lines]

    def lock(self, *args):
        return subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "lock.py"), *args], env=self.env,
                              capture_output=True, text=True, timeout=TIMEOUT, check=True).stdout

    def test_a_leftover_of_a_dead_bot_starts_one_drive_with_the_flags_its_content_calls_for(self):
        for name, text, flags in (("full", FULL, FULL_FLAGS), ("lean", LEAN, LEAN_FLAGS)):
            with self.subTest(name):
                b = self.board(name)
                self.leftover(b, self.dead_pid(), text)
                self.run_bot([b], sweeps=3)
                self.assertEqual(self.starts(), [(flags, os.path.dirname(b))])
                self.assertEqual(self.files(b), [])
                os.remove(self.called)

    def test_a_bot_killed_mid_take_loses_nothing(self):
        b = self.board("killed")
        self.request(b, LEAN)
        self.assertEqual(self.run_bot([b], sweeps=1, mode="die")[0], 9)
        self.assertEqual(self.starts(), [])
        self.assertEqual(len(self.files(b)), 1)
        self.run_bot([b], sweeps=2)
        self.assertEqual(self.starts(), [(LEAN_FLAGS, os.path.dirname(b))])
        self.assertEqual(self.files(b), [])

    def test_a_leftover_of_a_running_process_is_left_alone(self):
        sleeper = subprocess.Popen(["sleep", "60"])
        self.addCleanup(sleeper.wait)
        self.addCleanup(sleeper.kill)
        with self.assertRaises(PermissionError):
            os.kill(1, 0)
        for who, pid in (("a running process", sleeper.pid), ("a process the user cannot signal", 1)):
            with self.subTest(who):
                b = self.board(f"live-{pid}")
                path = self.leftover(b, pid, LEAN)
                self.run_bot([b])
                self.assertEqual(self.starts(), [])
                with open(path) as f:
                    self.assertEqual(f.read(), LEAN)

    def test_a_taken_file_not_named_for_a_pid_is_skipped_and_the_sweep_goes_on(self):
        bad, good = self.board("bad"), self.board("good")
        name = f"{self.request_path(bad)}.abc.taken"
        self.write(name, FULL)
        self.request(good)
        self.run_bot([bad, good])
        self.assertEqual(self.starts(), [(FULL_FLAGS, os.path.dirname(good))])
        self.assertTrue(os.path.exists(name))
        self.assertEqual(self.files(good), [])

    def test_a_leftover_and_a_newer_request_start_one_drive_and_the_full_one_wins(self):
        for name, leftover, newer, flags in (("leftover full", FULL, LEAN, FULL_FLAGS),
                                             ("leftover lean", LEAN, FULL, FULL_FLAGS),
                                             ("both lean", LEAN, LEAN, LEAN_FLAGS)):
            with self.subTest(name):
                b = self.board(name.replace(" ", "-"))
                self.leftover(b, self.dead_pid(), leftover)
                self.request(b, newer)
                self.run_bot([b], sweeps=3)
                self.assertEqual(self.starts(), [(flags, os.path.dirname(b))])
                self.assertEqual(self.files(b), [])
                os.remove(self.called)

    def test_a_leftover_waits_while_the_request_must_wait_and_is_started_once_afterwards(self):
        for name in ("an interactive manager holds the lock", "a yield request is live"):
            with self.subTest(name):
                b = self.board(name.replace(" ", "-"))
                project = os.path.dirname(b)
                path = self.leftover(b, self.dead_pid(), LEAN)
                yield_file = os.path.join(self.state, f"drive-{request_hash(project)}.yield")
                if name.startswith("an interactive"):
                    self.assertIn("ACQUIRED", self.lock("acquire", project, "interactive"))
                else:
                    self.write(yield_file, "")
                self.run_bot([b])
                self.assertEqual(self.starts(), [])
                self.assertEqual(self.files(b), [os.path.basename(path)])
                with open(path) as f:
                    self.assertEqual(f.read(), LEAN)
                if name.startswith("an interactive"):
                    self.lock("release", project)
                else:
                    os.remove(yield_file)
                self.run_bot([b])
                self.assertEqual(self.starts(), [(LEAN_FLAGS, project)])
                self.assertEqual(self.files(b), [])
                os.remove(self.called)

    def test_a_leftover_of_a_project_the_bot_does_not_serve_is_left_in_place(self):
        served, other = self.board("served"), self.board("other")
        path = self.leftover(other, self.dead_pid(), LEAN)
        self.request(served)
        self.run_bot([served])
        self.assertEqual(self.starts(), [(FULL_FLAGS, os.path.dirname(served))])
        with open(path) as f:
            self.assertEqual(f.read(), LEAN)

    def test_two_bots_recovering_one_leftover_start_one_drive(self):
        b = self.board("race")
        self.leftover(b, self.dead_pid(), LEAN)
        code, err = self.run_bot([b], sweeps=1, mode="race")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.starts(), [(LEAN_FLAGS, os.path.dirname(b))])
        self.assertEqual(self.files(b), [])

    def test_a_leftover_that_cannot_be_read_is_logged_and_the_sweep_takes_another_request(self):
        bad, good = self.board("unreadable"), self.board("readable")
        path = self.leftover(bad, self.dead_pid(), LEAN)
        self.request(good)
        os.chmod(path, 0)
        with self.assertRaises(PermissionError):
            open(path).close()
        code, err = self.run_bot([bad, good])
        self.assertEqual(code, 0)
        self.assertIn("ERROR drive request leftover not read", err)
        self.assertEqual(self.starts(), [(FULL_FLAGS, os.path.dirname(good))])
        self.assertTrue(os.path.exists(path))

    def test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken(self):
        b = self.board("unreadable-request")
        self.leftover(b, self.dead_pid(), LEAN)
        path = self.request(b)
        os.chmod(path, 0)
        with self.assertRaises(PermissionError):
            open(path).close()
        self.run_bot([b], sweeps=2)
        self.assertEqual(self.starts(), [(LEAN_FLAGS, os.path.dirname(b))])
        self.assertEqual(self.files(b), [os.path.basename(path)])
        self.assertEqual(os.stat(path).st_mode & 0o777, 0)

    def test_the_real_identity_lookup_tells_processes_apart_on_each_source(self):
        odd = os.path.join(self.s.root, ODD_NAME)
        shutil.copy(shutil.which("sleep"), odd)
        for source in ("proc_start", "ps_start"):
            with self.subTest(source):
                first, named = self.sleeper(), self.sleeper(odd)
                time.sleep(1.2)  # past ps lstart's one-second resolution
                later, named_later = self.sleeper(), self.sleeper(odd)
                ids = self.identities(source, first, first, named, named, later, named_later)
                for identity in ids:
                    self.assertTrue(isinstance(identity, str) and re.fullmatch(r"[A-Za-z0-9]+", identity), ids)
                self.assertEqual((ids[0], ids[2]), (ids[1], ids[3]))
                self.assertNotEqual(ids[0], ids[4])
                self.assertNotEqual(ids[2], ids[5])

    def test_the_ps_identity_of_a_process_is_the_same_whatever_the_readers_time_zone(self):
        holder = self.sleeper()
        utc, = self.identities("ps_start", holder, TZ="UTC0")
        tokyo, = self.identities("ps_start", holder, TZ="JST-9")
        self.assertIsNotNone(utc)
        self.assertEqual(utc, tokyo)

    def test_a_bot_killed_mid_take_leaves_a_taken_file_named_with_its_pid_and_identity(self):
        b = self.board("named")
        self.request(b, LEAN)
        self.assertEqual(self.run_bot([b], sweeps=1, mode="die")[0], 9)
        self.assertEqual(self.starts(), [])
        (name,) = self.files(b)
        self.assertRegex(name, r"\.request\.[0-9]+\.[0-9a-f]+\.taken$")

    def test_a_malformed_identity_part_is_skipped_while_another_projects_well_formed_one_is_recovered(self):
        bad, good = self.board("malformed"), self.board("wellformed")
        dead = self.dead_pid()
        kept = [self.leftover(bad, dead, LEAN, identity=identity) for identity in ("ab.cd", "")]
        self.leftover(good, dead, LEAN, identity="abc123")
        code, err = self.run_bot([bad, good])
        self.assertEqual(code, 0, err)
        self.assertEqual(self.starts(), [(LEAN_FLAGS, os.path.dirname(good))])
        self.assertEqual(self.files(good), [])
        self.assertEqual(self.files(bad), sorted(os.path.basename(p) for p in kept))
        self.assertIn("skipping", err)

    def test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone(self):
        b = self.board("reused")
        holder = self.sleeper()
        same, other = self.identities("default", holder, os.getpid())
        self.assertNotIn(None, (same, other))
        self.assertNotEqual(same, other)
        self.leftover(b, holder, LEAN, identity=other)
        kept = self.leftover(b, holder, LEAN, identity=same)
        self.run_bot([b], sweeps=3)
        self.assertEqual(self.starts(), [(LEAN_FLAGS, os.path.dirname(b))])
        self.assertEqual(self.files(b), [os.path.basename(kept)])


class DottedNameCase(ScratchCase):
    with_state = False

    def test_a_request_loop_test_runs_by_dotted_name(self):
        stub = os.path.join(self.s.root, "stub")
        os.makedirs(os.path.join(stub, "discord"))
        with open(os.path.join(stub, "discord", "__init__.py"), "w") as f:
            f.write("import sys\nfrom unittest import mock\nsys.modules[__name__] = mock.MagicMock()\n")
        name = "test_discord.RequestLoopTest.test_an_unserved_request_is_left_alone"
        env = dict(self.s.env, PYTHONPATH=stub)
        done = subprocess.run([sys.executable, "-m", "unittest", name, "-v"], cwd=os.path.join(BOT, "tests"),
                              env=env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Ran 1 test", done.stderr)
        self.assertNotIn("skipped", done.stderr)


if __name__ == "__main__":
    unittest.main()

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
BOT = os.path.join(HERE, "..")
SCRIPT = os.path.join(BOT, "board.py")
sys.path.insert(0, BOT)
import board  # noqa: E402

BOARD = """# Sim: Questions

next: Q3

## Q1: First
kind: decision

Body one.

### Answer

## Q2: Second
kind: decision

Body two.

### Answer
"""

# Holds the board lock mid-update: reads the board, signals, waits, then writes its edit.
HOLDER = """
import sys, board
def fn(b):
    print("ready", flush=True)
    sys.stdin.readline()
    board.set_fields(b, "Q2", {"priority": "high"}, {})
board.update(sys.argv[1], fn)
"""


def lock_name(path):
    return f"board-{hashlib.sha1(os.path.realpath(path).encode()).hexdigest()[:16]}.lock"


class LockAcrossTmpdirs(unittest.TestCase):
    """The bot (systemd, no TMPDIR) and a sandboxed session (TMPDIR=/tmp/claude-<uid>) edit one
    board; both writes must land."""

    def test_answer_waits_for_and_survives_a_concurrent_edit_from_another_tmpdir(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "QUESTIONS.md")
            with open(path, "w") as f:
                f.write(BOARD)
            dir_a, dir_b = os.path.join(root, "tmp-a"), os.path.join(root, "tmp-b")
            os.mkdir(dir_a)
            os.mkdir(dir_b)
            env = dict(os.environ, PYTHONPATH=BOT, XDG_STATE_HOME=os.path.join(root, "state"))

            holder = subprocess.Popen([sys.executable, "-c", HOLDER, path], text=True,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      env=dict(env, TMPDIR=dir_a))
            answer = None
            try:
                self.assertEqual(holder.stdout.readline().strip(), "ready")
                answer = subprocess.Popen([sys.executable, SCRIPT, path, "answer", "Q1", "Discord"],
                                          text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          env=dict(env, TMPDIR=dir_b))
                answer.stdin.write("A\n")
                answer.stdin.close()
                with self.assertRaises(subprocess.TimeoutExpired,
                                       msg="answer took the lock while the other process held it"):
                    answer.wait(timeout=2)
                holder.stdin.write("go\n")
                holder.stdin.close()
                self.assertEqual(holder.wait(timeout=10), 0)
                self.assertEqual(answer.wait(timeout=10), 0)
            finally:
                for p in (holder, answer):
                    if p is not None and p.poll() is None:
                        p.kill()
                        p.wait()
                for p in (holder, answer):
                    if p is not None:
                        p.stdout.close()

            with open(path) as f:
                text = f.read()
            self.assertIn("priority: high", text)
            self.assertIn("### Answer\nA", text)


class LockFile(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.home = os.path.join(self.dir, "home")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def board_file(self, name="QUESTIONS.md"):
        path = os.path.join(self.dir, name)
        with open(path, "w") as f:
            f.write(BOARD)
        return path

    def test_lock_lands_in_the_home_state_dir_when_xdg_state_home_is_unset_or_empty(self):
        path = self.board_file()
        want = os.path.join(self.home, ".local", "state", "code-factory")
        for name, env in (("unset", {}), ("empty", {"XDG_STATE_HOME": ""})):
            with self.subTest(name), mock.patch.dict(os.environ, {"HOME": self.home, **env}):
                if not env:
                    os.environ.pop("XDG_STATE_HOME", None)
                shutil.rmtree(self.home, ignore_errors=True)
                with board.locked(path):
                    self.assertTrue(os.path.isdir(want))
                    self.assertEqual(os.listdir(want), [lock_name(path)])

    def test_missing_state_dir_is_created_and_each_board_gets_its_own_lock(self):
        state = os.path.join(self.dir, "xdg", "nested")
        a, b = self.board_file("a.md"), self.board_file("b.md")
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": state}):
            self.assertFalse(os.path.exists(state))
            took = {}

            def take(name, p):
                with board.locked(p):
                    took[name] = True

            with board.locked(a):
                same = threading.Thread(target=take, args=("a", a))
                other = threading.Thread(target=take, args=("b", b))
                same.start()
                other.start()
                other.join(5)
                same.join(0.5)
                self.assertEqual(took, {"b": True})
            same.join(5)
            self.assertEqual(took, {"a": True, "b": True})
            self.assertEqual(sorted(os.listdir(os.path.join(state, "code-factory"))),
                             sorted([lock_name(a), lock_name(b)]))

    def test_update_raises_and_leaves_the_board_unchanged_when_the_lock_cannot_be_taken(self):
        path = self.board_file()
        blocker = os.path.join(self.dir, "blocker")
        with open(blocker, "w") as f:
            f.write("")
        lock_dir_state = os.path.join(self.dir, "xdg")
        os.makedirs(os.path.join(lock_dir_state, "code-factory", lock_name(path)))
        cases = (("state dir under a regular file", os.path.join(blocker, "state")),
                 ("lock file path is a directory", lock_dir_state))
        for name, state in cases:
            with self.subTest(name), mock.patch.dict(os.environ, {"XDG_STATE_HOME": state}):
                with open(path, "rb") as f:
                    before = f.read()
                called = []
                with self.assertRaises(OSError):
                    board.update(path, lambda b: called.append(board.set_answer(b, "Q1", "A", "t")))
                self.assertEqual(called, [])
                with open(path, "rb") as f:
                    self.assertEqual(f.read(), before)


if __name__ == "__main__":
    unittest.main()

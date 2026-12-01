"""Cases shared by the migrations that rewrite QUESTIONS.md boards: each holds bot/board.py's lock."""
import fcntl
import glob
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
import board  # noqa: E402

ANSWER = ["Net.\n"]


class BoardLockCases:
    """Mixed into a migration's TestCase, which sets MIGRATION, self.state, self.env (XDG_STATE_HOME
    pinned to a temp dir), write(), read(), and changed_board(): a board whose last line is its last
    item's `### Answer` heading, and what the migration turns it into."""

    def run_migration(self, state, env):
        return subprocess.run(["bash", self.MIGRATION, state], env=env, capture_output=True, text=True,
                              timeout=TIMEOUT)

    def kill_group(self, proc):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait(timeout=TIMEOUT)
        self.assertTrue(self.board_locks_free(), "a board lock is still held after teardown")

    def board_locks_free(self):
        deadline = time.monotonic() + 5
        for name in glob.glob(os.path.join(self.env["XDG_STATE_HOME"], "code-factory", "board-*.lock")):
            with open(name, "a") as lock:
                while True:
                    try:
                        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        break
                    except BlockingIOError:
                        if time.monotonic() > deadline:
                            return False
                        time.sleep(0.05)
        return True

    def test_waits_for_the_board_lock_and_keeps_an_answer_written_meanwhile(self):
        lines, changed = self.changed_board()
        path = self.write("p", lines)
        outside = tempfile.mkdtemp(prefix="cf-board-link-")
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        link = os.path.join(outside, "state")
        os.symlink(self.state, link)
        with mock.patch.dict(os.environ, {"XDG_STATE_HOME": self.env["XDG_STATE_HOME"]}), board.locked(path):
            proc = subprocess.Popen(["bash", self.MIGRATION, link], env=self.env, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True, start_new_session=True)
            self.addCleanup(self.kill_group, proc)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=2)
            self.assertEqual(self.read(path), lines)
            with open(path + ".bot", "w") as f:
                f.writelines(lines + ANSWER)
            os.replace(path + ".bot", path)
        out, err = proc.communicate(timeout=TIMEOUT)
        self.assertEqual(proc.returncode, 0, out + err)
        self.assertEqual(self.read(path), changed + ANSWER)

    def test_a_lock_that_cannot_be_taken_leaves_the_board_and_exits_non_zero(self):
        lines, changed = self.changed_board()
        path = self.write("p", lines)
        with open(path, "rb") as f:
            before = f.read()
        not_a_dir = os.path.join(self.env["XDG_STATE_HOME"], "file")
        with open(not_a_dir, "w"):
            pass
        done = self.run_migration(self.state, dict(self.env, XDG_STATE_HOME=not_a_dir))
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("p: cannot take the board lock", done.stderr)
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)
        done = self.run_migration(self.state, self.env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.read(path), changed)

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BOT = os.path.join(HERE, "..")
SCRIPT = os.path.join(BOT, "board.py")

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


class LockAcrossTmpdirs(unittest.TestCase):
    """The bot (systemd, no TMPDIR) and a sandboxed session (TMPDIR=/tmp/claude-<uid>) edit one
    board; both writes must land."""

    def test_answer_survives_concurrent_edit_from_other_tmpdir(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "QUESTIONS.md")
            with open(path, "w") as f:
                f.write(BOARD)
            dir_a, dir_b = os.path.join(root, "tmp-a"), os.path.join(root, "tmp-b")
            os.mkdir(dir_a)
            os.mkdir(dir_b)
            env = dict(os.environ, PYTHONPATH=BOT)

            holder = subprocess.Popen([sys.executable, "-c", HOLDER, path], text=True,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      env=dict(env, TMPDIR=dir_a))
            try:
                self.assertEqual(holder.stdout.readline().strip(), "ready")
                answer = subprocess.Popen([sys.executable, SCRIPT, path, "answer", "Q1", "Discord"],
                                          text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          env=dict(env, TMPDIR=dir_b))
                answer.stdin.write("A\n")
                answer.stdin.close()
                try:
                    answer.wait(timeout=3)
                    took_lock_while_held = True
                except subprocess.TimeoutExpired:
                    took_lock_while_held = False
                holder.stdin.write("go\n")
                holder.stdin.close()
                self.assertEqual(holder.wait(timeout=10), 0)
                self.assertEqual(answer.wait(timeout=10), 0)
            finally:
                for p in (holder,):
                    if p.poll() is None:
                        p.kill()
                        p.wait()

            with open(path) as f:
                text = f.read()
            self.assertIn("priority: high", text)
            self.assertIn("### Answer\nA", text,
                          f"answer lost; second writer took the lock while the first held it: "
                          f"{took_lock_while_held}")


if __name__ == "__main__":
    unittest.main()

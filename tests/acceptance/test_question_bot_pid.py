"""`question-bot.sh status` names the bot's pid only for a live process whose command line names the bot."""
import os
import subprocess
import unittest

from fixture import slow_shim
from test_question_bot_stale import BotCase


class BotPidTest(BotCase):
    def setUp(self):
        super().setUp()
        self.install_in_repo()
        self.assertIn("started", self.start())
        self.pidfile = os.path.join(self.env["XDG_STATE_HOME"], "code-factory", "bot.pid")
        with open(self.pidfile) as f:
            self.pid = f.read().strip()
        self.assertEqual(self.status(), f"running (pid {self.pid})")

    def status(self):
        done = self.script("status")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()[0]

    def record(self, text):
        with open(self.pidfile, "w") as f:
            f.write(text)

    def test_a_tr_that_keeps_writing_after_the_match_does_not_hide_the_bot(self):
        self.env["PATH"] = slow_shim(os.path.join(self.s.root, "shim"), "tr", "true")
        self.assertEqual(self.status(), f"running (pid {self.pid})")

    def test_a_recorded_pid_that_is_not_the_bot_is_not_reported(self):
        other = subprocess.Popen(["sleep", "300"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        gone = subprocess.Popen(["true"])
        gone.wait()
        cases = {"non-numeric": "self\n", "empty": "", "not live": f"{gone.pid}\n", "live, not the bot": f"{other.pid}\n"}
        for name, text in cases.items():
            with self.subTest(name):
                self.record(text)
                self.assertEqual(self.status(), f"running (started from another session; log {self.log()})")

    def test_a_missing_pid_file_is_not_reported(self):
        os.remove(self.pidfile)
        self.assertEqual(self.status(), f"running (started from another session; log {self.log()})")

    def log(self):
        return os.path.join(os.path.dirname(self.pidfile), "bot.log")


if __name__ == "__main__":
    unittest.main()

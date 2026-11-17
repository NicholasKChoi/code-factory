"""`question-bot.sh start` restarts a running bot only when its board set or committed bot/ code changed."""
import os
import shutil
import subprocess
import tempfile
import unittest

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def sh(*args, **kw):
    return subprocess.run(args, capture_output=True, text=True, timeout=120, **kw)


class StaleBotCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = os.path.join(self.tmp, "plugin")
        os.makedirs(os.path.join(self.root, "scripts"))
        os.makedirs(os.path.join(self.root, "bot"))
        shutil.copy(os.path.join(SRC, "scripts", "question-bot.sh"), os.path.join(self.root, "scripts"))
        shutil.copy(os.path.join(SRC, "bot", "requirements.txt"), os.path.join(self.root, "bot"))
        self.write("bot/run.py", "# v1\n")
        self.write("README", "v1\n")
        self.git = ["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@t"]

        data = os.path.join(self.tmp, "data")
        venv = os.path.join(data, "code-factory", "bot-venv")
        os.makedirs(os.path.join(venv, "bin"))
        fake = os.path.join(venv, "bin", "python")
        with open(fake, "w") as f:
            f.write('#!/bin/bash\necho "logged in as test"\nexec sleep 300\n')
        os.chmod(fake, 0o755)
        shutil.copy(os.path.join(self.root, "bot", "requirements.txt"), os.path.join(venv, ".requirements"))
        env_file = os.path.join(self.tmp, "discord.env")
        with open(env_file, "w") as f:
            f.write("X=1\n")
        self.board = os.path.join(self.tmp, "QUESTIONS.md")
        open(self.board, "w").close()
        self.env = dict(os.environ, XDG_STATE_HOME=os.path.join(self.tmp, "state"),
                        XDG_DATA_HOME=data, XDG_CONFIG_HOME=os.path.join(self.tmp, "config"),
                        CODE_FACTORY_DISCORD_ENV=env_file, CODE_FACTORY_BOT_LOGIN_WAIT="10")
        self.env.pop("INVOCATION_ID", None)
        self.script = os.path.join(self.root, "scripts", "question-bot.sh")
        self.addCleanup(lambda: sh("bash", self.script, "stop", env=self.env))

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w") as f:
            f.write(text)

    def commit(self, rel, text):
        self.write(rel, text)
        self.assertEqual(sh(*self.git, "add", rel).returncode, 0)
        self.assertEqual(sh(*self.git, "commit", "-qm", rel).returncode, 0)

    def init_repo(self):
        sh("git", "init", "-q", self.root)
        sh(*self.git, "add", ".")
        self.assertEqual(sh(*self.git, "commit", "-qm", "v1").returncode, 0)

    def start(self):
        done = sh("bash", self.script, "start", self.board, env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_restarts_after_bot_change(self):
        self.init_repo()
        self.assertIn("started", self.start())
        self.commit("bot/run.py", "# v2\n")
        self.assertIn("started", self.start())

    def test_unchanged_head_keeps_running(self):
        self.init_repo()
        self.assertIn("started", self.start())
        self.assertIn("running", self.start())

    def test_change_outside_bot_keeps_running(self):
        self.init_repo()
        self.assertIn("started", self.start())
        self.commit("README", "v2\n")
        self.assertIn("running", self.start())

    def test_no_git_ancestor_still_starts(self):
        self.assertNotEqual(sh("git", "-C", self.root, "rev-parse", "--git-dir").returncode, 0)
        self.assertIn("started", self.start())
        self.assertIn("running", self.start())


if __name__ == "__main__":
    unittest.main()

"""`question-bot.sh start` restarts a running bot only when its board set or committed bot/ code changes."""
import fcntl
import os
import shutil
import signal
import subprocess
import time
import unittest

from fixture import PLUGIN_ROOT, ScratchCase


class BotCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        root = self.s.root
        data = os.path.join(root, "data")
        venv = os.path.join(data, "code-factory", "bot-venv")
        os.makedirs(os.path.join(venv, "bin"))
        fake = os.path.join(venv, "bin", "python")
        with open(fake, "w") as f:
            f.write('#!/bin/bash\necho "logged in as test"\nexec sleep 300\n')
        os.chmod(fake, 0o755)
        requirements = os.path.join(PLUGIN_ROOT, "bot", "requirements.txt")
        shutil.copy(requirements, os.path.join(venv, ".requirements"))
        env_file = os.path.join(root, "discord.env")
        with open(env_file, "w") as f:
            f.write("X=1\n")
        self.board = os.path.join(root, "QUESTIONS.md")
        open(self.board, "w").close()
        self.env = dict(self.s.env, XDG_DATA_HOME=data, XDG_CONFIG_HOME=os.path.join(root, "config"),
                        CODE_FACTORY_DISCORD_ENV=env_file, CODE_FACTORY_BOT_LOGIN_WAIT="10")
        self.env.pop("INVOCATION_ID", None)
        self.plugin = None
        self.wrappers = []

    def install(self, plugin):
        os.makedirs(os.path.join(plugin, "scripts"), exist_ok=True)
        os.makedirs(os.path.join(plugin, "bot"), exist_ok=True)
        shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "question-bot.sh"), os.path.join(plugin, "scripts"))
        shutil.copy(os.path.join(PLUGIN_ROOT, "bot", "requirements.txt"), os.path.join(plugin, "bot"))
        with open(os.path.join(plugin, "bot", "run.py"), "w") as f:
            f.write("# v1\n")
        self.plugin = plugin
        self.addCleanup(self.stop)

    def script(self, *args, cwd=None):
        return subprocess.run(["bash", os.path.join(self.plugin, "scripts", "question-bot.sh"), *args],
                              cwd=cwd, env=self.env, capture_output=True, text=True, timeout=120)

    def state_file(self, name):
        return os.path.join(self.env["XDG_STATE_HOME"], "code-factory", name)

    def stop(self):
        self.script("stop")
        for pid in self.wrappers:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.assertTrue(self.bot_lock_free(), "the bot still holds its lock after teardown")

    def bot_lock_free(self):
        deadline = time.monotonic() + 5
        while True:
            try:
                with open(self.state_file("bot.lock"), "a") as lock:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    return True
            except BlockingIOError:
                if time.monotonic() > deadline:
                    return False
                time.sleep(0.1)

    def start(self):
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        if os.path.exists(self.state_file("bot.pid")):
            with open(self.state_file("bot.pid")) as f:
                self.wrappers.append(int(f.read()))
        return done.stdout

    def install_in_repo(self):
        self.install(self.s.code)
        self.s.git("add", ".")
        self.s.git("commit", "-q", "-m", "plugin")


class StaleBotCase(BotCase):
    def test_restarts_after_bot_change(self):
        self.install_in_repo()
        self.assertIn("started", self.start())
        self.s.commit(self.s.code, "bot/run.py", "# v2\n", "bot change")
        self.assertIn("started", self.start())

    def test_unchanged_head_keeps_running(self):
        self.install_in_repo()
        self.assertIn("started", self.start())
        self.assertIn("running", self.start())

    def test_change_outside_bot_keeps_running(self):
        self.install_in_repo()
        self.assertIn("started", self.start())
        self.s.commit(self.s.code, "README.md", "v2\n", "readme change")
        self.assertIn("running", self.start())

    def test_no_git_ancestor_still_starts(self):
        plugin = os.path.join(self.s.root, "plugin")
        self.install(plugin)
        self.assertNotEqual(subprocess.run(["git", "-C", plugin, "rev-parse", "--git-dir"], env=self.env,
                                           capture_output=True).returncode, 0)
        self.assertIn("started", self.start())
        self.assertIn("running", self.start())


class LostLockCase(BotCase):
    def shim_setsid(self, holder_board):
        """A setsid on PATH that first starts a real bot for holder_board, so the wrapper loses the lock."""
        bindir = os.path.join(self.s.root, "shim")
        os.makedirs(bindir)
        script = os.path.join(self.plugin, "scripts", "question-bot.sh")
        with open(os.path.join(bindir, "setsid"), "w") as f:
            f.write(f'#!/bin/bash\nif [[ ! -e "{bindir}/done" ]]; then\n  touch "{bindir}/done"\n'
                    f'  bash "{script}" start "{holder_board}" >/dev/null 2>&1\n'
                    f'  cp "{self.state_file("bot.signature")}" "{bindir}/holder.signature"\nfi\n'
                    f'exec "{shutil.which("setsid")}" "$@"\n')
        os.chmod(os.path.join(bindir, "setsid"), 0o755)
        return bindir

    def read_state(self, name):
        path = self.state_file(name)
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return f.read()

    def lose_the_lock(self, *flags):
        """Runs `start` so its wrapper loses the lock to another bot; returns the start and the holder's pid."""
        self.install_in_repo()
        holder_board = os.path.join(self.s.root, "HOLDER.md")
        open(holder_board, "w").close()
        self.assertEqual(self.script("start", *flags, self.board).returncode, 0)
        self.wrappers.append(int(self.read_state("bot.pid")))
        own_signature = self.read_state("bot.signature")
        self.script("stop")
        bindir = self.shim_setsid(holder_board)
        env = dict(self.env, PATH=bindir + os.pathsep + self.env["PATH"])
        done = subprocess.run(["bash", os.path.join(self.plugin, "scripts", "question-bot.sh"), "start", *flags,
                               self.board], env=env, capture_output=True, text=True, timeout=120)
        holder = (self.read_state("bot.pid") or "").strip()
        self.wrappers.append(int(holder))
        with open(os.path.join(bindir, "holder.signature")) as f:
            holder_signature = f.read()
        self.assertNotEqual(holder_signature, own_signature)
        self.assertEqual(self.read_state("bot.signature"), holder_signature)
        self.assertIsNone(self.read_state("bot.only"))
        return done, holder

    def assert_lost_start_fails(self, done, holder):
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertNotIn("started", done.stdout)
        self.assertIn("another bot took the bot lock", done.stderr)
        self.assertTrue(os.path.exists(f"/proc/{holder}"), "the recorded pid is not the live holder")

    def test_start_that_lost_the_lock_fails_and_leaves_the_winners_records(self):
        done, holder = self.lose_the_lock()
        self.assert_lost_start_fails(done, holder)
        third = os.path.join(self.s.root, "THIRD.md")
        open(third, "w").close()
        again = self.script("start", third)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertIn("started", again.stdout)
        self.wrappers.append(int(self.read_state("bot.pid")))

    def test_only_start_that_lost_the_lock_leaves_no_only_record(self):
        self.assert_lost_start_fails(*self.lose_the_lock("--only"))


if __name__ == "__main__":
    unittest.main()

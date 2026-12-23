"""`question-bot.py`: the wrapper and `run` keep the bot lock, `stop` ends the whole group, a bot the old
`question-bot.sh` started is recognised, state lives under the per-user state dir, and messages name the
`.py`."""
import fcntl
import os
import shutil
import signal
import subprocess
import sys
import time
import unittest

from botfakes import write_executable
from fixture import PLUGIN_ROOT, Scratch
from modelcheck import load_model, require_history
from test_question_bot_service import ServiceCase
from test_question_bot_stale import BotCase

# Logs in, records its pid, and keeps running in the foreground of its own shell.
COUNTED_BOT = '#!/bin/bash\necho $$ >> "$BOT_PIDS"\necho "logged in as test"\nexec sleep 300\n'
TRAPPING_BOT = ('#!/bin/bash\ntrap \'echo caught > "$BOT_MARKER"; exit 0\' TERM\necho $$ >> "$BOT_PIDS"\n'
                'echo "logged in as test"\nsleep 300 &\nwait\n')


def wait_for(check, seconds=10):
    deadline = time.monotonic() + seconds
    while not check():
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True


def alive(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except FileNotFoundError:
        return False


def group_members(pgid):
    members = []
    for entry in os.listdir("/proc"):
        if entry.isdigit():
            try:
                with open(f"/proc/{entry}/stat") as f:
                    fields = f.read().rsplit(")", 1)[1].split()
            except OSError:
                continue
            if fields[0] != "Z" and int(fields[2]) == pgid:
                members.append(int(entry))
    return members


class WrapperCase(ServiceCase):
    def setUp(self):
        super().setUp()
        self.pids_file = os.path.join(self.s.root, "bot-pids")
        self.env["BOT_PIDS"] = self.pids_file
        self.use_bot(COUNTED_BOT)

    def use_bot(self, text):
        write_executable(os.path.join(self.env["XDG_DATA_HOME"], "code-factory", "bot-venv", "bin", "python"), text)

    def bots(self):
        try:
            with open(self.pids_file) as f:
                return [int(line) for line in f.read().split()]
        except FileNotFoundError:
            return []

    def status_line(self):
        done = self.script("status")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()[0]

    def run_in_background(self):
        service = subprocess.Popen([sys.executable, os.path.join(self.plugin, "scripts", "question-bot.py"), "run"],
                                   env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   start_new_session=True)
        self.addCleanup(service.wait)
        self.addCleanup(self.kill_group, service.pid)
        return service

    def kill_group(self, pgid):
        try:
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass


class LockSurvivesExec(WrapperCase):
    def test_a_bot_started_by_run_keeps_the_lock(self):
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "bot-boards"), "w") as f:
            f.write(self.board + "\n")
        service = self.run_in_background()
        self.assertTrue(wait_for(lambda: len(self.bots()) == 1), "run did not start the bot")
        self.assertEqual(self.bots(), [service.pid])
        self.assertNotEqual(self.status_line(), "not running")
        again = self.script("run")
        self.assertEqual(again.returncode, 1, again.stdout + again.stderr)
        self.assertIn("another bot is running", again.stderr)

    def test_a_bot_whose_wrapper_was_killed_keeps_the_lock(self):
        self.assertTrue(self.start().startswith("started (pid"))
        wrapper = int(self.read("bot.pid"))
        self.assertEqual(len(self.bots()), 1)
        bot = self.bots()[0]
        os.kill(wrapper, signal.SIGKILL)
        require_gone(wrapper)
        self.assertTrue(alive(bot))
        self.assertNotEqual(self.status_line(), "not running")
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("running"), done.stdout)


class WrapperLoop(WrapperCase):
    def test_the_wrapper_logs_a_bot_exit_and_keeps_running(self):
        self.assertTrue(self.start().startswith("started (pid"))
        wrapper = int(self.read("bot.pid"))
        os.kill(self.bots()[0], signal.SIGTERM)
        log = os.path.join(self.state, "bot.log")
        self.assertTrue(wait_for(lambda: "bot exited with 143; restarting in 10s" in self.read("bot.log")),
                        f"no exit line in {log}")
        time.sleep(0.5)
        self.assertTrue(alive(wrapper), "the wrapper exited after its bot did")

    def test_a_start_with_captured_pipes_returns_while_the_wrapper_runs_in_its_own_session(self):
        starter = subprocess.Popen([sys.executable, os.path.join(self.plugin, "scripts", "question-bot.py"), "start",
                                    self.board], env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True)
        try:
            out, err = starter.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            starter.kill()
            starter.wait()
            starter.stdout.close()
            starter.stderr.close()
            self.fail("start did not return while the wrapper ran")
        finally:
            if os.path.exists(os.path.join(self.state, "bot.pid")):
                self.wrappers.append(int(self.read("bot.pid")))
        self.assertEqual(starter.returncode, 0, err)
        self.assertTrue(out.startswith("started (pid"), out)
        wrapper = int(self.read("bot.pid"))
        self.assertTrue(alive(wrapper))
        self.assertNotEqual(os.getsid(wrapper), os.getsid(0))
        self.assertEqual(self.status_line(), f"running (pid {wrapper})")


class StopEndsTheGroup(WrapperCase):
    def test_stop_signals_the_whole_group_with_term(self):
        marker = os.path.join(self.s.root, "marker")
        self.env["BOT_MARKER"] = marker
        self.use_bot(TRAPPING_BOT)
        done = self.script("start", "--only", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        wrapper = int(self.read("bot.pid"))
        self.wrappers.append(wrapper)
        for name in ("bot.pid", "bot.signature", "bot.only"):
            self.assertTrue(os.path.exists(os.path.join(self.state, name)), name)
        self.assertGreater(len(group_members(wrapper)), 1)
        stopped = self.script("stop")
        self.assertEqual(group_members(wrapper), [])
        self.assertTrue(os.path.exists(marker), "the bot did not catch TERM")
        self.assertEqual(stopped.returncode, 0, stopped.stderr)
        self.assertEqual(stopped.stdout, "stopped\n")
        for name in ("bot.pid", "bot.signature", "bot.only"):
            self.assertFalse(os.path.exists(os.path.join(self.state, name)), name)


class ShellStartedBot(BotCase):
    """A bot the last `question-bot.sh` started, in the same plugin root as `question-bot.py`."""

    def setUp(self):
        super().setUp()
        commit = load_model(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models",
                                         "question-bot.json")).origin_commit
        require_history(self, PLUGIN_ROOT, commit)
        self.install(os.path.join(self.s.root, "plugin"))
        old = os.path.join(Scratch.old_scripts(commit), "scripts", "question-bot.sh")
        self.sh = os.path.join(self.plugin, "scripts", "question-bot.sh")
        shutil.copy(old, self.sh)
        done = subprocess.run(["bash", self.sh, "start", self.board], env=self.env, capture_output=True,
                              text=True, timeout=120)
        if done.returncode != 0:
            raise RuntimeError(f"question-bot.sh start exited {done.returncode}: {done.stderr}")
        self.pid = self.read("bot.pid")
        self.wrappers.append(int(self.pid))
        self.signature = self.read("bot.signature")

    def read(self, name):
        with open(self.state_file(name)) as f:
            return f.read()

    def test_the_same_boards_report_running(self):
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, f"running (pid {self.pid.strip()}), 1 board(s)\n")
        self.assertEqual(self.read("bot.pid"), self.pid)
        self.assertEqual(self.read("bot.signature"), self.signature)

    def test_a_changed_board_set_replaces_the_shell_started_bot(self):
        other = os.path.join(self.s.root, "OTHER.md")
        open(other, "w").close()
        done = self.script("start", other)
        new = int(self.read("bot.pid"))
        self.wrappers.append(new)
        self.assertEqual(group_members(int(self.pid)), [])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("started (pid"), done.stdout)
        self.assertNotEqual(new, int(self.pid))
        self.assertTrue(alive(new))

    def test_stop_stops_a_shell_started_bot(self):
        done = self.script("stop")
        self.assertEqual(group_members(int(self.pid)), [])
        self.assertEqual(done.returncode, 0, done.stderr)


class StateDir(ServiceCase):
    def test_a_bot_started_under_one_tmpdir_is_seen_under_another(self):
        tmp = {name: os.path.join(self.s.root, name) for name in ("tmp-a", "tmp-b", "tmp-c")}
        for path in tmp.values():
            os.makedirs(path)
        self.env["TMPDIR"] = tmp["tmp-a"]
        self.assertTrue(self.start().startswith("started (pid"))
        pid = self.read("bot.pid").strip()
        self.env["TMPDIR"] = tmp["tmp-b"]
        status = self.script("status")
        self.assertEqual(status.stdout.splitlines()[0], f"running (pid {pid})")
        self.env["TMPDIR"] = tmp["tmp-c"]
        self.script("stop")
        self.assertFalse(self.bot_running())

    def test_an_empty_xdg_state_home_is_unset(self):
        home = os.path.join(self.s.root, "home")
        os.makedirs(home)
        self.env.update(XDG_STATE_HOME="", HOME=home)
        self.state = os.path.join(home, ".local", "state", "code-factory")
        cwd = os.path.join(self.s.root, "cwd")
        os.makedirs(cwd)
        done = self.script("start", self.board, cwd=cwd)
        self.assertEqual(done.returncode, 0, done.stderr)
        pid = self.read("bot.pid").strip()
        self.assertTrue(pid.isdigit(), os.listdir(home))
        self.wrappers.append(int(pid))

    def state_file(self, name):
        return os.path.join(self.state, name)


class Messages(ServiceCase):
    def assert_names_the_py(self, text):
        self.assertNotIn("question-bot.sh", text)
        self.assertIn("question-bot.py", text)

    def test_messages_name_the_py(self):
        unit_file = os.path.join(self.env["XDG_CONFIG_HOME"], "systemd", "user", "code-factory-bot.service")

        def only_refused():
            os.makedirs(os.path.dirname(unit_file), exist_ok=True)
            open(unit_file, "w").close()
            try:
                return self.script("start", "--only", self.board)
            finally:
                os.remove(unit_file)

        def uninstall():
            os.makedirs(os.path.dirname(unit_file), exist_ok=True)
            open(unit_file, "w").close()
            return self.script("uninstall-service")

        def no_systemd():
            self.env["STUB_SHOW_ENV"] = "1"
            try:
                return self.script("install-service")
            finally:
                self.env["STUB_SHOW_ENV"] = "0"

        cases = {
            "no argument": (lambda: self.script(), 1, "stderr"),
            "unknown subcommand": (lambda: self.script("bogus"), 1, "stderr"),
            "start --respect-manual without a board": (lambda: self.script("start", "--respect-manual"), 1, "stderr"),
            "--only refused": (only_refused, 1, "stderr"),
            "uninstall-service": (uninstall, 0, "stdout"),
            "install-service without systemd": (no_systemd, 1, "stderr"),
        }
        for name, (run, code, stream) in cases.items():
            with self.subTest(name):
                done = run()
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assert_names_the_py(getattr(done, stream))

    def test_the_stop_failure_names_the_py(self):
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "bot.lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            done = self.script("stop")
            fcntl.flock(lock, fcntl.LOCK_UN)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assert_names_the_py(done.stderr)
        self.assertIn("question-bot.py stop", done.stderr)

    def test_status_lists_not_running_and_each_board(self):
        other = self.new_board("other")
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "bot-boards"), "w") as f:
            f.write(f"{self.board}\n{other}\n")
        done = self.script("status")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["not running", self.board, other])


class Resolution(unittest.TestCase):
    def test_question_bot_resolves_to_the_py_and_the_sh_is_gone(self):
        sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
        try:
            import plugin
        finally:
            sys.path.pop(0)
        self.assertEqual(plugin.script_cmd("question-bot"),
                         [sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "question-bot.py")])
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "question-bot.sh")))


def require_gone(pid):
    """Raises unless `pid` exits within 10 s, so a check that relies on it being gone cannot pass by chance."""
    if not wait_for(lambda: not alive(pid)):
        raise RuntimeError(f"process {pid} outlived SIGKILL")


class OrphanedBot(WrapperCase):
    def test_a_start_after_the_wrapper_was_killed_starts_no_second_bot(self):
        self.assertTrue(self.start().startswith("started (pid"))
        wrapper = int(self.read("bot.pid"))
        os.kill(wrapper, signal.SIGKILL)
        require_gone(wrapper)
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.bots()), 1, self.bots())


class LaunchErrors(WrapperCase):
    def test_a_bot_that_cannot_be_launched_is_logged_with_the_shells_code_and_the_wrapper_keeps_the_lock(self):
        python = os.path.join(self.env["XDG_DATA_HOME"], "code-factory", "bot-venv", "bin", "python")
        cases = {"missing": (os.remove, 127), "not executable": (lambda path: os.chmod(path, 0o644), 126)}
        for name, (break_python, rc) in cases.items():
            with self.subTest(name):
                self.use_bot(COUNTED_BOT)
                self.assertTrue(self.start().startswith("started (pid"))
                wrapper = int(self.read("bot.pid"))
                break_python(python)
                os.kill(self.bots()[-1], signal.SIGTERM)
                line = f"bot exited with {rc}; restarting in 10s"
                self.assertTrue(wait_for(lambda: line in self.read("bot.log"), 20), f"no {line!r} in the log")
                self.assertTrue(alive(wrapper), "the wrapper exited when the bot could not be launched")
                self.assertTrue(self.bot_running())
                self.script("stop")
                self.assertFalse(self.bot_running())


if __name__ == "__main__":
    unittest.main()

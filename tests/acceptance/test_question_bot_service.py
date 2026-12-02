"""`question-bot.sh start`: an installed service this session cannot reach, and `--respect-manual`."""
import fcntl
import os
import stat
import unittest

from test_question_bot_stale import BotCase

UNIT = "code-factory-bot.service"
RESTART = f"systemctl --user restart {UNIT}"
ENABLE = f"systemctl --user enable --now {UNIT}"
STUB = """#!/usr/bin/env bash
echo "$*" >> "$STUB_CALLS"
case $2 in
  show-environment) exit "$STUB_SHOW_ENV" ;;
  is-enabled) exit "$STUB_ENABLED" ;;
  show) [[ -z ${STUB_SHOW_FAIL:-} ]] || exit 1; echo "${STUB_MAINPID:-0}" ;;
  start | restart) echo "logged in as stub" >> "$XDG_STATE_HOME/code-factory/bot.log" ;;
esac
"""


class ServiceCase(BotCase):
    def setUp(self):
        super().setUp()
        self.install(os.path.join(self.s.root, "plugin"))
        self.state = os.path.join(self.env["XDG_STATE_HOME"], "code-factory")
        self.calls = os.path.join(self.s.root, "systemctl-calls")
        stub = os.path.join(self.s.root, "bin", "systemctl")
        with open(stub, "w") as f:
            f.write(STUB)
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        self.env.update(STUB_CALLS=self.calls, STUB_SHOW_ENV="0", STUB_ENABLED="0")

    def install_unit(self, reachable, enabled=True):
        unit_file = os.path.join(self.env["XDG_CONFIG_HOME"], "systemd", "user", UNIT)
        os.makedirs(os.path.dirname(unit_file), exist_ok=True)
        open(unit_file, "w").close()
        # Without the unit file, the stop cleanup reaches the bot's own copy instead of the stub.
        self.addCleanup(os.remove, unit_file)
        # An unreachable user manager fails is-enabled too, as a disabled unit does.
        self.env.update(STUB_SHOW_ENV="0" if reachable else "1",
                        STUB_ENABLED="0" if reachable and enabled else "1")

    def bot_running(self):
        try:
            fd = os.open(os.path.join(self.state, "bot.lock"), os.O_RDONLY)
        except FileNotFoundError:
            return False
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return False
        except BlockingIOError:
            return True
        finally:
            os.close(fd)

    def read(self, name):
        try:
            with open(os.path.join(self.state, name)) as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def registered(self):
        return self.read("bot-boards").splitlines()

    def stub_calls(self):
        try:
            with open(self.calls) as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []

    def assert_unreachable(self, done):
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        lines = done.stdout.splitlines()
        shell = [i for i, line in enumerate(lines) if line.startswith("normal-shell:")]
        self.assertEqual(len(shell), 1, done.stdout)
        self.assertEqual(lines[shell[0] + 1].strip(), RESTART, done.stdout)

    def new_board(self, project):
        path = os.path.join(self.s.root, project, "QUESTIONS.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").close()
        return path


class UnreachableService(ServiceCase):
    def test_no_bot_running_exits_4_and_starts_nothing(self):
        self.install_unit(reachable=False)
        done = self.script("start", self.board)
        self.assert_unreachable(done)
        self.assertEqual(self.registered(), [self.board])
        self.assertFalse(self.bot_running())
        self.assertNotIn("--user restart " + UNIT, self.stub_calls())

    def test_stale_bot_running_exits_4_and_leaves_it(self):
        self.assertIn("started", self.start())
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        self.install_unit(reachable=False)
        other = self.new_board("other")
        done = self.script("start", other)
        self.assert_unreachable(done)
        self.assertEqual(set(self.registered()), {self.board, other})
        self.assertTrue(self.bot_running())
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))

    def test_matching_bot_running_is_reported_before_the_probe(self):
        self.assertIn("started", self.start())
        self.install_unit(reachable=False)
        self.assertIn("running", self.start())

    def test_forget_with_boards_left_exits_4_and_starts_nothing(self):
        other = self.new_board("other")
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "bot-boards"), "w") as f:
            f.write(f"{self.board}\n{other}\n")
        self.install_unit(reachable=False)
        done = self.script("forget", self.board)
        self.assert_unreachable(done)
        self.assertEqual(self.registered(), [other])
        self.assertFalse(self.bot_running())


class ReachableService(ServiceCase):
    def test_disabled_unit_starts_own_copy(self):
        self.install_unit(reachable=True, enabled=False)
        out = self.start()
        self.assertTrue(out.startswith("started (pid"), out)

    def test_enabled_unit_restarts_through_systemctl(self):
        self.install_unit(reachable=True)
        out = self.start()
        self.assertTrue(out.startswith("started by systemd"), out)
        self.assertIn("--user restart " + UNIT, self.stub_calls())
        self.assertFalse(self.bot_running())

    def assert_enable_requested(self, done):
        self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
        lines = done.stdout.splitlines()
        needs = [i for i, line in enumerate(lines) if line.startswith("needs-you:")]
        self.assertEqual(len(needs), 1, done.stdout)
        self.assertEqual(lines[needs[0] + 1].strip(), ENABLE, done.stdout)
        self.assertNotIn("normal-shell:", done.stdout)
        self.assertTrue(self.bot_running())

    def unit_runs_the_bot(self):
        self.env["STUB_MAINPID"] = self.read("bot.pid").strip()

    def assert_replaced_by_own_copy(self, done, old_sig):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("started (pid"), done.stdout)
        self.assertNotIn("needs-you:", done.stdout)
        self.assertNotEqual(self.read("bot.signature"), old_sig)
        self.assertTrue(self.bot_running())
        self.assertEqual([c for c in self.stub_calls() if " restart " in f" {c} " or " enable " in f" {c} "], [])

    def test_disabled_unit_with_a_mismatched_unit_bot_running_exits_5_with_the_enable_command(self):
        self.install_unit(reachable=True, enabled=False)
        self.start()
        self.unit_runs_the_bot()
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        done = self.script("start", self.new_board("other"))
        self.assert_enable_requested(done)
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))
        self.assertNotIn("--user restart " + UNIT, self.stub_calls())

    def test_disabled_unit_with_a_changed_bot_tree_exits_5_with_the_enable_command(self):
        self.install_in_repo()
        self.install_unit(reachable=True, enabled=False)
        self.start()
        self.unit_runs_the_bot()
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        self.s.commit(self.s.code, "bot/run.py", "# v2\n", "bot change")
        self.assert_enable_requested(self.script("start", self.board))
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))

    def test_disabled_unit_with_a_mismatched_own_copy_replaces_it(self):
        self.install_unit(reachable=True, enabled=False)
        self.start()
        sig = self.read("bot.signature")
        self.env["STUB_MAINPID"] = "0"
        self.assert_replaced_by_own_copy(self.script("start", self.new_board("other")), sig)

    def test_disabled_unit_whose_main_process_is_not_the_bot_replaces_the_own_copy(self):
        self.install_unit(reachable=True, enabled=False)
        self.start()
        sig = self.read("bot.signature")
        self.env["STUB_MAINPID"] = str(os.getpid())
        self.assert_replaced_by_own_copy(self.script("start", self.new_board("other")), sig)

    def test_failed_main_process_query_exits_1_and_stops_nothing(self):
        self.install_unit(reachable=True, enabled=False)
        self.start()
        self.unit_runs_the_bot()
        self.env["STUB_SHOW_FAIL"] = "1"
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        done = self.script("start", self.new_board("other"))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("main process", done.stderr)
        self.assertNotIn("needs-you:", done.stdout)
        self.assertTrue(self.bot_running())
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))

    def test_inside_the_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command(self):
        self.install_unit(reachable=True)
        self.env["INVOCATION_ID"] = "unit-start"
        self.addCleanup(self.env.pop, "INVOCATION_ID")
        self.start()
        self.unit_runs_the_bot()
        done = self.script("start", self.new_board("other"))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(RESTART, done.stderr)
        self.assertNotIn("needs-you:", done.stdout + done.stderr)
        self.assertNotIn("cannot reach", done.stdout + done.stderr)
        self.assertTrue(self.bot_running())


class RespectManual(ServiceCase):
    def project(self, front_matter, name="proj"):
        path = self.new_board(name)
        if front_matter is not None:
            with open(os.path.join(os.path.dirname(path), "PROJECT.md"), "w") as f:
                f.write(f"---\nslug: proj\n{front_matter}---\n\n# Proj\n")
        return path

    def test_manual_skips_from_the_boards_directory(self):
        cwd = os.path.join(self.s.root, "cwd")
        os.makedirs(cwd)
        with open(os.path.join(cwd, "PROJECT.md"), "w") as f:
            f.write("---\nquestionBot: auto\n---\n")
        board = self.project("questionBot: manual   # the owner runs it\n")
        done = self.script("start", "--respect-manual", board, cwd=cwd)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped", done.stdout)
        self.assertNotIn(board, self.registered())
        self.assertFalse(self.bot_running())

    def test_not_manual_starts(self):
        cwd = os.path.join(self.s.root, "cwd")
        os.makedirs(cwd)
        with open(os.path.join(cwd, "PROJECT.md"), "w") as f:
            f.write("---\nquestionBot: manual\n---\n")
        cases = {
            "auto": ("questionBot: auto\n", ["--respect-manual"]),
            "no PROJECT.md": (None, ["--respect-manual"]),
            "no field": ("driveOnAnswer: false\n", ["--respect-manual"]),
            "manual without the option": ("questionBot: manual\n", []),
        }
        for i, (name, (front_matter, option)) in enumerate(cases.items()):
            with self.subTest(name):
                board = self.project(front_matter, f"proj{i}")
                done = self.script("start", *option, board, cwd=cwd)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(done.stdout.startswith("started"), done.stdout)

    def test_option_without_board_is_usage_error(self):
        done = self.script("start", "--respect-manual")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("usage:", done.stderr)


class Usage(ServiceCase):
    def test_usage_is_the_whole_header_comment(self):
        with open(os.path.join(self.plugin, "scripts", "question-bot.sh")) as f:
            lines = f.read().splitlines()[1:]
        end = next(i for i, line in enumerate(lines) if not line.startswith("#"))
        header = [line[2:] if line.startswith("# ") else line[1:] for line in lines[:end]]
        done = self.script()
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stderr.splitlines(), header)
        self.assertIn("--respect-manual", done.stderr)
        self.assertRegex(done.stderr, r"\b4 ")


if __name__ == "__main__":
    unittest.main()

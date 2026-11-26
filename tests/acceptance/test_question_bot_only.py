"""`question-bot.sh start --only`: serve one named board for a run, leaving the registry alone."""
import os
import signal
import subprocess
import time
import unittest

from test_question_bot_service import RESTART, UNIT, ServiceCase

FAKE_BOT = '#!/bin/bash\nprintf "%s\\n" "${@:2}" > "$BOT_ARGS"\necho "logged in as test"\nexec sleep 300\n'


class OnlyCase(ServiceCase):
    def setUp(self):
        super().setUp()
        self.args_file = os.path.join(self.s.root, "bot-args")
        self.env["BOT_ARGS"] = self.args_file
        fake = os.path.join(self.env["XDG_DATA_HOME"], "code-factory", "bot-venv", "bin", "python")
        with open(fake, "w") as f:
            f.write(FAKE_BOT)
        self.other = self.new_board("other")
        self.gone = os.path.join(self.s.root, "gone", "QUESTIONS.md")
        os.makedirs(self.state, exist_ok=True)
        self.write_registry([self.board, self.other, self.gone])

    def write_registry(self, paths):
        with open(os.path.join(self.state, "bot-boards"), "w") as f:
            f.write("".join(p + "\n" for p in paths))

    def served(self):
        with open(self.args_file) as f:
            return f.read().splitlines()

    def only(self, *args):
        return self.script("start", *args)

    def manual_board(self, manual):
        board = self.new_board("manual" if manual else "auto")
        with open(os.path.join(os.path.dirname(board), "PROJECT.md"), "w") as f:
            f.write("---\nquestionBot: manual\n---\n" if manual else "---\nquestionBot: auto\n---\n")
        return board


class OnlyServesOneBoard(OnlyCase):
    def test_serves_the_named_board_and_leaves_the_registry_byte_identical(self):
        self.assertIn(self.gone, self.registered())
        self.assertFalse(os.path.exists(self.gone))
        before = self.read("bot-boards")
        done = self.only("--only", self.other)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.served(), [self.other])
        self.assertEqual(self.read("bot-boards"), before)

    def test_an_unregistered_board_is_not_added(self):
        extra = self.new_board("extra")
        before = self.read("bot-boards")
        done = self.only("--only", extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.served(), [extra])
        self.assertEqual(self.read("bot-boards"), before)

    def test_replaces_a_running_bot_and_a_plain_start_goes_back_to_every_board(self):
        every = sorted([self.board, self.other])
        self.assertIn("started", self.start())
        self.assertEqual(self.served(), every)
        all_pid = self.read("bot.pid")

        with self.subTest("--only replaces the bot serving every board"):
            self.assertEqual(self.only("--only", self.other).returncode, 0)
            only_pid = self.read("bot.pid")
            self.assertNotEqual(only_pid, all_pid)
            self.assertEqual(self.served(), [self.other])

        with self.subTest("the same --only board reports running and keeps the pid"):
            again = self.only("--only", self.other)
            self.assertIn("running", again.stdout)
            self.assertEqual(self.read("bot.pid"), only_pid)

        with self.subTest("a different --only board replaces the bot"):
            self.assertEqual(self.only("--only", self.board).returncode, 0)
            self.assertNotEqual(self.read("bot.pid"), only_pid)
            self.assertEqual(self.served(), [self.board])

        with self.subTest("a plain start serves every registered board again"):
            self.assertIn("started", self.start())
            self.assertEqual(self.served(), every)


class OnlyRun(OnlyCase):
    def end_by_dying(self):
        os.killpg(int(self.read("bot.pid")), signal.SIGKILL)
        for _ in range(50):
            if not self.bot_running():
                return
            time.sleep(0.1)
        self.fail("the bot did not die")

    def test_a_manager_auto_start_leaves_an_only_bot_alone(self):
        third = self.new_board("third")
        self.assertEqual(self.only("--only", self.other).returncode, 0)
        pid = self.read("bot.pid")
        self.assertNotIn(third, self.registered())

        with self.subTest("another board is registered and skipped, naming the served board"):
            done = self.only("--respect-manual", third)
            self.assertEqual(done.returncode, 0, done.stderr)
            skipped = [line for line in done.stdout.splitlines() if line.startswith("skipped:")]
            self.assertEqual(len(skipped), 1, done.stdout)
            self.assertIn(self.other, skipped[0])
            self.assertEqual(self.read("bot.pid"), pid)
            self.assertEqual(self.served(), [self.other])
            self.assertEqual(self.stub_calls(), [])
            self.assertIn(third, self.registered())

        with self.subTest("the served board reports running"):
            done = self.only("--respect-manual", self.other)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("running", done.stdout)
            self.assertNotIn("skipped:", done.stdout)
            self.assertEqual(self.read("bot.pid"), pid)

    def test_the_deferral_makes_no_systemctl_call(self):
        self.assertEqual(self.only("--only", self.other).returncode, 0)
        self.install_unit(reachable=True)
        done = self.only("--respect-manual", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped:", done.stdout)
        self.assertEqual(self.stub_calls(), [])

    def test_a_plain_start_through_the_service_ends_the_run(self):
        self.assertEqual(self.only("--only", self.other).returncode, 0)
        self.install_unit(reachable=True)
        self.assertTrue(self.only(self.board).stdout.startswith("started by systemd"))
        done = self.only("--respect-manual", self.board)
        self.assertTrue(done.stdout.startswith("started by systemd"), done.stdout)

    def test_a_bot_started_by_run_after_an_only_bot_died_is_not_deferred_to(self):
        self.assertEqual(self.only("--only", self.other).returncode, 0)
        self.end_by_dying()
        service = subprocess.Popen(["bash", os.path.join(self.plugin, "scripts", "question-bot.sh"), "run"],
                                   env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   start_new_session=True)
        self.addCleanup(service.wait)
        self.addCleanup(os.killpg, service.pid, signal.SIGKILL)
        for _ in range(50):
            if self.bot_running():
                break
            time.sleep(0.1)
        self.assertTrue(self.bot_running())
        done = self.only("--respect-manual", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("skipped:", done.stdout)

    def test_the_deferral_ends_with_the_only_run(self):
        third = self.new_board("third")
        ends = {
            "plain start": lambda: self.assertEqual(self.only(third).returncode, 0),
            "plain start without a board": lambda: self.assertEqual(self.script("start").returncode, 0),
            "forget": lambda: self.assertEqual(self.script("forget", self.board).returncode, 0),
            "stop": lambda: self.assertEqual(self.script("stop").returncode, 0),
            "the bot dying": self.end_by_dying,
        }
        for name, end in ends.items():
            with self.subTest(name):
                self.write_registry([self.board, self.other, self.gone])
                self.assertEqual(self.only("--only", self.other).returncode, 0)
                self.assertEqual(self.served(), [self.other])
                end()
                done = self.only("--respect-manual", self.board)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertNotIn("skipped:", done.stdout)
                self.assertEqual(self.served(), sorted([self.board, self.other]) + ([third] if name == "plain start" else []))

    def test_a_plain_start_that_finds_the_only_bot_running_ends_the_run(self):
        self.write_registry([self.other])
        self.assertEqual(self.only("--only", self.other).returncode, 0)
        pid = self.read("bot.pid")
        self.assertIn("running", self.only(self.other).stdout)
        self.assertEqual(self.read("bot.pid"), pid)
        done = self.only("--respect-manual", self.board)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("skipped:", done.stdout)
        self.assertNotEqual(self.read("bot.pid"), pid)
        self.assertEqual(self.served(), sorted([self.board, self.other]))


class OnlyOptions(OnlyCase):
    def test_respect_manual_skips_a_manual_project_in_either_order(self):
        manual = self.manual_board(True)
        before = self.read("bot-boards")
        for args in (("--respect-manual", "--only"), ("--only", "--respect-manual")):
            with self.subTest(args=args):
                done = self.only(*args, manual)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("skipped", done.stdout)
                self.assertFalse(self.bot_running())
                self.assertEqual(self.read("bot-boards"), before)

    def test_respect_manual_starts_a_non_manual_project_in_either_order(self):
        auto = self.manual_board(False)
        before = self.read("bot-boards")
        for args in (("--respect-manual", "--only"), ("--only", "--respect-manual")):
            with self.subTest(args=args):
                self.assertEqual(self.only("--only", self.other).returncode, 0)
                done = self.only(*args, auto)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(self.served(), [auto])
                self.assertEqual(self.read("bot-boards"), before)

    def test_without_a_board_path_is_a_usage_error(self):
        for args in (("--only",), ("--only", "--respect-manual"), ("--respect-manual", "--only")):
            with self.subTest(args=args):
                done = self.only(*args)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn("usage:", done.stderr)
                self.assertFalse(self.bot_running())

    def test_missing_board_file_fails_and_starts_nothing(self):
        before = self.read("bot-boards")
        done = self.only("--only", self.gone)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(self.bot_running())
        self.assertEqual(self.read("bot-boards"), before)


class OnlyWithService(OnlyCase):
    def assert_refused(self, reachable, enabled):
        self.assertIn("started", self.start())
        self.write_registry([self.board, self.other, self.gone])
        before = self.read("bot-boards")
        self.install_unit(reachable, enabled)
        done = self.only("--only", self.other)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("uninstall-service", done.stderr)
        self.assertEqual(self.stub_calls(), [])
        self.assertTrue(self.bot_running())
        self.assertEqual(self.read("bot-boards"), before)

    def test_refused_with_an_enabled_unit(self):
        self.assert_refused(reachable=True, enabled=True)

    def test_refused_with_a_disabled_unit(self):
        self.assert_refused(reachable=True, enabled=False)

    def test_refused_with_an_unreachable_manager(self):
        self.assert_refused(reachable=False, enabled=False)

    def test_a_manual_project_skips_before_the_refusal(self):
        manual = self.manual_board(True)
        self.install_unit(reachable=True)
        done = self.only("--respect-manual", "--only", manual)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped", done.stdout)
        self.assertEqual(self.stub_calls(), [])

    def test_a_plain_start_still_restarts_the_service(self):
        self.install_unit(reachable=True)
        done = self.only(self.board)
        self.assertTrue(done.stdout.startswith("started by systemd"), done.stdout)
        self.assertIn("--user restart " + UNIT, self.stub_calls())
        self.assertNotIn(RESTART, done.stderr)


if __name__ == "__main__":
    unittest.main()

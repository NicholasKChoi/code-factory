"""`question-bot.sh start --only`: serve one named board for a run, leaving the registry alone."""
import os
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
        before = self.read("bot-boards")
        done = self.only("--only", self.other)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.served(), [self.other])
        self.assertEqual(self.read("bot-boards"), before)
        self.assertIn(self.gone, self.registered())

    def test_an_unregistered_board_is_not_added(self):
        extra = self.new_board("extra")
        before = self.read("bot-boards")
        done = self.only("--only", extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.served(), [extra])
        self.assertEqual(self.read("bot-boards"), before)

    def test_replaces_a_running_bot_and_a_plain_start_goes_back_to_every_board(self):
        self.assertIn("started", self.start())
        self.assertEqual(self.served(), sorted([self.board, self.other]))
        all_pid = self.read("bot.pid")

        self.assertEqual(self.only("--only", self.other).returncode, 0)
        only_pid = self.read("bot.pid")
        self.assertNotEqual(only_pid, all_pid)
        self.assertEqual(self.served(), [self.other])

        again = self.only("--only", self.other)
        self.assertIn("running", again.stdout)
        self.assertEqual(self.read("bot.pid"), only_pid)

        self.assertEqual(self.only("--only", self.board).returncode, 0)
        self.assertNotEqual(self.read("bot.pid"), only_pid)
        self.assertEqual(self.served(), [self.board])

        self.assertIn("started", self.start())
        self.assertEqual(self.served(), sorted([self.board, self.other]))


class OnlyOptions(OnlyCase):
    def test_respect_manual_skips_a_manual_project_in_either_order(self):
        manual = self.manual_board(True)
        before = self.read("bot-boards")
        for args in (("--respect-manual", "--only"), ("--only", "--respect-manual")):
            done = self.only(*args, manual)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("skipped", done.stdout)
            self.assertFalse(self.bot_running())
            self.assertEqual(self.read("bot-boards"), before)

    def test_respect_manual_starts_a_non_manual_project_in_either_order(self):
        auto = self.manual_board(False)
        before = self.read("bot-boards")
        for args in (("--respect-manual", "--only"), ("--only", "--respect-manual")):
            done = self.only(*args, auto)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(self.served(), [auto])
            self.assertEqual(self.read("bot-boards"), before)

    def test_without_a_board_path_is_a_usage_error(self):
        for args in (("--only",), ("--only", "--respect-manual"), ("--respect-manual", "--only")):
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
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        before = self.read("bot-boards")
        self.install_unit(reachable, enabled)
        done = self.only("--only", self.other)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("uninstall-service", done.stderr)
        self.assertNotIn("normal-shell:", done.stdout)
        self.assertEqual(self.stub_calls(), [])
        self.assertTrue(self.bot_running())
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))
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

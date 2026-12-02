"""`question-bot.sh start` leaves its own-copy path alone when the systemd probe does not apply."""
import unittest

from test_question_bot_service import UNIT, ServiceCase


class ProbeDoesNotApply(ServiceCase):
    def test_disabled_unit_with_stale_bot_running_exits_5_and_leaves_it(self):
        self.assertIn("started", self.start())
        pid, sig = self.read("bot.pid"), self.read("bot.signature")
        self.install_unit(reachable=True, enabled=False)
        other = self.new_board("other")
        done = self.script("start", other)
        self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
        self.assertIn("needs-you:", done.stdout)
        self.assertNotIn("normal-shell:", done.stdout)
        self.assertTrue(self.bot_running())
        self.assertEqual((self.read("bot.pid"), self.read("bot.signature")), (pid, sig))
        self.assertNotIn("--user restart " + UNIT, self.stub_calls())

    def test_inside_the_unit_start_ignores_an_unreachable_manager(self):
        self.install_unit(reachable=False)
        self.env["INVOCATION_ID"] = "unit-run"
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("started (pid"), done.stdout)
        self.assertTrue(self.bot_running())
        self.assertEqual(self.stub_calls(), [])

    def test_no_unit_file_starts_own_copy_though_the_manager_is_unreachable(self):
        self.env.update(STUB_SHOW_ENV="1", STUB_ENABLED="1")
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("started (pid"), done.stdout)
        self.assertTrue(self.bot_running())


if __name__ == "__main__":
    unittest.main()

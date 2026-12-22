"""`question-bot.py start` rewrites an installed unit whose ExecStart runs this plugin's removed
question-bot.sh on every start path, inside the unit too, but not on the exits that come before it; the
rewrite keeps the unit's PATH, and a failed daemon-reload puts the old unit back."""
import os
import sys
import unittest

from botfakes import UNIT
from test_question_bot_service import ServiceCase

OLD_UNIT = """# Written by code-factory scripts/question-bot.sh install-service; rerun it after moving the plugin.
[Unit]
Description=code-factory Discord question bot
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
Environment="PATH=/usr/bin:/bin"
ExecStart=/bin/bash {script} run
Restart=always
RestartSec=10
KillMode=process

[Install]
WantedBy=default.target
"""
RELOAD = "--user daemon-reload"
PY_EXEC = "ExecStart={python} {plugin}/scripts/question-bot.py run"


class UnitCase(ServiceCase):
    def setUp(self):
        super().setUp()
        self.unit_file = os.path.join(self.env["XDG_CONFIG_HOME"], "systemd", "user", UNIT)
        self.old_script = os.path.join(self.plugin, "scripts", "question-bot.sh")

    def write_unit(self, text, enabled=True, reachable=True):
        os.makedirs(os.path.dirname(self.unit_file), exist_ok=True)
        with open(self.unit_file, "w") as f:
            f.write(text)
        self.addCleanup(lambda: os.path.exists(self.unit_file) and os.remove(self.unit_file))
        self.env.update(STUB_SHOW_ENV="0" if reachable else "1",
                        STUB_ENABLED="0" if reachable and enabled else "1")
        return text

    def stale(self, **kwargs):
        return self.write_unit(OLD_UNIT.format(script=self.old_script), **kwargs)

    def unit_text(self):
        with open(self.unit_file) as f:
            return f.read()

    def reloads(self):
        return self.stub_calls().count(RELOAD)

    def clear_calls(self):
        if os.path.exists(self.calls):
            os.remove(self.calls)

    def assert_untouched(self, before):
        self.assertEqual(self.unit_text(), before)
        self.assertEqual(self.reloads(), 0, self.stub_calls())


class StaleUnitRows(UnitCase):
    def test_a_stale_unit_is_rewritten_and_reloaded_before_the_restart_once(self):
        before = self.stale()
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("started by systemd"), done.stdout)
        text = self.unit_text()
        self.assertNotEqual(text, before)
        lines = text.splitlines()
        exec_start = [line for line in lines if line.startswith("ExecStart=")]
        self.assertEqual(exec_start,
                         [f"ExecStart={sys.executable} {self.plugin}/scripts/question-bot.py run"])
        for key in ("Restart=always", "RestartSec=10", "KillMode=process", "WantedBy=default.target",
                    "Type=simple", "[Unit]", "[Service]", "[Install]"):
            self.assertIn(key, lines)
        if self.env["PATH"] == "/usr/bin:/bin":
            raise RuntimeError("the test PATH must differ from the stale unit's")
        self.assertIn('Environment="PATH=/usr/bin:/bin"', lines)
        self.assertIn("question-bot.py install-service", lines[0])
        calls = self.stub_calls()
        self.assertEqual(calls.count(RELOAD), 1, calls)
        self.assertLess(calls.index(RELOAD), calls.index(f"--user restart {UNIT}"), calls)

        again = self.script("start", self.board)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(self.unit_text(), text)
        self.assertEqual(self.reloads(), 1, self.stub_calls())

    def test_a_stale_unit_with_an_unreachable_manager_exits_4_and_writes_nothing(self):
        before = self.stale(reachable=False)
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 4, done.stdout + done.stderr)
        lines = done.stdout.splitlines()
        shell = [i for i, line in enumerate(lines) if line.startswith("normal-shell:")]
        self.assertEqual(len(shell), 1, done.stdout)
        command = lines[shell[0] + 1].split()
        self.assertEqual(command, ["python3", os.path.join(self.plugin, "scripts", "question-bot.py"),
                                   "install-service"])
        self.assert_untouched(before)
        self.assertFalse(self.bot_running())

    def test_a_unit_that_is_not_this_plugins_removed_script_is_left_alone(self):
        foreign = os.path.join(self.s.root, "elsewhere", "scripts", "question-bot.sh")
        cases = {
            "this plugin's question-bot.sh, present": (OLD_UNIT.format(script=self.old_script), True),
            "a foreign plugin's question-bot.sh, missing": (OLD_UNIT.format(script=foreign), False),
            "an empty unit file": ("", False),
        }
        for name, (text, present) in cases.items():
            with self.subTest(name):
                self.clear_calls()
                if present:
                    with open(self.old_script, "w") as f:
                        f.write("# old\n")
                try:
                    before = self.write_unit(text)
                    done = self.script("start", self.board)
                    self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                    self.assertTrue(done.stdout.startswith("started by systemd"), done.stdout)
                    self.assert_untouched(before)
                finally:
                    if present:
                        os.remove(self.old_script)

    def test_no_unit_file_creates_none(self):
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(os.path.exists(self.unit_file))
        self.assertEqual(self.reloads(), 0)
        self.assertTrue(done.stdout.startswith("started (pid"), done.stdout)
        self.wrappers.append(int(self.read("bot.pid")))

    def test_respect_manual_on_a_manual_project_skips_without_touching_a_stale_unit(self):
        board = self.new_board("manual")
        with open(os.path.join(os.path.dirname(board), "PROJECT.md"), "w") as f:
            f.write("---\nquestionBot: manual\n---\n")
        before = self.stale()
        done = self.script("start", "--respect-manual", board)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("skipped:"), done.stdout)
        self.assert_untouched(before)


class RewriteOnEveryStartPath(UnitCase):
    def test_a_start_inside_the_unit_with_a_mismatched_bot_rewrites_and_exits_1_without_a_restart(self):
        self.assertTrue(self.start().startswith("started (pid"))
        pid = self.read("bot.pid")
        before = self.stale()
        self.env["INVOCATION_ID"] = "unit-start"
        done = self.script("start", self.new_board("other"))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(f"runs inside the service {UNIT}; to replace the bot run: systemctl --user restart {UNIT}",
                      done.stderr)
        self.assertNotEqual(self.unit_text(), before)
        self.assertIn(PY_EXEC.format(python=sys.executable, plugin=self.plugin), self.unit_text().splitlines())
        self.assertEqual(self.reloads(), 1, self.stub_calls())
        self.assertNotIn(f"--user restart {UNIT}", self.stub_calls())
        self.assertEqual(self.read("bot.pid"), pid)
        self.assertTrue(self.bot_running())

    def test_forget_with_a_board_left_rewrites(self):
        other = self.new_board("other")
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "bot-boards"), "w") as f:
            f.write(f"{self.board}\n{other}\n")
        before = self.stale()
        done = self.script("forget", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.registered(), [other])
        self.assertNotEqual(self.unit_text(), before)
        self.assertIn(f"ExecStart={sys.executable} {self.plugin}/scripts/question-bot.py run",
                      self.unit_text().splitlines())
        self.assertEqual(self.reloads(), 1, self.stub_calls())

    def test_a_running_matching_bot_still_gets_the_unit_rewritten(self):
        self.assertTrue(self.start().startswith("started (pid"))
        pid = self.read("bot.pid")
        before = self.stale()
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, f"running (pid {pid.strip()}), 1 board(s)\n")
        self.assertEqual(self.read("bot.pid"), pid)
        self.assertNotEqual(self.unit_text(), before)
        self.assertEqual(self.reloads(), 1, self.stub_calls())


class RewriteDetails(UnitCase):
    def assert_rewritten(self, done):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(PY_EXEC.format(python=sys.executable, plugin=self.plugin), self.unit_text().splitlines())

    def test_a_unit_naming_the_plugin_through_a_symlink_is_rewritten_and_reloaded(self):
        link = os.path.join(self.s.root, "plugin-link")
        os.symlink(self.plugin, link)
        self.write_unit(OLD_UNIT.format(script=os.path.join(link, "scripts", "question-bot.sh")))
        self.assert_rewritten(self.script("start", self.board))
        self.assertEqual(self.reloads(), 1, self.stub_calls())

    def test_a_stale_unit_without_a_path_line_gets_the_current_path(self):
        text = OLD_UNIT.format(script=self.old_script).replace('Environment="PATH=/usr/bin:/bin"\n', "")
        if "Environment=" in text:
            raise RuntimeError("the stale unit still has an Environment line")
        self.write_unit(text)
        self.assert_rewritten(self.script("start", self.board))
        self.assertIn(f'Environment="PATH={self.env["PATH"]}"', self.unit_text().splitlines())

    def test_a_failed_reload_puts_the_stale_unit_back_and_the_next_start_retries(self):
        before = self.stale()
        self.env["STUB_RELOAD_FAIL"] = "1"
        done = self.script("start", self.board)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("systemctl --user daemon-reload failed", done.stderr)
        self.assertEqual(self.unit_text(), before)
        self.assertEqual([c for c in self.stub_calls() if c.split()[1] in ("start", "restart")], [])
        self.assertFalse(self.bot_running())

        del self.env["STUB_RELOAD_FAIL"]
        self.clear_calls()
        self.assert_rewritten(self.script("start", self.board))
        self.assertEqual(self.reloads(), 1, self.stub_calls())


class ExitsBeforeTheRewrite(UnitCase):
    def test_starts_that_start_no_bot_leave_the_unit_alone(self):
        def only():
            return self.script("start", "--only", self.board)

        def no_settings():
            os.remove(self.env["CODE_FACTORY_DISCORD_ENV"])
            return self.script("start", self.board)

        def no_boards():
            os.makedirs(self.state, exist_ok=True)
            open(os.path.join(self.state, "bot-boards"), "w").close()
            return self.script("start")

        cases = {"--only refused": (only, "uninstall-service"),
                 "no registered boards": (no_boards, "no boards registered"),
                 "no settings": (no_settings, "no settings at")}
        for name, (run, said) in cases.items():
            with self.subTest(name):
                self.clear_calls()
                before = self.stale()
                done = run()
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertIn(said, done.stderr)
                self.assert_untouched(before)


if __name__ == "__main__":
    unittest.main()

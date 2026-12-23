"""scripts/run-command.py: becomes the command (same pid), and its resolution through plugin.script_cmd."""
import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import plugin  # noqa: E402

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "run-command.py")


class RunCommandTest(ScratchCase):
    def start(self, *args, env=None):
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.s.code, env=env or self.s.env,
                              capture_output=True, text=True, timeout=TIMEOUT)

    def test_the_command_keeps_the_parent_of_the_script_it_replaced(self):
        proc = subprocess.Popen([sys.executable, SCRIPT, self.s.code, "echo $PPID"], cwd=self.s.code,
                                env=self.s.env, stdout=subprocess.PIPE, text=True)
        out, _ = proc.communicate(timeout=TIMEOUT)
        self.assertEqual(int(out), os.getpid())

    def test_the_command_is_the_same_process_after_a_shell_setup_ran(self):
        with open(os.path.join(self.s.factory, "REPO.md")) as f:
            text = f.read()
        self.assertIn('shellSetup: ""', text)
        self.assertNotIn("CF_PROBE", self.s.env)
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write(text.replace('shellSetup: ""', 'shellSetup: "export CF_PROBE=1"'))
        proc = subprocess.Popen([sys.executable, SCRIPT, self.s.code, "echo $$ $CF_PROBE"], cwd=self.s.code,
                                env=self.s.env, stdout=subprocess.PIPE, text=True)
        out, _ = proc.communicate(timeout=TIMEOUT)
        self.assertEqual(out.split(), [str(proc.pid), "1"])

    def test_a_locate_failure_is_the_exit_code_of_the_script(self):
        outside = os.path.join(self.s.root, "outside")
        os.mkdir(outside)
        env = {**self.s.env, "GIT_CEILING_DIRECTORIES": self.s.root}
        located = subprocess.run(plugin.script_cmd("locate"), cwd=outside, env=env, capture_output=True,
                                 timeout=TIMEOUT)
        self.assertGreater(located.returncode, 0)
        done = self.start(outside, "echo ran", env=env)
        self.assertEqual(done.returncode, located.returncode)
        self.assertEqual(done.stdout, "")


class ScriptCmdTest(unittest.TestCase):
    def test_run_resolves_to_run_command_py(self):
        self.assertEqual(plugin.script_cmd("run"), [sys.executable, SCRIPT])


if __name__ == "__main__":
    unittest.main()

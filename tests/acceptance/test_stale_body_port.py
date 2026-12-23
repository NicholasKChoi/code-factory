"""scripts/stale-body.py as the plugin ships it: resolved by script_cmd, and runnable by its shebang."""
import importlib.util
import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")


class ShippedScriptTest(unittest.TestCase):
    def test_script_cmd_resolves_stale_body_to_the_python_script(self):
        spec = importlib.util.spec_from_file_location("plugin", os.path.join(SCRIPTS, "plugin.py"))
        plugin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plugin)
        cmd = plugin.script_cmd("stale-body", "open", "/p")
        self.assertEqual(cmd, [sys.executable, os.path.join(SCRIPTS, "stale-body.py"), "open", "/p"])
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "stale-body.sh")))

    def test_script_runs_directly_through_its_shebang_and_exits_2_on_a_usage_error(self):
        path = os.path.join(SCRIPTS, "stale-body.py")
        self.assertTrue(os.access(path, os.X_OK))
        done = subprocess.run([path, "frobnicate"], capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 2)


if __name__ == "__main__":
    unittest.main()

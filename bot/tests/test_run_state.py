import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

BOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, BOT)
import intake  # noqa: E402

# run.py imports discord at module level; a stub keeps this test independent of discord.py.
PROBE = ("import sys; from unittest import mock; sys.modules['discord'] = mock.MagicMock(); "
         "import os, run; print(os.path.expanduser(run.STATE_DIR))")


class RunStateDirTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def run_state_dir(self, env):
        full = {k: v for k, v in os.environ.items() if k != "XDG_STATE_HOME"}
        full.update(env)
        out = subprocess.run([sys.executable, "-c", PROBE], cwd=self.dir, env={**full, "PYTHONPATH": BOT},
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()

    def test_state_dir_follows_xdg_state_home_else_home_like_intake(self):
        home = os.path.join(self.dir, "home")
        xdg = os.path.join(self.dir, "xdg")
        default = os.path.join(home, ".local", "state", "code-factory")
        cases = (("set", {"XDG_STATE_HOME": xdg}, os.path.join(xdg, "code-factory")),
                 ("empty", {"XDG_STATE_HOME": ""}, default),
                 ("unset", {}, default))
        for name, env, want in cases:
            with self.subTest(name):
                self.assertEqual(self.run_state_dir({"HOME": home, **env}), want)
                with mock.patch.dict(os.environ, {"HOME": home, **env}):
                    if not env:
                        os.environ.pop("XDG_STATE_HOME", None)
                    self.assertEqual(intake.state_dir(), want)


if __name__ == "__main__":
    unittest.main()

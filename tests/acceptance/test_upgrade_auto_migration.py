import glob
import os
import re
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

STATE_VERSION = os.path.join(PLUGIN_ROOT, "scripts", "state-version.py")


class UpgradeAutoMigration(unittest.TestCase):
    def setUp(self):
        found = glob.glob(os.path.join(PLUGIN_ROOT, "migrations", "007-upgrade-auto.*"))
        self.assertEqual(len(found), 1, found)
        self.migration = found[0]

    def test_listed_as_optional_one_version_below(self):
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            template = f.read()
        below = int(os.path.basename(self.migration)[:3]) - 1
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "REPO.md"), "w") as f:
                f.write(re.sub(r"(?m)^stateVersion:.*$", f"stateVersion: {below}", template))
            done = subprocess.run([sys.executable, STATE_VERSION, tmp], capture_output=True, text=True,
                                  timeout=TIMEOUT)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(f"{os.path.realpath(self.migration)} optional", done.stdout.splitlines())

    def test_headers_in_first_five_lines(self):
        with open(self.migration) as f:
            head = [line.strip() for line in f.read().splitlines()[:5]]
        self.assertIn("required: no", head)
        self.assertIn("unattended: yes", head)


if __name__ == "__main__":
    unittest.main()

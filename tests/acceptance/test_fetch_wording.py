import glob
import os
import re
import unittest

from fixture import PLUGIN_ROOT

DIRS = ("agents", "commands", "pipelines", "references")
GIT_FETCH = re.compile(r"`(git\b[^`]*?\bfetch\b[^`]*)`")


class FetchWordingTest(unittest.TestCase):
    def fetch_commands(self):
        found = []
        for d in DIRS:
            for path in sorted(glob.glob(os.path.join(PLUGIN_ROOT, d, "**", "*.md"), recursive=True)):
                with open(path) as f:
                    found += [(os.path.relpath(path, PLUGIN_ROOT), m.group(1))
                              for m in GIT_FETCH.finditer(f.read())]
        return found

    def test_every_git_fetch_command_skips_auto_maintenance(self):
        found = self.fetch_commands()
        self.assertGreaterEqual(len(found), 3, found)
        for path, command in found:
            with self.subTest(path=path, command=command):
                self.assertIn("--no-auto-maintenance", command)
                self.assertTrue(command.startswith("git fetch"), command)


if __name__ == "__main__":
    unittest.main()

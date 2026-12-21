import glob
import os
import re
import unittest

from fixture import PLUGIN_ROOT

DIRS = ("agents", "commands", "pipelines", "references")
INLINE_FETCH = re.compile(r"`([^`\n]*\bgit\b[^`\n]*\bfetch\b[^`\n]*)`")
FENCED_FETCH = re.compile(r"^\s*(?:\$ )?(.*\bgit\b.*\bfetch\b.*)$")


def fetch_commands_in(text):
    """Every `git ... fetch` command in text, from the `git` onward: inline spans and fenced lines."""
    found = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        spans = [m.group(1) for m in INLINE_FETCH.finditer(line)]
        if fenced:
            m = FENCED_FETCH.match(line)
            spans = [m.group(1)] if m else []
        found += [span[re.search(r"\bgit\b", span).start():] for span in spans]
    return found


class FetchWordingTest(unittest.TestCase):
    def fetch_commands(self):
        found = []
        for d in DIRS:
            for path in sorted(glob.glob(os.path.join(PLUGIN_ROOT, d, "**", "*.md"), recursive=True)):
                with open(path) as f:
                    found += [(os.path.relpath(path, PLUGIN_ROOT), c) for c in fetch_commands_in(f.read())]
        return found

    def test_every_git_fetch_command_skips_auto_maintenance(self):
        found = self.fetch_commands()
        # A floor so a broken extractor cannot pass vacuously; run step 0's fetch moved into reconcile.py.
        self.assertGreaterEqual(len(found), 2, found)
        for path, command in found:
            with self.subTest(path=path, command=command):
                self.assertIn("--no-auto-maintenance", command)
                self.assertTrue(command.startswith("git fetch"), command)

    def test_scan_finds_fenced_and_prefixed_commands(self):
        text = "prose `cd x && git fetch origin` and `checkout.sh fetch b`\n```bash\n$ git fetch origin\n```\n"
        self.assertEqual(fetch_commands_in(text), ["git fetch origin", "git fetch origin"])


if __name__ == "__main__":
    unittest.main()

"""`required-checks.py` prints the names REPO.md autoMerge.requiredChecks requires, or fails closed."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "required-checks.py")
CONFIG = 5
HEAD = "---\nhost: github.com\n"
TAIL = "  method: squash\nbabysit: true\n---\n\n# Repo notes\n"


def repo_md(block):
    """A front matter whose autoMerge block holds `block` between maxMergeRisk and method."""
    return HEAD + "autoMerge:\n  maxMergeRisk: high\n  requireChecks: true\n" + block + TAIL


class RequiredChecksTest(unittest.TestCase):
    def setUp(self):
        self.factory = tempfile.mkdtemp(prefix="cf-required-checks-")
        self.addCleanup(shutil.rmtree, self.factory, ignore_errors=True)

    def run_script(self, text):
        path = os.path.join(self.factory, "REPO.md")
        if text is None:
            if os.path.exists(path):
                os.remove(path)
        else:
            with open(path, "w") as f:
                f.write(text)
        return subprocess.run(["python3", SCRIPT, self.factory], capture_output=True, text=True, timeout=TIMEOUT)

    def test_forms_read_as_lists(self):
        cases = [
            # name, REPO.md text, names printed
            ("absent key", repo_md(""), []),
            ("absent autoMerge block", HEAD + "babysit: true\n---\n", []),
            ("empty flow list", repo_md("  requiredChecks: []\n"), []),
            ("bare key with no items", repo_md("  requiredChecks:\n"), []),
            ("flow list with a quoted name holding a space and a comma",
             repo_md('  requiredChecks: [ci, "e2e / chrome, linux", \'lint\']\n'),
             ["ci", "e2e / chrome, linux", "lint"]),
            ("block list", repo_md("  requiredChecks:\n    - ci\n                # note\n    - 'e2e / chrome'\n"),
             ["ci", "e2e / chrome"]),
            ("trailing comments", repo_md("  requiredChecks: [ci, e2e]   # must run\n"), ["ci", "e2e"]),
            ("block list item comment", repo_md("  requiredChecks:   # names\n    - ci  # the workflow\n"), ["ci"]),
            ("a requiredChecks line outside autoMerge", HEAD + "autoMerge:\n  method: squash\nother:\n"
             "  requiredChecks: [ci]\n---\n", []),
        ]
        for name, text, names in cases:
            with self.subTest(name):
                done = self.run_script(text)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), names)
                self.assertEqual(done.stderr, "")

    def test_malformed_values_exit_the_config_code(self):
        cases = [
            # name, REPO.md text (None: no REPO.md), text stderr must name
            ("scalar", repo_md("  requiredChecks: ci\n"), "ci"),
            ("quoted scalar", repo_md('  requiredChecks: "ci"\n'), '"ci"'),
            ("unclosed bracket", repo_md("  requiredChecks: [ci, e2e\n"), "[ci, e2e"),
            ("unclosed quote", repo_md('  requiredChecks: [ci, "e2e]\n'), '[ci, "e2e]'),
            ("empty flow item", repo_md("  requiredChecks: [ci,, e2e]\n"), "[ci,, e2e]"),
            ("empty quoted item", repo_md('  requiredChecks: [ci, ""]\n'), '[ci, ""]'),
            ("empty block item", repo_md("  requiredChecks:\n    - ci\n    -\n"), "-"),
            ("nested flow item", repo_md("  requiredChecks: [[ci]]\n"), "[[ci]]"),
            ("map", repo_md("  requiredChecks: {ci: true}\n"), "{ci: true}"),
            ("block map item", repo_md("  requiredChecks:\n    name: ci\n"), "name: ci"),
            ("block item at the key's indent", repo_md("  requiredChecks:\n  - ci\n"), "- ci"),
            ("tab-indented block item", repo_md("  requiredChecks:\n\t- ci\n"), "- ci"),
            ("autoMerge with a value", HEAD + "autoMerge: {requiredChecks: [ci]}\n---\n", "autoMerge: {"),
            ("missing REPO.md", None, "REPO.md"),
        ]
        for name, text, found in cases:
            with self.subTest(name):
                done = self.run_script(text)
                self.assertEqual(done.returncode, CONFIG, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertIn("autoMerge.requiredChecks", done.stderr)
                self.assertIn(found, done.stderr)

    def test_usage(self):
        for args in ([], ["a", "b"], [""]):
            with self.subTest(args=args):
                done = subprocess.run(["python3", SCRIPT, *args], capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertIn("usage: required-checks.py <factory-dir>", done.stderr)


if __name__ == "__main__":
    unittest.main()

import ast
import os
import re
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "code-repo.py")

# argv: scripts dir, a directory outside any git repo. Prints the exception class name each caller raises.
CALLERS = r"""
import sys
sys.path.insert(0, sys.argv[1])
import link
import reconcile
outside = sys.argv[2]
for name, call in (("link", lambda: link.code_repo(outside)),
                   ("reconcile", lambda: reconcile.fetch_tip(outside, "main"))):
    try:
        print(name, "returned", repr(call()))
    except Exception as err:
        print(name, "raised", type(err).__name__, err)
"""


class OutsideCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.outside = os.path.join(self.s.root, "outside")
        os.mkdir(self.outside)
        self.s.env["GIT_CEILING_DIRECTORIES"] = self.s.root


class CodeRepoCase(OutsideCase):
    def code_repo(self, path):
        return self.s.run("scripts/code-repo.py", path, cwd=self.outside)

    def header_exit_code(self):
        with open(SCRIPT) as f:
            header = ast.get_docstring(ast.parse(f.read()))
        found = re.findall(r"(?m)^Exit (\d+):", header)
        self.assertEqual(len(found), 1)
        return int(found[0])

    def test_a_path_outside_any_repo_or_missing_prints_nothing_and_fails_with_gits_error(self):
        for path in (self.outside, os.path.join(self.outside, "missing")):
            with self.subTest(path=path):
                done = self.code_repo(path)
                self.assertEqual(done.stdout, "")
                self.assertIn("fatal:", done.stderr)
                self.assertNotEqual(done.returncode, 0)

    def test_the_header_exit_line_names_the_code_of_the_failing_run(self):
        done = self.code_repo(self.outside)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(self.header_exit_code(), done.returncode)

    def test_config_wins_over_the_common_dir_parent(self):
        elsewhere = os.path.join(self.s.root, "elsewhere")
        self.s.git("config", "code-factory.repo", elsewhere)
        done = self.code_repo(self.s.code)
        self.assertEqual((done.returncode, done.stdout), (0, elsewhere + "\n"))

    def test_a_main_checkout_and_a_linked_worktree_print_the_main_checkout(self):
        linked = os.path.join(self.s.root, "linked")
        self.s.git("worktree", "add", "-q", "-b", "side", linked)
        sub = os.path.join(self.s.code, "sub")
        os.mkdir(sub)
        for path in (self.s.code, linked, sub):
            with self.subTest(path=path):
                done = self.code_repo(path)
                self.assertEqual((done.returncode, done.stdout), (0, self.s.code + "\n"))

    def test_script_is_a_python3_file_run_without_the_exec_bit(self):
        with open(SCRIPT) as f:
            text = f.read()
        doc = ast.get_docstring(ast.parse(text))
        self.assertTrue(text.startswith("#!/usr/bin/env python3\n"))
        self.assertIn("code-repo.py", doc)
        self.assertNotIn("code-repo.sh", doc)
        self.assertFalse(os.stat(SCRIPT).st_mode & 0o111, "scripts/code-repo.py has an exec bit")
        done = self.code_repo(self.s.code)
        self.assertEqual((done.returncode, done.stdout), (0, self.s.code + "\n"))


class CallerCase(OutsideCase):
    def test_locate_exits_non_zero_and_prints_no_state_dir(self):
        done = self.s.run("scripts/locate.sh", cwd=self.outside)
        self.assertEqual(done.stdout, "")
        self.assertNotEqual(done.returncode, 0)

    def test_allow_exits_non_zero_and_writes_no_settings_file(self):
        done = self.s.run("scripts/allow.sh", self.outside, cwd=self.s.root)
        self.assertNotEqual(done.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.outside, ".claude")))

    def test_link_and_reconcile_raise_instead_of_returning_a_result_for_dot(self):
        done = subprocess.run(
            [sys.executable, "-c", CALLERS, os.path.join(PLUGIN_ROOT, "scripts"), self.outside],
            cwd=self.outside, env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
        lines = done.stdout.splitlines()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(lines), 2, done.stdout)
        self.assertTrue(lines[0].startswith("link raised Exit"), lines[0])
        self.assertTrue(lines[1].startswith("reconcile raised ReadFailed code-repo.py: "), lines[1])


if __name__ == "__main__":
    unittest.main()

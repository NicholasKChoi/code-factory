import os
import shutil
import subprocess
import unittest

from fixture import TIMEOUT, ScratchCase

STATE_BRANCH = "code-factory-state"


class InitStateTest(ScratchCase):
    with_state = False

    def init(self, check=True):
        return self.s.run("scripts/init-state.py", self.s.factory, check=check)

    def test_new_state_dir(self):
        out = self.init().stdout
        self.assertTrue(out.startswith(f"created: {self.s.factory} ({STATE_BRANCH}, new)"), out)
        with open(os.path.join(self.s.factory, ".gitignore")) as f:
            self.assertEqual(f.read(), "worktrees/\nscratch/\nscratch-*/\n")
        self.assertEqual(self.s.git("config", "code-factory.repo", cwd=self.s.factory), self.s.code)

    def test_scratch_dirs_are_ignored_at_any_depth_but_scratch_named_files_are_not(self):
        self.init()
        ignored = ["scratch/a", "scratch-implementer-X-1/a", "projects/p/scratch/a",
                   "projects/p/scratch-implementer-X-1/a"]
        kept = ["tickets/X-1-scratch-and-clean.md", "scratch.md", "my-scratch/a"]
        for path in ignored + kept:
            with self.subTest(path=path):
                done = subprocess.run(["git", "check-ignore", "-q", path], cwd=self.s.factory, env=self.s.env,
                                      capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual(done.returncode, 0 if path in ignored else 1, done.stdout)

    def test_second_run_reports_exists_and_keeps_one_exclude_entry(self):
        self.init()
        out = self.init().stdout
        self.assertTrue(out.startswith("exists:"), out)
        with open(os.path.join(self.s.code, ".git", "info", "exclude")) as f:
            self.assertEqual(f.read().splitlines().count("/.claude/code-factory/"), 1)

    def test_exclude_file_with_non_utf8_bytes_still_gets_the_entry_once(self):
        exclude = os.path.join(self.s.code, ".git", "info", "exclude")
        with open(exclude, "wb") as f:
            f.write(b"caf\xe9.txt\n")
        self.init()
        self.init()
        with open(exclude, "rb") as f:
            self.assertEqual(f.read(), b"caf\xe9.txt\n/.claude/code-factory/\n")

    def test_state_branch_on_origin_is_cloned_from_origin(self):
        self.init()
        self.s.commit(self.s.factory, "REPO.md", "x\n", "state")
        self.s.git("push", "-q", "origin", STATE_BRANCH, cwd=self.s.factory)
        shutil.rmtree(self.s.factory)
        out = self.init().stdout
        self.assertTrue(out.startswith("cloned:"), out)
        self.assertIn("from origin", out)

    def test_local_state_branch_only_is_cloned_with_code_origin_url(self):
        self.s.git("branch", STATE_BRANCH)
        out = self.init().stdout
        self.assertTrue(out.startswith("cloned:"), out)
        self.assertIn("from the local branch", out)
        self.assertEqual(
            self.s.git("remote", "get-url", "origin", cwd=self.s.factory),
            self.s.git("remote", "get-url", "origin"),
        )
        self.assertEqual(self.s.git("remote", "get-url", "origin"), self.s.origin)

    def test_failed_clone_ends_with_gits_exit_status_and_no_cloned_line(self):
        self.s.git("branch", STATE_BRANCH)
        real = shutil.which("git", path=self.s.env["PATH"])
        stub = os.path.join(self.s.root, "bin", "git")
        with open(stub, "w") as f:
            f.write(f'#!/bin/bash\nif [ "$1" = clone ]; then echo "fatal: stub" >&2; exit 7; fi\nexec {real} "$@"\n')
        os.chmod(stub, 0o755)
        done = self.init(check=False)
        self.assertEqual(done.returncode, 7, done.stderr)
        self.assertNotIn("cloned:", done.stdout)
        self.assertFalse(os.path.exists(self.s.factory))

    def test_state_dir_that_is_a_worktree(self):
        self.s.git("worktree", "add", "-q", "-b", STATE_BRANCH, self.s.factory, "main")
        self.assertTrue(os.path.isfile(os.path.join(self.s.factory, ".git")))
        done = self.init(check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(done.stdout.startswith("worktree:"), done.stdout)


if __name__ == "__main__":
    unittest.main()

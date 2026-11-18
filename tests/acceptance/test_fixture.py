import os
import subprocess
import unittest
from unittest import mock

from fixture import Scratch, ScratchCase

LEAKED = {
    "CODE_FACTORY_DIR": "/leaked/dir",
    "CODE_FACTORY_LOCK_OWNER": "leaked-owner",
    "CODE_FACTORY_DRIVE_PASS": "1",
    "CODE_FACTORY_LOCK_LEASE": "5",
}


class EnvTest(ScratchCase):
    def sh(self, command, **kw):
        return self.s.run("scripts/run.sh", self.s.code, command, **kw)

    def test_env_points_under_root(self):
        env = self.s.env
        for var in ("XDG_STATE_HOME", "GIT_CONFIG_GLOBAL", "TMPDIR"):
            self.assertTrue(env[var].startswith(self.s.root + os.sep), var)
        self.assertTrue(env["PATH"].startswith(os.path.join(self.s.root, "bin") + ":"))
        self.assertEqual(env["GIT_CONFIG_NOSYSTEM"], "1")

    def test_global_git_name_is_the_scratch_one(self):
        out = self.sh("git config --global user.name", check=True).stdout.strip()
        self.assertEqual(out, "Scratch Tester")

    def test_parent_factory_vars_do_not_leak(self):
        with mock.patch.dict(os.environ, LEAKED):
            s = Scratch(with_state=False)
        self.addCleanup(s.cleanup)
        self.assertEqual(s.run("scripts/locate.sh", check=True).stdout.strip(),
                         os.path.join(s.code, ".claude", "code-factory"))
        probe = 'echo "[$CODE_FACTORY_LOCK_OWNER][$CODE_FACTORY_DRIVE_PASS][$CODE_FACTORY_LOCK_LEASE]"'
        out = s.run("scripts/run.sh", s.code, probe, check=True).stdout.strip()
        self.assertEqual(out, "[][][]")

    def test_parent_timeout_vars_do_not_leak(self):
        timeouts = {"CODE_FACTORY_FETCH_TIMEOUT": "7", "CODE_FACTORY_PUSH_TIMEOUT": "9"}
        for var, value in timeouts.items():
            with self.subTest(var=var), mock.patch.dict(os.environ, {var: value}):
                s = Scratch(with_state=False)
                self.addCleanup(s.cleanup)
                self.assertNotIn(var, s.env)

    def test_per_call_env_is_merged_over_scratch_env(self):
        out = self.sh('echo "$ADDED"; echo "$PATH"', env={"ADDED": "seen"}, check=True)
        added, path = out.stdout.splitlines()
        self.assertEqual(added, "seen")
        self.assertTrue(path.startswith(os.path.join(self.s.root, "bin") + ":"))

    def test_gh_is_a_stub_until_rewritten(self):
        self.assertEqual(self.sh("gh pr list").returncode, 1)
        self.s.stub_gh(stdout="42", code=3)
        done = self.sh("gh pr list")
        self.assertEqual((done.stdout.strip(), done.returncode), ("42", 3))


class LayoutTest(unittest.TestCase):
    def make(self, **kw):
        s = Scratch(**kw)
        self.addCleanup(s.cleanup)
        return s

    def test_with_state_layout(self):
        s = self.make()
        self.assertEqual(s.git("rev-list", "--count", "main", cwd=s.origin), "1")
        self.assertEqual(s.git("remote", "get-url", "origin"), s.origin)
        self.assertEqual(s.git("branch", "--show-current", cwd=s.factory), "code-factory-state")
        self.assertEqual(s.git("remote", "get-url", "origin", cwd=s.factory), s.origin)
        self.assertEqual(s.git("config", "code-factory.repo", cwd=s.factory), s.code)
        self.assertEqual(s.git("ls-remote", "--heads", "origin", "code-factory-state"), "")
        with open(os.path.join(s.factory, "REPO.md")) as f:
            repo_md = f.read()
        self.assertIn("\nbaseBranch: main\n", repo_md)
        self.assertIn("\nworktreeRoot: worktrees ", repo_md)
        rows = s.run("scripts/graph.sh", os.path.join(s.project, "TASK-GRAPH.md"), "list", "id",
                     check=True).stdout
        self.assertEqual(rows.strip(), "")

    def test_without_state_stops_after_code(self):
        s = self.make(with_state=False)
        self.assertTrue(os.path.isdir(os.path.join(s.code, ".git")))
        self.assertFalse(os.path.exists(s.factory))
        self.assertFalse(os.path.exists(s.project))

    def test_bin_and_tmp_exist_in_both_modes(self):
        for with_state in (True, False):
            s = self.make(with_state=with_state)
            for name in ("bin", "tmp"):
                self.assertTrue(os.path.isdir(os.path.join(s.root, name)), (with_state, name))

    def test_cleanup_removes_root(self):
        s = Scratch(with_state=False)
        self.assertTrue(os.path.isdir(s.root))
        s.cleanup()
        self.assertFalse(os.path.exists(s.root))


class RunTest(ScratchCase):
    with_state = False

    def test_run_is_text_mode_in_code_by_default(self):
        done = self.s.run("scripts/run.sh", ".", "pwd", check=True)
        self.assertIsInstance(done.stdout, str)
        self.assertEqual(done.stdout.strip(), self.s.code)

    def test_check_raises_on_nonzero_exit(self):
        self.assertEqual(self.s.run("scripts/run.sh", ".", "exit 3").returncode, 3)
        with self.assertRaises(subprocess.CalledProcessError):
            self.s.run("scripts/run.sh", ".", "exit 3", check=True)

    def test_run_applies_a_timeout(self):
        with mock.patch("fixture.TIMEOUT", 0.2):
            with self.assertRaises(subprocess.TimeoutExpired):
                self.s.run("scripts/run.sh", ".", "exec sleep 5")

    def test_state_helpers_raise_without_state_before_running_anything(self):
        calls = []
        with mock.patch("subprocess.run", side_effect=lambda *a, **k: calls.append(a)):
            with self.assertRaisesRegex(RuntimeError, "no state"):
                self.s.add_row(id="X-1")
            with self.assertRaisesRegex(RuntimeError, "no state"):
                self.s.legacy_worktree("feat")
        self.assertEqual(calls, [])
        self.assertFalse(os.path.exists(self.s.factory))


class StateHelpersTest(ScratchCase):
    def test_add_row_is_visible_to_graph_get(self):
        self.s.add_row(id="T-1", title="t", branch="t-1-x", status="in_progress")
        out = self.s.run("scripts/graph.sh", os.path.join(self.s.project, "TASK-GRAPH.md"),
                         "get", "T-1", check=True).stdout
        self.assertIn("branch=t-1-x", out)
        self.assertIn("status=in_progress", out)

    def test_legacy_worktree_named_branch(self):
        path = self.s.legacy_worktree("feat-a")
        self.assertEqual(path, os.path.join(self.s.factory, "worktrees", "feat-a"))
        self.assertTrue(os.path.isfile(os.path.join(path, ".git")))
        self.assertEqual(self.s.git("branch", "--show-current", cwd=path), "feat-a")

    def test_legacy_worktree_detached(self):
        path = self.s.legacy_worktree(None)
        self.assertEqual(path, os.path.join(self.s.factory, "worktrees", "scratch-legacy"))
        self.assertTrue(os.path.isfile(os.path.join(path, ".git")))
        self.assertEqual(self.s.git("branch", "--show-current", cwd=path), "")


if __name__ == "__main__":
    unittest.main()

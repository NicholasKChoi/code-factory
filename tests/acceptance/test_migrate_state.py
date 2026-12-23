"""scripts/migrate-state.py beyond its model: each pre-move git failure, the mount-table check, an unlink
that fails in process, exact output paths, the code repo's other worktrees, and migration 001 end to end."""
import ast
import contextlib
import errno
import glob
import importlib.util
import io
import os
import shutil
import subprocess
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase
from test_state_clone_migration import FakePlugin

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "migrate-state.py")
BRANCH = "code-factory-state"
NEVER = "__never__"


def load_script():
    spec = importlib.util.spec_from_file_location("migrate_state", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normal_shell_lines(state_dir, script=SCRIPT):
    return (f"normal-shell: the sandbox mounts {state_dir}/.git read-only; run from a shell outside Claude Code:\n"
            f"  python3 '{os.path.realpath(script)}' '{state_dir}'\n")


class MigrateCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.dir = os.path.join(self.s.root, "state")
        self.admin = os.path.join(self.s.code, ".git", "worktrees", "state")
        self.log = os.path.join(self.s.root, "git-calls.log")

    def make_worktree(self, path=None, branch=BRANCH):
        path = path or self.dir
        self.s.git("worktree", "add", "-q", "-b", branch, path)
        with open(os.path.join(path, "notes.md"), "w") as f:
            f.write("uncommitted\n")
        with open(os.path.join(path, ".git")) as f:
            self.original = f.read()
        return path

    def run_script(self, *args, env=None, cwd=None, script=SCRIPT):
        return self.s.run(script, *args, env=env, cwd=cwd)

    def git_stub(self, fail=NEVER):
        """PATH with a `git` that logs each call's arguments and exits 7 on a call matching the bash case
        pattern `fail` (matched against ` <args> `); every other call runs the real git."""
        stub_dir = os.path.join(self.s.root, "stub")
        os.makedirs(stub_dir, exist_ok=True)
        path = os.path.join(stub_dir, "git")
        with open(path, "w") as f:
            f.write(f"#!/bin/bash\nprintf '%s\\n' \"$*\" >> '{self.log}'\n"
                    f"case \" $* \" in {fail}) exit 7 ;; esac\nexec '{shutil.which('git')}' \"$@\"\n")
        os.chmod(path, 0o755)
        return {"PATH": stub_dir + os.pathsep + self.s.env["PATH"]}

    def git_rc(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, *args], capture_output=True, env=self.s.env,
                              timeout=TIMEOUT).returncode

    def git_calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return f.read().splitlines()

    def mount_table(self, *points, field=5):
        path = os.path.join(self.s.root, "mountinfo")
        with open(path, "w") as f:
            f.write("22 1 8:1 / / rw,relatime shared:1 - ext4 /dev/sda1 rw\n")
            for point in points:
                fields = ["36", "35", "98:0", "/", "/mnt", "rw,noatime", "master:1", "-", "ext4", "/dev/sdb", "rw"]
                fields[field - 1] = point.replace(" ", "\\040")
                f.write(" ".join(fields) + "\n")
        return {"CODE_FACTORY_MOUNTINFO": path}

    def assert_unchanged(self, state_dir=None):
        state_dir = state_dir or self.dir
        git_file = os.path.join(state_dir, ".git")
        self.assertTrue(os.path.isfile(git_file))
        with open(git_file) as f:
            self.assertEqual(f.read(), self.original)
        self.assertEqual(glob.glob(os.path.join(state_dir, ".migrate.*")), [])

    def converted(self, state_dir=None, last="removed", branch=BRANCH):
        state_dir = state_dir or self.dir
        gitdir = os.path.join(self.s.code, ".git", "worktrees", os.path.basename(state_dir))
        tail = f"removed: {gitdir}" if last == "removed" else f"cleanup: run from a normal shell: rm -rf '{gitdir}'"
        return f"migrated: {state_dir} ({branch}, now a clone)\n?? notes.md\n{tail}\n"


class FailClosedTest(MigrateCase):
    def test_each_pre_move_git_failure_stops_the_run_with_the_old_git_file_in_place(self):
        rows = [
            ("clone", True, '*" clone -q --no-checkout "*'),
            ("remote set-url with an origin", True, '*" remote set-url origin "*'),
            ("remote remove with no origin", False, '*" remote remove origin "*'),
            ("config of the branch remote", True, f'*" config branch.{BRANCH}.remote origin "*'),
            ("config of the branch merge", True, f'*" config branch.{BRANCH}.merge "*'),
        ]
        self.make_worktree()
        self.s.git("remote", "rename", "origin", "kept")
        for name, origin, fail in rows:
            with self.subTest(name):
                if origin:
                    self.s.git("remote", "rename", "kept", "origin")
                done = self.run_script(self.dir, env=self.git_stub(fail))
                if origin:
                    self.s.git("remote", "rename", "origin", "kept")
                self.assertEqual(done.returncode, 7, done.stderr)
                self.assertEqual(done.stdout, "")
                self.assert_unchanged()
                self.assertTrue(os.path.isdir(self.admin))

    def test_a_failing_fetch_after_the_move_leaves_exit_and_output_unchanged(self):
        missing = os.path.join(self.s.root, "missing.git")
        self.s.git("remote", "set-url", "origin", missing)
        self.make_worktree()
        done = self.run_script(self.dir, env=self.git_stub())
        self.assertTrue(any(call.endswith("fetch -q origin") for call in self.git_calls()))
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, self.converted(), ""))
        self.assertEqual(self.s.git("remote", "get-url", "origin", cwd=self.dir), missing)


class MountTest(MigrateCase):
    def test_a_mount_at_the_git_file_exits_3_before_any_git_call(self):
        link = os.path.join(self.s.root, "link-to-migrate-state.py")
        os.symlink(SCRIPT, link)
        rows = [("plain dir", "state", SCRIPT), ("dir with a space", "my state", SCRIPT),
                ("script run through a symlink", "via-link", link)]
        for name, base, script in rows:
            with self.subTest(name):
                state_dir = os.path.join(self.s.root, base)
                self.make_worktree(state_dir, branch=base.replace(" ", "-"))
                env = {**self.mount_table(state_dir + "/.git"), **self.git_stub()}
                done = self.run_script(state_dir, env=env, script=script)
                self.assertEqual(done.returncode, 3, done.stderr)
                self.assertEqual(done.stdout, normal_shell_lines(state_dir))
                self.assertEqual(self.git_calls(), [])
                self.assert_unchanged(state_dir)

    def test_a_mount_point_other_than_the_git_file_converts_normally(self):
        rows = [("a longer path under .git", "{d}/.git/sub", 5), ("the state dir itself", "{d}", 5),
                ("the path with a trailing space", "{d}/.git ", 5), ("the path in field 4", "{d}/.git", 4)]
        for name, point, field in rows:
            with self.subTest(name):
                state_dir = os.path.join(self.s.root, name.replace(" ", "-"))
                self.make_worktree(state_dir, branch=name.replace(" ", "-"))
                if os.path.exists(self.log):
                    os.remove(self.log)
                env = {**self.mount_table(point.format(d=state_dir), field=field), **self.git_stub()}
                done = self.run_script(state_dir, env=env)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(done.stdout.startswith(f"migrated: {state_dir} "), done.stdout)
                self.assertTrue(os.path.isdir(os.path.join(state_dir, ".git")))
                self.assertNotEqual(self.git_calls(), [])


class InProcessTest(MigrateCase):
    def test_an_unlink_of_the_git_file_failing_with_ebusy_exits_3(self):
        self.make_worktree()
        module = load_script()
        target = f"{self.dir}/.git"
        real = os.unlink

        def unlink(path, *args, **kwargs):
            if path == target:
                raise OSError(errno.EBUSY, os.strerror(errno.EBUSY), path)
            return real(path, *args, **kwargs)

        out = io.StringIO()
        with mock.patch.dict(os.environ, self.s.env, clear=True), mock.patch.object(module.os, "unlink", unlink), \
                contextlib.redirect_stdout(out):
            code = module.main([self.dir], os.environ)
        self.assertEqual(code, 3)
        self.assertEqual(out.getvalue(), normal_shell_lines(self.dir))
        self.assert_unchanged()

    def test_the_mount_lookup_reads_the_named_table_else_proc_self_mountinfo(self):
        module = load_script()
        path = "/cf/state/.git"
        line = f"36 35 98:0 / {path} rw - ext4 /dev/sdb rw\n"
        named = os.path.join(self.s.root, "table")
        rows = [("variable absent", {}, "/proc/self/mountinfo"),
                ("variable set", {"CODE_FACTORY_MOUNTINFO": named}, named)]
        for name, env, opened in rows:
            with self.subTest(name):
                seen = []

                def fake_open(file, *args, **kwargs):
                    seen.append(file)
                    return io.StringIO(line)

                with mock.patch("builtins.open", fake_open):
                    found = module.is_mount_point(path, env)
                self.assertEqual(seen, [opened])
                self.assertTrue(found)
        missing = {"CODE_FACTORY_MOUNTINFO": os.path.join(self.s.root, "missing")}
        self.assertFalse(module.is_mount_point(path, missing))


class OutputTest(MigrateCase):
    def test_output_names_the_admin_dir_removed_or_left_for_cleanup(self):
        worktrees = os.path.dirname(self.admin)
        self.addCleanup(os.chmod, worktrees, 0o755)
        rows = [("writable .git/worktrees", 0o755, "removed"), ("read-only .git/worktrees", 0o555, "cleanup")]
        for name, mode, last in rows:
            with self.subTest(name):
                state_dir = os.path.join(self.s.root, last)
                self.make_worktree(state_dir, branch=last)
                os.chmod(worktrees, mode)
                done = self.run_script(state_dir)
                os.chmod(worktrees, 0o755)
                self.assertEqual((done.returncode, done.stdout), (0, self.converted(state_dir, last, last)),
                                 done.stderr)
                self.assertTrue(os.path.isdir(os.path.join(state_dir, ".git")))
                self.assertEqual(os.path.isdir(os.path.join(worktrees, last)), last == "cleanup")

    def test_a_relative_argument_is_joined_to_the_current_directory_as_written(self):
        root, code = self.s.root, self.s.code
        os.symlink(code, os.path.join(root, "codelink"))
        rows = [("a .. segment", "s1", "../s1", {}, f"{code}/../s1"),
                ("a symlink", "s2", "../l2", {}, f"{code}/../l2"),
                ("PWD naming the directory through a symlink", "s3", "../s3",
                 {"PWD": os.path.join(root, "codelink")}, f"{root}/codelink/../s3"),
                ("PWD naming another directory", "s4", "../s4", {"PWD": root}, f"{code}/../s4"),
                ("PWD that is relative", "s5", "../s5", {"PWD": "."}, f"{code}/../s5")]
        os.symlink(os.path.join(root, "s2"), os.path.join(root, "l2"))
        for name, base, arg, env, named in rows:
            with self.subTest(name):
                self.make_worktree(os.path.join(root, base), branch=base)
                done = self.run_script(arg, env=env)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines()[0], f"migrated: {named} ({base}, now a clone)")

    def test_the_code_repo_and_its_other_worktree_survive(self):
        side = os.path.join(self.s.root, "side")
        self.s.git("worktree", "add", "-q", "-b", "side", side)
        self.make_worktree()
        done = self.run_script(self.dir)
        self.assertEqual((done.returncode, done.stdout), (0, self.converted()), done.stderr)
        self.assertTrue(os.path.isdir(os.path.join(self.s.code, ".git", "worktrees", "side")))
        self.assertFalse(os.path.exists(self.admin))
        refs = ("main", "side", BRANCH)
        self.assertEqual([self.git_rc(self.s.code, "rev-parse", "--verify", "-q", f"refs/heads/{ref}") for ref in refs],
                         [0] * len(refs))
        for checkout in (self.s.code, side):
            with self.subTest(checkout):
                self.assertEqual(self.git_rc(checkout, "status"), 0)

    def test_init_state_names_the_py_for_a_worktree_state_dir(self):
        self.make_worktree(self.s.factory)
        done = self.s.run("scripts/init-state.sh", self.s.factory)
        self.assertEqual(done.stdout, f"worktree: {self.s.factory} (run migrate-state.py to convert it to a clone)\n")


class MigrationTest(MigrateCase):
    def setUp(self):
        super().setUp()
        self.p = FakePlugin(self, "001-state-clone.sh")
        self.copy = os.path.join(self.p.scripts, "migrate-state.py")
        shutil.copy(SCRIPT, self.copy)
        self.p.stub("code-repo", "py", stdout=self.s.code + "\n")
        self.p.stub("init-state", "py")
        self.make_worktree()

    def test_migration_001_converts_through_the_py_and_runs_its_later_calls(self):
        done = self.p.run(self.dir, env=self.s.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(os.path.isdir(os.path.join(self.dir, ".git")))
        self.assertEqual(self.p.calls(), [f"py code-repo {self.p.root} {self.dir}",
                                          f"py init-state {self.s.code} {self.dir}"])

    def test_migration_001_stops_with_exit_3_and_the_normal_shell_output(self):
        done = self.p.run(self.dir, env={**self.s.env, **self.mount_table(self.dir + "/.git")})
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertEqual(done.stdout, normal_shell_lines(self.dir, self.copy))
        self.assertEqual(self.p.calls(), [])
        self.assert_unchanged()


class ShippedFileTest(unittest.TestCase):
    def test_the_py_replaces_the_sh_and_has_no_exec_bit(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "migrate-state.sh")))
        with open(SCRIPT) as f:
            text = f.read()
        doc = ast.get_docstring(ast.parse(text))
        self.assertTrue(text.startswith("#!/usr/bin/env python3\n"))
        self.assertIn("migrate-state.py", doc)
        self.assertNotIn("migrate-state.sh", doc)
        self.assertFalse(os.stat(SCRIPT).st_mode & 0o111, "scripts/migrate-state.py has an exec bit")


if __name__ == "__main__":
    unittest.main()

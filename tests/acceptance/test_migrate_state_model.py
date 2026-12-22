"""State-machine model of scripts/migrate-state (tests/acceptance/models/migrate-state.json).

The state dir is `<root>/state`, outside the code repo. Every state holds the same state files there: a
tracked README.md with an uncommitted edit, an untracked notes.md, and an untracked worktrees/x/file.txt.
A state is what `<root>/state/.git` is (absent, a worktree's file, or a clone's dir) and what the code repo
around it looks like (origin remote, the worktree's admin dir, whether .git/worktrees is writable).
"""
import glob
import os
import subprocess
import unittest

from fixture import TIMEOUT
from modelcheck import ModelCase

BRANCH = "code-factory-state"
FILES = {"README.md": "scratch\nedited\n", "notes.md": "uncommitted\n",
         os.path.join("worktrees", "x", "file.txt"): "task\n"}


class MigrateStateModel(ModelCase):
    MODEL = "migrate-state"
    with_state = False

    @property
    def dir(self):
        return os.path.join(self.s.root, "state")

    @property
    def admin(self):
        return os.path.join(self.s.code, ".git", "worktrees", "state")

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=TIMEOUT,
                              env=self.s.env)

    def value(self, cwd, *args):
        done = self.git(cwd, *args)
        return done.stdout.rstrip("\n") if done.returncode == 0 else None

    def write_files(self):
        for rel, text in FILES.items():
            path = os.path.join(self.dir, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)

    def intact(self):
        for rel, text in FILES.items():
            path = os.path.join(self.dir, rel)
            if not os.path.isfile(path):
                return False
            with open(path) as f:
                if f.read() != text:
                    return False
        return not glob.glob(os.path.join(self.dir, ".migrate.*"))

    def worktree(self, detached=False):
        if detached:
            self.s.git("worktree", "add", "-q", "--detach", self.dir)
        else:
            self.s.git("worktree", "add", "-q", "-b", BRANCH, self.dir)
        self.write_files()

    def clone(self, origin=True):
        self.s.git("branch", BRANCH)
        self.s.git("clone", "-q", "-b", BRANCH, self.s.code, self.dir)
        if origin:
            self.s.git("remote", "set-url", "origin", self.s.origin, cwd=self.dir)
        else:
            self.s.git("remote", "remove", "origin", cwd=self.dir)
            self.s.git("remote", "remove", "origin")
        self.s.git("config", "code-factory.repo", self.s.code, cwd=self.dir)
        self.write_files()

    def is_worktree(self, origin=True, writable=True, attached=True):
        git_file = os.path.join(self.dir, ".git")
        if not os.path.isfile(git_file):
            return False
        with open(git_file) as f:
            if not f.read().startswith("gitdir: "):
                return False
        worktrees = os.path.dirname(self.admin)
        return (os.path.isdir(self.admin) and self.intact()
                and (self.value(self.s.code, "remote", "get-url", "origin") is not None) == origin
                and os.access(worktrees, os.W_OK) == writable
                and (self.value(self.dir, "symbolic-ref", "--short", "HEAD") == BRANCH) == attached)

    def is_clone(self, origin=True, admin_left=False):
        if not os.path.isdir(os.path.join(self.dir, ".git")) or not self.intact():
            return False
        if origin:
            remote = (self.value(self.dir, "remote", "get-url", "origin") == self.s.origin
                      and self.value(self.dir, "config", f"branch.{BRANCH}.remote") == "origin"
                      and self.value(self.dir, "config", f"branch.{BRANCH}.merge") == f"refs/heads/{BRANCH}")
        else:
            remote = self.value(self.dir, "remote") == ""
        return (remote and os.path.isdir(self.admin) == admin_left
                and self.value(self.dir, "symbolic-ref", "--short", "HEAD") == BRANCH
                and self.value(self.dir, "config", "code-factory.repo") == self.s.code)

    def state_no_git(self):
        self.write_files()

    def state_worktree_origin(self):
        self.worktree()

    def state_worktree_no_origin(self):
        self.s.git("remote", "remove", "origin")
        self.worktree()

    def state_worktree_pinned(self):
        self.worktree()
        worktrees = os.path.dirname(self.admin)
        os.chmod(worktrees, 0o555)
        self.addCleanup(os.chmod, worktrees, 0o755)

    def state_worktree_detached(self):
        self.worktree(detached=True)

    def state_clone_tracking(self):
        self.clone()

    def state_clone_local(self):
        self.clone(origin=False)

    def state_clone_admin_left(self):
        self.clone()
        os.makedirs(self.admin)

    def is_no_git(self):
        return not os.path.lexists(os.path.join(self.dir, ".git")) and self.intact()

    def is_worktree_origin(self):
        return self.is_worktree()

    def is_worktree_no_origin(self):
        return self.is_worktree(origin=False)

    def is_worktree_pinned(self):
        return self.is_worktree(writable=False)

    def is_worktree_detached(self):
        return self.is_worktree(attached=False)

    def is_clone_tracking(self):
        return self.is_clone()

    def is_clone_local(self):
        return self.is_clone(origin=False)

    def is_clone_admin_left(self):
        return self.is_clone(admin_left=True)

    def input_absolute(self):
        return [self.dir], {}

    def input_relative(self):
        return [os.path.join("..", "state")], {}

    def input_no_arg(self):
        return [], {}


if __name__ == "__main__":
    unittest.main()

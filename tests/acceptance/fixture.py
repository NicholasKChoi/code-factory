"""Scratch world for acceptance tests: a code repo, bare origin, and state repo in a temp dir."""
import os
import re
import shlex
import shutil
import stat
import subprocess
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TIMEOUT = 60
WORKTREE_ROOT = "worktrees"
REMOVED_VARS = (
    "CODE_FACTORY_DIR",
    "CODE_FACTORY_LOCK_OWNER",
    "CODE_FACTORY_DRIVE_PASS",
    "CODE_FACTORY_DRIVE_STREAM",
    "CODE_FACTORY_DRIVE_CONTEXT_CAP",
    "CODE_FACTORY_DRIVE_USAGE_CAP",
    "CODE_FACTORY_DRIVE_PROJECT",
    "CODE_FACTORY_DRIVE_PHASE",
    "CODE_FACTORY_LOCK_LEASE",
    "CODE_FACTORY_LOCK_POLL",
    "CODE_FACTORY_FETCH_TIMEOUT",
    "CODE_FACTORY_PUSH_TIMEOUT",
)


def slow_shim(directory, name, args_test):
    """A `name` shim first on the returned PATH. A call whose arguments satisfy the bash test `args_test`
    prints the real command's output, waits a second, then prints more, so a reader that stops after
    the first line makes the shim die of SIGPIPE; any other call runs the real command."""
    real = shutil.which(name)
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, name)
    with open(path, "w") as f:
        f.write(f'#!/bin/bash\nif {args_test}; then\n  {shlex.quote(real)} "$@"\n  sleep 1\n  echo more\n'
                f'else\n  exec {shlex.quote(real)} "$@"\nfi\n')
    os.chmod(path, 0o755)
    return directory + os.pathsep + os.environ["PATH"]


class Scratch:
    def __init__(self, with_state: bool = True):
        self.with_state = with_state
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cf-acceptance-"))
        self.origin = os.path.join(self.root, "origin.git")
        self.code = os.path.join(self.root, "code")
        self.factory = os.path.join(self.code, ".claude", "code-factory")
        self.project = os.path.join(self.factory, "projects", "test")
        for name in ("bin", "tmp", "state"):
            os.mkdir(os.path.join(self.root, name))
        gitconfig = os.path.join(self.root, "gitconfig")
        with open(gitconfig, "w") as f:
            f.write("[user]\n\tname = Scratch Tester\n\temail = scratch@example.invalid\n"
                    "[init]\n\tdefaultBranch = main\n")
        self.env = dict(os.environ)
        for var in REMOVED_VARS:
            self.env.pop(var, None)
        self.env.update({
            "PATH": os.path.join(self.root, "bin") + ":" + os.environ.get("PATH", ""),
            "GIT_CONFIG_GLOBAL": gitconfig,
            "GIT_CONFIG_NOSYSTEM": "1",
            "XDG_STATE_HOME": os.path.join(self.root, "state"),
            "TMPDIR": os.path.join(self.root, "tmp"),
            "CLAUDE_CODE_SESSION_ID": "acceptance-session",
        })
        try:
            self.stub_gh(code=1)
            self._make_code_repo()
            if with_state:
                self._make_state()
        except BaseException:
            self.cleanup()
            raise

    def run(self, path, *args, cwd=None, env=None, check=False):
        merged = dict(self.env)
        if env:
            merged.update(env)
        return subprocess.run(
            ["bash", os.path.join(PLUGIN_ROOT, path), *args],
            cwd=cwd or self.code, env=merged, capture_output=True, text=True,
            timeout=TIMEOUT, check=check,
        )

    def git(self, *args, cwd=None):
        done = subprocess.run(
            ["git", *args], cwd=cwd or self.code, env=self.env, capture_output=True,
            text=True, timeout=TIMEOUT, check=True,
        )
        return done.stdout.strip()

    def commit(self, cwd, path, text, message):
        full = os.path.join(cwd, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
        self.git("add", path, cwd=cwd)
        self.git("commit", "-q", "-m", message, cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd)

    def add_row(self, **cells):
        self._require_state("add_row")
        args = [f"{col}={value}" for col, value in cells.items()]
        self.run("scripts/graph.sh", os.path.join(self.project, "TASK-GRAPH.md"), "add", *args,
                 check=True)

    def stub_gh(self, stdout="", code=0):
        path = os.path.join(self.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n")
            if stdout:
                f.write(f"printf '%s\\n' {shlex.quote(stdout)}\n")
            f.write(f"exit {code}\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def legacy_worktree(self, branch, base="main"):
        self._require_state("legacy_worktree")
        path = os.path.join(self.factory, WORKTREE_ROOT, branch or "scratch-legacy")
        if branch:
            self.git("worktree", "add", "-q", "-b", branch, path, base)
        else:
            self.git("worktree", "add", "-q", "--detach", path, base)
        return path

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _require_state(self, what):
        if not self.with_state:
            raise RuntimeError(f"{what}: this Scratch has no state repo (with_state=False)")

    def _make_code_repo(self):
        self.git("init", "-q", "--bare", "-b", "main", self.origin, cwd=self.root)
        self.git("clone", "-q", self.origin, self.code, cwd=self.root)
        self.commit(self.code, "README.md", "scratch\n", "init")
        self.git("push", "-q", "-u", "origin", "main")

    def _make_state(self):
        self.run("scripts/init-state.sh", self.factory, check=True)
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            repo_md = f.read()
        repo_md = re.sub(r"(?m)^baseBranch:.*$", "baseBranch: main", repo_md)
        repo_md = re.sub(r"(?m)^worktreeRoot:\s*\S+", f"worktreeRoot: {WORKTREE_ROOT}", repo_md)
        with open(os.path.join(self.factory, "REPO.md"), "w") as f:
            f.write(repo_md)
        os.makedirs(self.project)
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"),
                    os.path.join(self.project, "TASK-GRAPH.md"))


class ScratchCase(unittest.TestCase):
    with_state = True

    def setUp(self):
        self.s = Scratch(self.with_state)
        self.addCleanup(self.s.cleanup)

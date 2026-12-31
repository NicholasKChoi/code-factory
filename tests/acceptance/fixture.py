"""Scratch world for acceptance tests: a code repo, bare origin, and state repo in a temp dir."""
import atexit
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TIMEOUT = 60
WORKTREE_ROOT = "worktrees"
REMOVED_VARS = (
    "CLAUDE_CODE_REMOTE",
    "CODE_FACTORY_DIR",
    "CODE_FACTORY_LOCK_OWNER",
    "CODE_FACTORY_DRIVE_PASS",
    "CODE_FACTORY_DRIVE_STREAM",
    "CODE_FACTORY_DRIVE_CONTEXT_CAP",
    "CODE_FACTORY_DRIVE_USAGE_CAP",
    "CODE_FACTORY_DRIVE_PROJECT",
    "CODE_FACTORY_DRIVE_PHASE",
    "CODE_FACTORY_GLOBAL_LEASE",
    "CODE_FACTORY_LOCK_LEASE",
    "CODE_FACTORY_LOCK_POLL",
    "CODE_FACTORY_FETCH_TIMEOUT",
    "CODE_FACTORY_PUSH_TIMEOUT",
    "CODE_FACTORY_QUESTIONS",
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
    """A fresh scratch world per instance. The first instance of each mode in a process builds a
    template (bare origin, clone, init commit, state repo); every instance copies it into its own root
    and rewrites the template root in the files that name it, so tests never share a repo."""

    def __init__(self, with_state: bool = True):
        self.with_state = with_state
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cf-acceptance-"))
        self.origin = os.path.join(self.root, "origin.git")
        self.code = os.path.join(self.root, "code")
        self.factory = os.path.join(self.code, ".claude", "code-factory")
        self.project = os.path.join(self.factory, "projects", "test")
        self.env = dict(os.environ)
        for var in REMOVED_VARS:
            self.env.pop(var, None)
        self.env.update({
            "PATH": os.path.join(self.root, "bin") + ":" + os.environ.get("PATH", ""),
            "GIT_CONFIG_GLOBAL": os.path.join(self.root, "gitconfig"),
            "GIT_CONFIG_NOSYSTEM": "1",
            "XDG_STATE_HOME": os.path.join(self.root, "state"),
            "TMPDIR": os.path.join(self.root, "tmp"),
            "CLAUDE_CODE_SESSION_ID": "acceptance-session",
        })
        try:
            if _building:
                self._build()
            else:
                _template(with_state).copy_to(self.root)
        except BaseException:
            self.cleanup()
            raise

    def _build(self):
        for name in ("bin", "tmp", "state"):
            os.mkdir(os.path.join(self.root, name))
        with open(self.env["GIT_CONFIG_GLOBAL"], "w") as f:
            f.write("[user]\n\tname = Scratch Tester\n\temail = scratch@example.invalid\n"
                    "[init]\n\tdefaultBranch = main\n")
        self.stub_gh(code=1)
        self._make_code_repo()
        if self.with_state:
            self._make_state()

    def run(self, path, *args, cwd=None, env=None, check=False, impl=None, input=None):
        """Runs `path` (relative to the plugin root, or absolute) under `sys.executable` when it ends in
        `.py`, else under bash. `impl` ("py" or "sh") forces the interpreter whatever the extension."""
        if impl not in (None, "py", "sh"):
            raise ValueError(f"impl must be 'py' or 'sh', not {impl!r}")
        interpreter = sys.executable if (impl or ("py" if path.endswith(".py") else "sh")) == "py" else "bash"
        merged = dict(self.env)
        if env:
            merged.update(env)
        return subprocess.run(
            [interpreter, os.path.join(PLUGIN_ROOT, path), *args],
            cwd=cwd or self.code, env=merged, capture_output=True, text=True,
            timeout=TIMEOUT, check=check, input=input,
        )

    @staticmethod
    def old_scripts(commit, repo=PLUGIN_ROOT):
        """The directory holding `scripts/` as at `commit` in `repo`. Extracted once per repo and
        commit in a process, outside every Scratch root, and removed at process exit."""
        if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
            raise ValueError(f"commit must be 7 to 40 lowercase hex digits: {commit!r}")
        key = (os.path.realpath(repo), commit)
        if key not in _old_scripts:
            _old_scripts[key] = _extract_scripts(*key)
        return _old_scripts[key]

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
        self.run("scripts/graph.py", os.path.join(self.project, "TASK-GRAPH.md"), "add", *args,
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
        self.run("scripts/init-state.py", self.factory, check=True)
        with open(os.path.join(PLUGIN_ROOT, "templates", "REPO.md")) as f:
            repo_md = f.read()
        repo_md = re.sub(r"(?m)^baseBranch:.*$", "baseBranch: main", repo_md)
        repo_md = re.sub(r"(?m)^worktreeRoot:\s*\S+", f"worktreeRoot: {WORKTREE_ROOT}", repo_md)
        with open(os.path.join(self.factory, "REPO.md"), "w") as f:
            f.write(repo_md)
        os.makedirs(self.project)
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"),
                    os.path.join(self.project, "TASK-GRAPH.md"))


_building = False
_templates = {}
_old_scripts = {}


def _extract_scripts(repo, commit):
    dest = os.path.realpath(tempfile.mkdtemp(prefix="cf-old-scripts-"))
    atexit.register(shutil.rmtree, dest, ignore_errors=True)
    try:
        archive = subprocess.run(["git", "-C", repo, "archive", commit, "scripts"], capture_output=True,
                                 timeout=TIMEOUT, check=True).stdout
        subprocess.run(["tar", "-x", "-C", dest], input=archive, timeout=TIMEOUT, check=True)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return dest


class _Template:
    """A built Scratch kept for the life of the process, plus the files that contain its root path
    (git configs: origin URLs, code-factory.repo). Every root comes from the same mkdtemp prefix, so
    the replacement keeps byte lengths and is safe in binary files too."""

    def __init__(self, with_state):
        global _building
        _building = True
        try:
            self.scratch = Scratch(with_state)
        finally:
            _building = False
        atexit.register(self.scratch.cleanup)
        self.root = self.scratch.root.encode()
        self.naming = []
        for dirpath, _, files in os.walk(self.scratch.root):
            for name in files:
                path = os.path.join(dirpath, name)
                if not os.path.islink(path):
                    with open(path, "rb") as f:
                        if self.root in f.read():
                            self.naming.append(os.path.relpath(path, self.scratch.root))

    def copy_to(self, root):
        shutil.copytree(self.scratch.root, root, symlinks=True, dirs_exist_ok=True)
        new = root.encode()
        if len(new) != len(self.root):
            raise RuntimeError(f"scratch root {root} differs in length from template {self.scratch.root}")
        for rel in self.naming:
            path = os.path.join(root, rel)
            with open(path, "rb") as f:
                data = f.read()
            with open(path, "wb") as f:
                f.write(data.replace(self.root, new))


def _template(with_state):
    if with_state not in _templates:
        _templates[with_state] = _Template(with_state)
    return _templates[with_state]


class ScratchCase(unittest.TestCase):
    with_state = True

    def setUp(self):
        self.s = Scratch(self.with_state)
        self.addCleanup(self.s.cleanup)

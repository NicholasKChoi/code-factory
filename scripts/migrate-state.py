#!/usr/bin/env python3
"""Converts a state dir that is a git worktree (older init-state.sh) into a standalone clone, in place.
Usage: migrate-state.py <state-dir>
Files in the state dir stay where they are, so uncommitted state and task worktrees under
worktrees/ are untouched; only .git changes from a file into a directory. The clone takes every
commit of the state branch from the code repo, including unpushed ones, and its origin is the code
repo's origin. Removing the old .git/worktrees/<name> entry may need a normal shell; the script says so.
Exit 3, before any change: a sandbox bind-mounts the worktree's .git file read-only, so it cannot be
replaced from inside one; the script prints the command to run from a normal shell instead.
CODE_FACTORY_MOUNTINFO overrides the mount table path (/proc/self/mountinfo) for tests only.
"""
import os
import shutil
import subprocess
import sys
import tempfile

MOUNT_TABLE = "/proc/self/mountinfo"


class GitFailed(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def git(*args):
    """Runs git with stdout and stderr passed through; raises GitFailed on a non-zero exit."""
    sys.stdout.flush()
    done = subprocess.run(["git", *args])
    if done.returncode != 0:
        raise GitFailed(done.returncode)


def git_out(*args):
    done = subprocess.run(["git", *args], stdout=subprocess.PIPE, text=True)
    if done.returncode != 0:
        raise GitFailed(done.returncode)
    return done.stdout.rstrip("\n")


def is_mount_point(path, env):
    """Whether `path` is a mount point in the mount table: field 5 of a line, `\\040` read as a space.
    A table that cannot be read means no mount."""
    try:
        with open(env.get("CODE_FACTORY_MOUNTINFO") or MOUNT_TABLE) as f:
            lines = f.read().splitlines()
    except OSError:
        return False
    for line in lines:
        fields = line.split()
        if len(fields) > 4 and fields[4].replace("\\040", " ") == path:
            return True
    return False


def absolute(arg, env):
    """`arg` joined to the current directory as the shell names it ($PWD when that is the same
    directory), with no symlink or `..` resolved."""
    if arg.startswith("/"):
        return arg
    cwd = env.get("PWD", "")
    try:
        if not (cwd.startswith("/") and os.path.samefile(cwd, ".")):
            cwd = os.getcwd()
    except OSError:
        cwd = os.getcwd()
    return f"{cwd}/{arg}"


def normal_shell(state_dir):
    print(f"normal-shell: the sandbox mounts {state_dir}/.git read-only; run from a shell outside Claude Code:")
    print(f"  python3 '{os.path.realpath(__file__)}' '{state_dir}'")
    return 3


def convert(state_dir, tmp, branch, common_dir, gitdir, url):
    clone = os.path.join(tmp, "clone")
    git("clone", "-q", "--no-checkout", "--single-branch", "-b", branch, common_dir, clone)
    if url:
        git("-C", clone, "remote", "set-url", "origin", url)
        git("-C", clone, "config", f"branch.{branch}.remote", "origin")
        git("-C", clone, "config", f"branch.{branch}.merge", f"refs/heads/{branch}")
    else:
        git("-C", clone, "remote", "remove", "origin")
    try:
        os.unlink(f"{state_dir}/.git")
    except OSError:
        return normal_shell(state_dir)
    try:
        shutil.move(os.path.join(clone, ".git"), f"{state_dir}/.git")
    except OSError as e:
        print(f"migrate-state.py: {e}", file=sys.stderr)
        return 1
    git("-C", state_dir, "reset", "-q")
    git("-C", state_dir, "config", "code-factory.repo", os.path.dirname(common_dir))
    if url:
        subprocess.run(["git", "-C", state_dir, "fetch", "-q", "origin"], stderr=subprocess.DEVNULL)
    print(f"migrated: {state_dir} ({branch}, now a clone)")
    git("-C", state_dir, "status", "--short")
    shutil.rmtree(gitdir, ignore_errors=True)
    if os.path.exists(gitdir):
        print(f"cleanup: run from a normal shell: rm -rf '{gitdir}'")
    else:
        print(f"removed: {gitdir}")
    return 0


def main(argv, env=os.environ):
    if not argv:
        print("usage: migrate-state.py <state-dir>", file=sys.stderr)
        return 1
    state_dir = absolute(argv[0], env)
    if not os.path.isfile(f"{state_dir}/.git"):
        print(f"not a worktree: {state_dir}")
        return 0
    if is_mount_point(f"{state_dir}/.git", env):
        return normal_shell(state_dir)
    try:
        gitdir = git_out("-C", state_dir, "rev-parse", "--path-format=absolute", "--git-dir")
        common_dir = git_out("-C", state_dir, "rev-parse", "--path-format=absolute", "--git-common-dir")
        branch = git_out("-C", state_dir, "symbolic-ref", "--short", "HEAD")
        url = subprocess.run(["git", "-C", common_dir, "remote", "get-url", "origin"], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True).stdout.rstrip("\n")
        try:
            tmp = tempfile.mkdtemp(prefix=".migrate.", dir=state_dir)
        except OSError as e:
            print(f"migrate-state.py: {e}", file=sys.stderr)
            return 1
        try:
            return convert(state_dir, tmp, branch, common_dir, gitdir, url)
        finally:
            sys.stdout.flush()
            shutil.rmtree(tmp, ignore_errors=True)
    except GitFailed as e:
        return e.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

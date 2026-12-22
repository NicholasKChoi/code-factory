#!/usr/bin/env python3
"""Creates (or attaches) the factory state dir for the current repo.
Usage: init-state.py <state-dir> [state-branch]
The state dir is a standalone single-branch clone of an orphan branch, so it shares no history or
files with the code. It is a clone, not a worktree: a worktree's gitdir lives under the code repo's
.git/worktrees/, which sandboxed sessions may not be able to write (issue #24). A clone keeps its
.git inside the state dir. Its origin is the code repo's origin, so pushes share it, and its
config names the code repo (code-factory.repo, read by code-repo.py).
A state dir inside the repo is added to .git/info/exclude so the main checkout never sees it.
"""
import os
import subprocess
import sys


def git(*args, quiet=False, capture=False):
    """Runs git; a failure ends the script with git's exit status."""
    done = subprocess.run(["git", *args], text=True,
                          stdout=subprocess.PIPE if capture else None,
                          stderr=subprocess.DEVNULL if quiet else None)
    if done.returncode != 0:
        sys.exit(done.returncode)
    return done.stdout.rstrip("\n") if capture else ""


def succeeds(*args):
    return subprocess.run(["git", *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def exclude_state_dir(state_dir, repo_root, common_dir):
    if not state_dir.startswith(repo_root + "/"):
        return
    entry = "/" + state_dir[len(repo_root) + 1:] + "/"
    exclude = os.path.join(common_dir, "info", "exclude")
    os.makedirs(os.path.dirname(exclude), exist_ok=True)
    try:
        with open(exclude) as f:
            if entry in f.read().split("\n"):
                return
    except OSError:
        pass
    with open(exclude, "a") as f:
        f.write(entry + "\n")


def origin_url():
    done = subprocess.run(["git", "remote", "get-url", "origin"], text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    return done.stdout.rstrip("\n") if done.returncode == 0 else ""


def track(state_dir, branch):
    git("-C", state_dir, "config", f"branch.{branch}.remote", "origin")
    git("-C", state_dir, "config", f"branch.{branch}.merge", f"refs/heads/{branch}")


def create(state_dir, branch, url, common_dir):
    if url and succeeds("ls-remote", "--exit-code", "--heads", "origin", branch):
        git("clone", "-q", "--single-branch", "-b", branch, url, state_dir)
        print(f"cloned: {state_dir} ({branch} from origin)")
    elif succeeds("show-ref", "--verify", "--quiet", f"refs/heads/{branch}"):
        git("clone", "-q", "--single-branch", "-b", branch, common_dir, state_dir)
        if url:
            git("-C", state_dir, "remote", "set-url", "origin", url)
            track(state_dir, branch)
        else:
            git("-C", state_dir, "remote", "remove", "origin")
        print(f"cloned: {state_dir} ({branch} from the local branch)")
    else:
        git("init", "-q", "-b", branch, state_dir)
        if url:
            git("-C", state_dir, "remote", "add", "origin", url)
            track(state_dir, branch)
        with open(os.path.join(state_dir, ".gitignore"), "w") as f:
            f.write("worktrees/\nscratch/\nscratch-*/\n")
        os.makedirs(os.path.join(state_dir, "projects"), exist_ok=True)
        print(f"created: {state_dir} ({branch}, new)")


def main(argv):
    if not argv:
        print("usage: init-state.py <state-dir> [state-branch]", file=sys.stderr)
        return 1
    state_dir = argv[0]
    branch = argv[1] if len(argv) > 1 else "code-factory-state"
    if not state_dir.startswith("/"):
        state_dir = os.getcwd() + "/" + state_dir
    common_dir = git("rev-parse", "--path-format=absolute", "--git-common-dir", capture=True)
    repo_root = os.path.dirname(common_dir)
    exclude_state_dir(state_dir, repo_root, common_dir)
    dot_git = os.path.join(state_dir, ".git")
    if os.path.isfile(dot_git):
        print(f"worktree: {state_dir} (run migrate-state.py to convert it to a clone)")
        return 0
    if os.path.exists(dot_git):
        git("-C", state_dir, "config", "code-factory.repo", repo_root)
        print(f"exists: {state_dir}")
        return 0
    create(state_dir, branch, origin_url(), common_dir)
    git("-C", state_dir, "config", "code-factory.repo", repo_root)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

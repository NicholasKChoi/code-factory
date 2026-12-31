#!/usr/bin/env python3
"""Brings the factory state another machine pushed to this one. Stdlib only.

Usage: statesync.py clone <FACTORY_DIR>
       statesync.py pull <FACTORY_DIR>

clone: for a machine that has the code repo but no state dir, such as a new cloud session. Run it in the
  code repo. When FACTORY_DIR does not exist and origin has the state branch `code-factory-state`, runs
  init-state.py, which clones it there, and prints its `cloned: ...` line (exit 0). Exit 3, one stdout line
  and nothing written: FACTORY_DIR exists, or origin has no such branch (the repo has no factory yet, or
  its state was never pushed).
pull: fast-forwards FACTORY_DIR's checked-out branch to origin's. lock.py calls pull() when a manager takes the
  lock across machines (REPO.md globalLock), so the manager starts from what the last one pushed. Prints
  one line, exit 0:
    off                     REPO.md pushState is not true, so state is not shared; origin is not asked
    none                    origin has no such branch yet
    current                 nothing new on origin; commits not pushed yet stay
    updated <old> <new>     fast-forwarded
  Exit 3, with one stderr line and nothing changed: both sides have commits the other lacks, or a changed
  file here is in the way. It never merges, rebases, or discards: someone has to look.
Exit 1, with one stderr line and nothing changed: origin could not be read, or git failed. Each network
call stops after CODE_FACTORY_FETCH_TIMEOUT seconds (default 30). Exit 2: usage.

Importable: pull(factory) -> the line the command prints; raises Stop, whose text is the reason and whose
code is the exit.
"""
import os
import re
import subprocess
import sys

import link
import plugin

BRANCH = "code-factory-state"
USAGE = "usage: statesync.py clone|pull <FACTORY_DIR>"


class Stop(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def git(cwd, *args, ok=(0,), network=False):
    """(exit code, stdout) of one git call; Stop 1 on a code outside `ok`."""
    limit = os.environ.get("CODE_FACTORY_FETCH_TIMEOUT") or "30"
    if not re.fullmatch(r"[1-9][0-9]*", limit):
        raise Stop(1, "CODE_FACTORY_FETCH_TIMEOUT must be a whole number of seconds, got '%s'" % limit)
    try:
        done = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, stdin=subprocess.DEVNULL,
                              timeout=int(limit) if network else None)
    except subprocess.TimeoutExpired:
        raise Stop(1, "git %s took more than %s seconds" % (args[0], limit))
    except OSError as e:
        raise Stop(1, "git: %s" % e)
    if done.returncode not in ok:
        why = done.stderr.strip().splitlines() or ["exit %d" % done.returncode]
        raise Stop(1, "git %s: %s" % (args[0], why[0]))
    return done.returncode, done.stdout.strip()


def on_origin(cwd, branch):
    return git(cwd, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + branch, ok=(0, 2), network=True)[0] == 0


def clone(factory):
    if os.path.lexists(factory):
        print("exists: %s" % factory)
        return 3
    if not on_origin(".", BRANCH):
        print("none: origin has no %s branch" % BRANCH)
        return 3
    return 1 if subprocess.run(plugin.script_cmd("init-state", factory)).returncode else 0


def pull(factory: str) -> str:
    try:
        shared = link.read_repo_md(factory, ("pushState",)).get("pushState") == "true"
    except link.Exit as e:
        raise Stop(1, str(e))
    if not shared:
        return "off"
    branch = git(factory, "symbolic-ref", "--short", "HEAD")[1]
    if not on_origin(factory, branch):
        return "none"
    git(factory, "fetch", "-q", "origin", "refs/heads/" + branch, network=True)
    old, new = git(factory, "rev-parse", "HEAD", "FETCH_HEAD")[1].split()
    if git(factory, "merge-base", "--is-ancestor", new, old, ok=(0, 1))[0] == 0:
        return "current"
    if git(factory, "merge-base", "--is-ancestor", old, new, ok=(0, 1))[0] == 1:
        raise Stop(3, "the state here and on origin/%s each have commits the other lacks (%s, %s)"
                   % (branch, old[:12], new[:12]))
    if git(factory, "merge", "-q", "--ff-only", new, ok=(0, 1, 128))[0]:
        raise Stop(3, "changed files in %s are in the way of %s from origin/%s" % (factory, new[:12], branch))
    return "updated %s %s" % (old, new)


def main(argv):
    if len(argv) != 2 or argv[0] not in ("clone", "pull") or not argv[1]:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        if argv[0] == "clone":
            return clone(argv[1])
        print(pull(argv[1]))
        return 0
    except Stop as e:
        print("statesync.py: %s" % e, file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

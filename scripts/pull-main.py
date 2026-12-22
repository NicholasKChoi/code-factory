#!/usr/bin/env python3
"""Fast-forwards the code repo's main checkout to origin's base branch when that is safe.
Usage: pull-main.py <path in code repo> <baseBranch>
  <path in code repo> is anything code-repo accepts: the code repo, one of its checkouts, or the
  factory state dir. The script acts on the code repo's main checkout.
Prints one line, whose first word is the status:
  pulled <old> -> <new>            the checkout was fast-forwarded
  current <tip>                    the checkout is at origin's tip, or ahead of it; nothing changed
  skipped: <reason>                nothing was changed; the reason is one of
    wrong branch                   HEAD is on a branch other than <baseBranch>
    detached HEAD
    tracked changes                a tracked file has a staged or unstaged change
    operation in progress          a merge, rebase, cherry-pick, revert, or bisect is under way
    not fast-forwardable           the local branch has commits origin's tip does not contain
    fetch failed                   origin could not be fetched within 60 seconds
    pull failed                    git refused the fast-forward, for instance because an untracked
                                   file would be overwritten
Untracked files do not block the pull. It never makes a merge commit, rebases, resets, stashes, or
touches a branch other than <baseBranch>.
Exit status: 0 for every line above; 2 for bad arguments or a path with no resolvable checkout;
git's own nonzero status when a git command that guards the pull fails (a corrupt index, say).
"""
import os
import signal
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

MARKERS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "rebase-merge", "rebase-apply")
FETCH_SECONDS = 60
KILL_GRACE_SECONDS = 5


def die(message):
    print("pull-main.py: " + message, file=sys.stderr)
    sys.exit(2)


def run(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, text=True, errors="replace", **kw)


def find_repo(path):
    done = run(plugin.script_cmd("code-repo", path), stderr=subprocess.DEVNULL)
    repo = done.stdout.rstrip("\n") if done.returncode == 0 else ""
    if repo and os.path.isdir(repo) and run(["git", "-C", repo, "rev-parse", "--git-dir"],
                                            stderr=subprocess.DEVNULL).returncode == 0:
        return repo
    die("no code repo found for " + path)


def fetch(repo, base):
    """Runs the fetch in its own process group, so a hang kills git and its remote helper alike."""
    cmd = ["git", "-C", repo, "fetch", "--no-auto-maintenance", "-q", "origin",
           "+refs/heads/%s:refs/remotes/origin/%s" % (base, base)]
    proc = subprocess.Popen(cmd, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        return proc.wait(timeout=FETCH_SECONDS) == 0
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=KILL_GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
        return False


def main(argv):
    if len(argv) != 2:
        print("usage: pull-main.py <path in code repo> <baseBranch>", file=sys.stderr)
        return 2
    path, base = argv
    if run(["git", "check-ref-format", "--branch", base], stderr=subprocess.DEVNULL).returncode != 0:
        die("invalid branch name '%s'" % base)
    if not os.path.isdir(path):
        die("no directory at " + path)
    repo = find_repo(path)

    def git(*args, tolerate=False):
        """Stdout of a git command in the repo; a failure ends the script with git's status, as `set -e`
        did, unless `tolerate`, which returns None."""
        done = run(["git", "-C", repo, *args])
        if done.returncode != 0:
            if tolerate:
                return None
            sys.exit(done.returncode)
        return done.stdout.rstrip("\n")

    def skip(reason):
        print("skipped: " + reason)
        return 0

    for marker in MARKERS:
        if os.path.exists(git("rev-parse", "--path-format=absolute", "--git-path", marker)):
            return skip("operation in progress (%s)" % marker)

    branch = git("symbolic-ref", "-q", "--short", "HEAD", tolerate=True)
    if branch is None:
        return skip("detached HEAD")
    if branch != base:
        return skip("wrong branch (on %s, expected %s)" % (branch, base))
    if git("status", "--porcelain", "--untracked-files=no"):
        return skip("tracked changes")
    if not fetch(repo, base):
        return skip("fetch failed")

    old = git("rev-parse", "HEAD")
    new = git("rev-parse", "refs/remotes/origin/" + base)
    if old == new or git("merge-base", "--is-ancestor", new, old, tolerate=True) is not None:
        print("current " + old[:12])
        return 0
    if git("merge-base", "--is-ancestor", old, new, tolerate=True) is None:
        return skip("not fast-forwardable (local %s has commits origin/%s lacks)" % (base, base))
    if run(["git", "-C", repo, "merge", "--ff-only", "-q", new], stderr=subprocess.DEVNULL).returncode != 0:
        return skip("pull failed (git refused the fast-forward)")
    print("pulled %s -> %s" % (old[:12], new[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

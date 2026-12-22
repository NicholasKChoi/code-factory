#!/usr/bin/env python3
"""Prints a record of a work tree's uncommitted state, taken before and after a mutation check
(references/common.md, Tests) so the two can be compared.
Usage: tree-record.py <dir>
Output, in order:
  the `git status --porcelain --untracked-files=all` listing of <dir>, one line per path, none when clean
  hash <sha>     the last line: one content hash over `git diff --binary HEAD` and the path and
                 content hash of every untracked, non-ignored file. It changes when a tracked change
                 or the content of an untracked file changes, and when an untracked file is added,
                 removed, or renamed. Ignored files do not count.
Exits: 0 success; 1 <dir> is missing or not a git work tree, or any git command failed (no `hash`
line is printed, so two failed records can never compare equal); 2 usage, including an empty <dir>.
"""
import subprocess
import sys


class GitFailed(Exception):
    pass


def git(directory, *args, data=None):
    """Stdout bytes of `git -C directory args`; git's own stderr reaches ours."""
    done = subprocess.run(["git", "-C", directory, *args], input=data, stdout=subprocess.PIPE)
    if done.returncode != 0:
        raise GitFailed
    return done.stdout


def object_hash(data):
    return git(".", "hash-object", "--stdin", data=data).decode().rstrip("\n")


def record(directory):
    status = git(directory, "status", "--porcelain", "--untracked-files=all").rstrip(b"\n")
    tracked = object_hash(git(directory, "diff", "--binary", "HEAD"))
    paths = git(directory, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0")[:-1]
    lines = b""
    for path in paths:
        sum_ = git(directory, "hash-object", "--", path.decode("utf-8", "surrogateescape")).decode().rstrip("\n")
        lines += sum_.encode() + b" " + path + b"\n"
    untracked = object_hash(lines)
    return status, object_hash(("%s\n%s\n" % (tracked, untracked)).encode())


def main(argv):
    if len(argv) != 1 or not argv[0]:
        print("usage: tree-record.py <dir>", file=sys.stderr)
        return 2
    try:
        status, digest = record(argv[0])
    except GitFailed:
        return 1
    if status:
        sys.stdout.buffer.write(status + b"\n")
    sys.stdout.buffer.write(b"hash " + digest.encode() + b"\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Prints the code repo's main checkout for a path in the code repo, one of its worktrees, its factory
state dir, or a task or scratch checkout. The state dir and the checkouts are separate clones, so
their own git dir does not lead back to the code repo; init-state.py and checkout.sh record the code
repo in the clone's config as code-factory.repo.
Usage: code-repo.py [path]   (default: the current directory)
Exit 128: the path is outside any git repo or does not exist, with no code-factory.repo config; git's fatal text is on stderr and stdout is empty.
"""
import os
import subprocess
import sys


def main(argv):
    path = argv[0] if argv and argv[0] else "."
    config = subprocess.run(["git", "-C", path, "config", "--get", "code-factory.repo"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    repo = config.stdout.rstrip("\n")
    if not repo:
        common = subprocess.run(["git", "-C", path, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                stdout=subprocess.PIPE, text=True)
        if common.returncode != 0:
            return common.returncode
        repo = os.path.dirname(common.stdout.rstrip("\n"))
    print(repo)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

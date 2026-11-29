#!/usr/bin/env python3
"""Prints one shard of the acceptance test modules, for the CI workflow. Read-only. Stdlib only.

Usage: ci-shard.py <index> <count>

Lists tests/acceptance/test_*.py beside this script's repo, sorted by name, and prints the module
names (no directory, no .py) at positions index, index+count, index+2*count, ... one per line, so a new
test file joins a shard with no other edit. A shard is empty when count exceeds the file count.

Exit codes:
  0  the shard was printed (possibly nothing)
  2  bad arguments (missing, extra, not an integer, index < 0, count < 1, index >= count); a message
     on stderr, nothing on stdout
"""
import glob
import os
import sys


def parse(argv):
    if len(argv) != 2:
        raise ValueError("usage: ci-shard.py <index> <count>")
    try:
        index, count = int(argv[0]), int(argv[1])
    except ValueError:
        raise ValueError("index and count must be integers: %r %r" % (argv[0], argv[1]))
    if count < 1:
        raise ValueError("count must be at least 1: %d" % count)
    if not 0 <= index < count:
        raise ValueError("index must be in 0..%d: %d" % (count - 1, index))
    return index, count


def main(argv):
    try:
        index, count = parse(argv)
    except ValueError as e:
        print("ci-shard.py: %s" % e, file=sys.stderr)
        return 2
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = sorted(glob.glob(os.path.join(root, "tests", "acceptance", "test_*.py")))
    for path in files[index::count]:
        print(os.path.basename(path)[:-3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

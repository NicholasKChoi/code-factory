#!/usr/bin/env python3
# required: no
# unattended: yes
# Adds `globalLock: false` (true: managers on different machines exclude each other, scripts/lock.py) to
# <state-dir>/REPO.md when its front matter has no top-level globalLock line, with the template's comment
# lines: after pushState (and its continuation comments), else before the front matter's closing `---`.
# An existing globalLock line, any value, a missing REPO.md, and one without front matter are left as they
# are. One line on stdout says which. Changes no other line or byte; exit 0. Exit 2: usage.
# Usage: python3 022-global-lock.py <state-dir>
import os
import re
import shutil
import sys

FIELD = [
    "globalLock: false                 # true: a manager also takes a lock on the code repo's origin (branch\n",
    "                                  #   code-factory-lock), so managers on two machines never run one\n",
    "                                  #   project at once, and none starts while origin is out of reach\n",
]


def main(argv):
    if len(argv) != 1:
        print("usage: 022-global-lock.py <state-dir>", file=sys.stderr)
        return 2
    path = os.path.join(argv[0], "REPO.md")
    if not os.path.isfile(path):
        print("no REPO.md; left as it is")
        return 0
    with open(path, newline="", encoding="utf-8", errors="surrogateescape") as f:
        lines = f.readlines()
    end = next((i for i, line in enumerate(lines) if i > 0 and line.rstrip("\r\n") == "---"), None)
    if not lines or lines[0].rstrip("\r\n") != "---" or end is None:
        print("REPO.md has no front matter; left as it is")
        return 0
    if any(line.startswith("globalLock:") for line in lines[1:end]):
        print("globalLock already set; left as it is")
        return 0
    at, where = end, "at the end of the front matter"
    push = next((i for i, line in enumerate(lines[:end]) if line.startswith("pushState:")), None)
    if push is not None:
        at, where = push + 1, "after pushState"
        while at < end and re.match(r"[ \t]+#", lines[at]):
            at += 1
    lines[at:at] = FIELD
    with open(path + ".tmp", "w", newline="", encoding="utf-8", errors="surrogateescape") as f:
        f.writelines(lines)
    shutil.copymode(path, path + ".tmp")
    os.replace(path + ".tmp", path)
    print("added globalLock: false %s" % where)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

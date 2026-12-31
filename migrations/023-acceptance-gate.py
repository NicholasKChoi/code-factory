#!/usr/bin/env python3
# required: no
# unattended: yes
# Adds `acceptanceGate: all` (high: scripts/gate-skip.py runs acceptance-test on high-risk tasks only) to
# <state-dir>/REPO.md when its front matter has no top-level acceptanceGate line, with the template's
# comment lines: after acceptanceHarness (and its continuation comments), else before the front matter's
# closing `---`. An existing acceptanceGate line, any value, a missing REPO.md, and one without front
# matter are left as they are. One line on stdout says which. Changes no other line or byte; exit 0.
# Exit 2: usage.
# Usage: python3 023-acceptance-gate.py <state-dir>
import os
import re
import shutil
import sys

FIELD = [
    "acceptanceGate: all               # all: acceptance-test runs on every task gate-skip.py does not skip;\n",
    "                                  #   high: only on high-risk tasks and tickets whose criteria ask for an\n",
    "                                  #   acceptance test. Set high only where CI runs commands.acceptance on every PR\n",
]


def main(argv):
    if len(argv) != 1:
        print("usage: 023-acceptance-gate.py <state-dir>", file=sys.stderr)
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
    if any(line.startswith("acceptanceGate:") for line in lines[1:end]):
        print("acceptanceGate already set; left as it is")
        return 0
    at, where = end, "at the end of the front matter"
    harness = next((i for i, line in enumerate(lines[:end]) if line.startswith("acceptanceHarness:")), None)
    if harness is not None:
        at, where = harness + 1, "after acceptanceHarness"
        while at < end and re.match(r"[ \t]+#", lines[at]):
            at += 1
    lines[at:at] = FIELD
    with open(path + ".tmp", "w", newline="", encoding="utf-8", errors="surrogateescape") as f:
        f.writelines(lines)
    shutil.copymode(path, path + ".tmp")
    os.replace(path + ".tmp", path)
    print("added acceptanceGate: all %s" % where)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

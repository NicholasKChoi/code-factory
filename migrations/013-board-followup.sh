#!/usr/bin/env bash
# required: no
# unattended: yes
# Documents the board's `followup` field in each projects/*/QUESTIONS.md: where the preamble's
# item-shape block (the indented lines from `    ## Q<n>: <the question, one line>` to the next blank
# line) has no `followup:` line, inserts the template's lines before its `thread:` line, else at the
# block's end, and prints which per project. A board without the block, or whose block already has a
# `followup:` line, is left byte-identical. Items and the `next:` line are never touched. Exit 0.
# Usage: 013-board-followup.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 013-board-followup.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import glob, os, re, shutil, sys

FIELD = [
    "    followup: Q<m>                    (optional; the item this one continues: the bot posts this item\n",
    "                                      in Q<m>'s thread and keeps the thread open until this item closes)\n",
]
SHAPE = "    ## Q<n>: <the question, one line>"
ITEM = re.compile(r"## Q\d+: ")


def shape_block(lines):
    """(start, end) of the item-shape block in the preamble, or None."""
    for i, line in enumerate(lines):
        if ITEM.match(line):
            return None
        if line.rstrip("\r\n") == SHAPE:
            end = i + 1
            while end < len(lines) and lines[end].startswith("    ") and lines[end].strip():
                end += 1
            return i, end
    return None


paths = sorted(glob.glob(os.path.join(sys.argv[1], "projects", "*", "QUESTIONS.md")))
if not paths:
    print("no project boards; nothing to change")
for path in paths:
    name = os.path.basename(os.path.dirname(path))
    with open(path, newline="") as f:
        lines = f.readlines()
    block = shape_block(lines)
    if block is None:
        print("%s: QUESTIONS.md has no item-shape block; left as it is" % name)
        continue
    start, end = block
    if any(line.lstrip().startswith("followup:") for line in lines[start:end]):
        print("%s: followup already documented; left as it is" % name)
        continue
    at = next((i for i in range(start, end) if lines[i].lstrip().startswith("thread:")), None)
    where = "before thread"
    if at is None:
        at, where = end, "at the end of the item shape"
    lines[at:at] = FIELD
    with open(path + ".tmp", "w", newline="") as f:
        f.writelines(lines)
    shutil.copymode(path, path + ".tmp")
    os.replace(path + ".tmp", path)
    print("%s: added followup to the item shape %s" % (name, where))
PY

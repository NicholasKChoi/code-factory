#!/usr/bin/env bash
# required: no
# unattended: yes
# Documents the board's `links` field in each projects/*/QUESTIONS.md: where the preamble's item-shape
# block (the indented lines from `    ## Q<n>: <the question, one line>` to the next blank line) has
# no `links:` line, inserts the template's line after its `research:` line, else before its `thread:`
# line, else at the block's end, and prints which per project. A board without the block, or whose
# block already has a `links:` line, is left byte-identical. Items and the `next:` line are never
# touched. Each board is read and replaced under the lock bot/board.py `locked()` takes, so a
# concurrent bot write is kept.
# Exit 0; exit 1 when a board's lock cannot be taken, that board left unchanged (a re-run applies it).
# Usage: 018-board-links.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 018-board-links.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" "$(dirname "${BASH_SOURCE[0]}")/../bot" <<'PY'
import contextlib, glob, os, re, shutil, sys

sys.path.insert(0, sys.argv[2])
import board  # noqa: E402

FIELD = ["    links: <url> <url> ...            (optional; at most 5 https:// URLs; filers only)\n"]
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


def insert_at(lines, start, end):
    """(index, description) for the new line: after research, else before thread, else at the end."""
    for i in range(start, end):
        if lines[i].lstrip().startswith("research:"):
            return i + 1, "after research"
    for i in range(start, end):
        if lines[i].lstrip().startswith("thread:"):
            return i, "before thread"
    return end, "at the end of the item shape"


paths = sorted(glob.glob(os.path.join(sys.argv[1], "projects", "*", "QUESTIONS.md")))
if not paths:
    print("no project boards; nothing to change")
unlocked = False
for path in paths:
    name = os.path.basename(os.path.dirname(path))
    with contextlib.ExitStack() as held:
        try:
            held.enter_context(board.locked(path))
        except OSError as e:
            print("%s: cannot take the board lock (%s); left as it is" % (name, e), file=sys.stderr)
            unlocked = True
            continue
        with open(path, newline="") as f:
            lines = f.readlines()
        block = shape_block(lines)
        if block is None:
            print("%s: QUESTIONS.md has no item-shape block; left as it is" % name)
            continue
        start, end = block
        if any(line.lstrip().startswith("links:") for line in lines[start:end]):
            print("%s: links already documented; left as it is" % name)
            continue
        at, where = insert_at(lines, start, end)
        lines[at:at] = FIELD
        with open(path + ".tmp", "w", newline="") as f:
            f.writelines(lines)
        shutil.copymode(path, path + ".tmp")
        os.replace(path + ".tmp", path)
        print("%s: added links to the item shape %s" % (name, where))
sys.exit(1 if unlocked else 0)
PY

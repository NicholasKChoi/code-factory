#!/usr/bin/env python3
# required: no
# unattended: yes
# Documents the board's `backlog` and `criterion` fields in each projects/*/QUESTIONS.md: in the preamble's
# item-shape block (the indented lines from `    ## Q<n>: <the question, one line>` to the next blank line),
# each of the template's two lines that is missing goes in before the `thread:` line, else at the block's end.
# A board without the block, or with both lines, is left byte-identical; items and the `next:` line are never
# touched. Each board is read and replaced under the lock bot/board.py `locked()` takes.
# One line on stdout per board. Exit 0; 1 when a board's lock cannot be taken, that board left unchanged (a
# re-run applies it); 2 usage.
# Usage: python3 024-board-answer-fields.py <state-dir>
import glob
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import board  # noqa: E402

FIELDS = [
    "    backlog: <digest>                 (triage of one backlog item; `add` takes its BACKLOG.md line)\n",
    "    criterion: <M1.2>                 (an owner check; the option `Done` closes that exit criterion)\n",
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


def migrate(path):
    with open(path, newline="", encoding="utf-8", errors="surrogateescape") as f:
        lines = f.readlines()
    block = shape_block(lines)
    if block is None:
        return "QUESTIONS.md has no item-shape block; left as it is"
    start, end = block
    have = {line.split(":", 1)[0].strip() for line in lines[start:end]}
    new = [line for line in FIELDS if line.split(":", 1)[0].strip() not in have]
    if not new:
        return "backlog and criterion already documented; left as it is"
    at = next((i for i in range(start, end) if lines[i].lstrip().startswith("thread:")), end)
    lines[at:at] = new
    with open(path + ".tmp", "w", newline="", encoding="utf-8", errors="surrogateescape") as f:
        f.writelines(lines)
    shutil.copymode(path, path + ".tmp")
    os.replace(path + ".tmp", path)
    return "documented " + " and ".join(line.split(":", 1)[0].strip() for line in new)


def main(argv):
    if len(argv) != 1:
        print("usage: 024-board-answer-fields.py <state-dir>", file=sys.stderr)
        return 2
    paths, code = sorted(glob.glob(os.path.join(glob.escape(argv[0]), "projects", "*", "QUESTIONS.md"))), 0
    if not paths:
        print("no project boards; nothing to change")
    for path in paths:
        name = os.path.basename(os.path.dirname(path))
        try:
            with board.locked(path):
                print("%s: %s" % (name, migrate(path)))
        except OSError as e:
            print("%s: cannot lock or write the board (%s); left as it is" % (name, e), file=sys.stderr)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

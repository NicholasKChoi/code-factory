#!/usr/bin/env bash
# required: no
# unattended: yes
# Adds `questionBot: auto` (the manager starts the question bot; `manual` keeps it off) to each
# projects/*/PROJECT.md that lacks a questionBot line, with the template's comment lines. It goes after
# the maxOpenQuestions block (after its continuation comment lines), else after driveOnAnswer, else
# after questionBoard, else before the front matter's closing `---`. Changes no other line.
# Usage: 010-question-bot-mode.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 010-question-bot-mode.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import glob, os, re, sys

FIELD = [
    "questionBot: auto                 # auto: the manager, file, and drive start the bot; manual: the owner runs\n",
    "                                  #   the bot and none of those commands starts it\n",
]


def key(line):
    m = re.match(r"([A-Za-z]\w*)\s*:", line)
    return m.group(1) if m else None


def insert_at(lines, end):
    """Index the field goes at, given the front matter's closing `---` index."""
    keys = [key(line) for line in lines[:end]]
    if "maxOpenQuestions" in keys:
        i = keys.index("maxOpenQuestions") + 1
        while i < end and re.match(r"\s+#", lines[i]):
            i += 1
        return i, "after maxOpenQuestions"
    for anchor in ("driveOnAnswer", "questionBoard"):
        if anchor in keys:
            return keys.index(anchor) + 1, "after " + anchor
    return end, "at the end of the front matter"


paths = sorted(glob.glob(os.path.join(sys.argv[1], "projects", "*", "PROJECT.md")))
if not paths:
    print("no projects; nothing to add")
for path in paths:
    name = os.path.basename(os.path.dirname(path))
    with open(path) as f:
        lines = f.readlines()
    end = next((i for i, line in enumerate(lines) if i > 0 and line.rstrip("\n") == "---"), None)
    if not lines or lines[0].rstrip("\n") != "---" or end is None:
        print("%s: PROJECT.md has no front matter; left as it is" % name)
        continue
    if "questionBot" in (key(line) for line in lines[1:end]):
        print("%s: questionBot already set; left as it is" % name)
        continue
    at, where = insert_at(lines, end)
    lines[at:at] = FIELD
    with open(path + ".tmp", "w") as f:
        f.writelines(lines)
    os.replace(path + ".tmp", path)
    print("%s: added questionBot: auto %s" % (name, where))
PY

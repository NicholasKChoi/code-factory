#!/usr/bin/env bash
# required: no
# unattended: yes
# Adds `designQuestions: board` (milestone design stages ask per questionBoard; `chat` asks in the
# terminal) to each projects/*/PROJECT.md that lacks a designQuestions line, with the template's
# comment lines. It goes after the questionBot block (after its continuation comment lines), else after
# questionBoard, else before the front matter's closing `---`. Changes no other line.
# Usage: 011-design-questions.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 011-design-questions.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import glob, os, re, sys

FIELD = [
    "designQuestions: board            # board: milestone stages 0 criteria to 2b design questions ask per\n",
    "                                  #   questionBoard; chat: they ask in chat, and a drive stops before them\n",
]


def key(line):
    m = re.match(r"([A-Za-z]\w*)\s*:", line)
    return m.group(1) if m else None


def insert_at(lines, end):
    """Index the field goes at, given the front matter's closing `---` index."""
    keys = [key(line) for line in lines[:end]]
    if "questionBot" in keys:
        i = keys.index("questionBot") + 1
        while i < end and re.match(r"\s+#", lines[i]):
            i += 1
        return i, "after questionBot"
    if "questionBoard" in keys:
        return keys.index("questionBoard") + 1, "after questionBoard"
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
    if "designQuestions" in (key(line) for line in lines[1:end]):
        print("%s: designQuestions already set; left as it is" % name)
        continue
    at, where = insert_at(lines, end)
    lines[at:at] = FIELD
    with open(path + ".tmp", "w") as f:
        f.writelines(lines)
    os.replace(path + ".tmp", path)
    print("%s: added designQuestions: board %s" % (name, where))
PY

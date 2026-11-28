#!/usr/bin/env bash
# required: no
# unattended: yes
# Adds `passDriver: session` (drive-loop passes stay `drive once` sessions; `script` runs run-pass.py
# for `run` passes) to <state-dir>/REPO.md when its front matter has no top-level passDriver line, with
# the template's comment lines. It goes after the upgrade block (its indented lines and continuation
# comments), else after worktreeRoot (and its continuation comments), else before the front matter's
# closing `---`, and prints which. An existing passDriver line, any value, leaves the file as it is. A
# missing REPO.md or one without front matter is left as it is, with a line saying so. Changes no
# other line or byte; exit 0.
# Usage: 012-pass-driver.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 012-pass-driver.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import os, re, shutil, sys

FIELD = [
    "passDriver: session               # session (default): every drive-loop pass is a `drive once` session;\n",
    "                                  #   script: a drive loop without --lean runs scripts/run-pass.py for\n",
    "                                  #   `run` passes, and a session when the driver hands off\n",
]


def key(line):
    m = re.match(r"([A-Za-z]\w*)\s*:", line)
    return m.group(1) if m else None


def insert_at(lines, end):
    """Index the field goes at, given the front matter's closing `---` index."""
    keys = [key(line) for line in lines[:end]]
    if "upgrade" in keys:
        i = keys.index("upgrade") + 1
        while i < end and re.match(r"[ \t]+\S", lines[i]):
            i += 1
        return i, "after the upgrade block"
    if "worktreeRoot" in keys:
        i = keys.index("worktreeRoot") + 1
        while i < end and re.match(r"[ \t]+#", lines[i]):
            i += 1
        return i, "after worktreeRoot"
    return end, "at the end of the front matter"


path = os.path.join(sys.argv[1], "REPO.md")
if not os.path.isfile(path):
    print("no REPO.md; left as it is")
    sys.exit(0)
with open(path, newline="") as f:
    lines = f.readlines()
end = next((i for i, line in enumerate(lines) if i > 0 and line.rstrip("\r\n") == "---"), None)
if not lines or lines[0].rstrip("\r\n") != "---" or end is None:
    print("REPO.md has no front matter; left as it is")
    sys.exit(0)
if "passDriver" in (key(line) for line in lines[1:end]):
    print("passDriver already set; left as it is")
    sys.exit(0)
at, where = insert_at(lines, end)
lines[at:at] = FIELD
with open(path + ".tmp", "w", newline="") as f:
    f.writelines(lines)
shutil.copymode(path, path + ".tmp")
os.replace(path + ".tmp", path)
print("added passDriver: session %s" % where)
PY

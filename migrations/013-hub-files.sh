#!/usr/bin/env bash
# required: no
# unattended: yes
# Adds `hubFiles: []` (repo files the ticket stage never makes a ticket depend on, because their
# conflicts are mechanical) to <state-dir>/REPO.md when its front matter has no top-level hubFiles
# line, with the template's comment lines. It goes after the criticalPaths block (its indented lines
# and comments), else at the end of the front matter, and prints which. An existing hubFiles line, any
# value, leaves the file as it is. A missing REPO.md or one without front matter is left as it is, with
# a line saying so. Changes no other line or byte; exit 0.
# Usage: 013-hub-files.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 013-hub-files.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import os, re, shutil, sys

FIELD = [
    "hubFiles: []                      # repo files many tickets edit (a doc index, a registry): the ticket stage\n",
    "                                  #   adds no dependsOn for a file listed here, since its conflicts are\n",
    "                                  #   mechanical and the rebase agent resolves them. Bare path strings.\n",
    "                                  # - docs/guide.md\n",
]


def key(line):
    m = re.match(r"([A-Za-z]\w*)\s*:", line)
    return m.group(1) if m else None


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
keys = [key(line) for line in lines[:end]]
if "hubFiles" in keys:
    print("hubFiles already set; left as it is")
    sys.exit(0)
if "criticalPaths" in keys:
    at = keys.index("criticalPaths") + 1
    while at < end and re.match(r"[ \t]+\S", lines[at]):
        at += 1
    lines[at:at] = ["\n"] + FIELD
    where = "after criticalPaths"
else:
    lines[end:end] = FIELD
    where = "at the end of the front matter"
with open(path + ".tmp", "w", newline="") as f:
    f.writelines(lines)
shutil.copymode(path, path + ".tmp")
os.replace(path + ".tmp", path)
print("added hubFiles: [] %s" % where)
PY

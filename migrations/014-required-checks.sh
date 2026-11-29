#!/usr/bin/env bash
# required: no
# unattended: yes
# Adds `  requiredChecks: []` (no check must be present beyond the ones that exist), with the template's
# comment lines, inside the `autoMerge:` block of <state-dir>/REPO.md (its front matter, or the whole
# file when it has none) when the block has no requiredChecks line. It goes after the block's
# requireChecks line and that line's continuation comments, else after the block's last indented line,
# and prints which. An existing requiredChecks line, any value, a missing REPO.md, and a file with no
# `autoMerge:` block are left as they are, with a line saying which. Changes no other line or byte;
# exit 0.
# Usage: 013-required-checks.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 013-required-checks.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1" <<'PY'
import os, re, shutil, sys

FIELD = [
    "  requiredChecks: []              # names of checks or workflows that must be present and passing on\n",
    "                                  #   the head; empty requires only the checks that exist\n",
]

path = os.path.join(sys.argv[1], "REPO.md")
if not os.path.isfile(path):
    print("no REPO.md; left as it is")
    sys.exit(0)
with open(path, newline="") as f:
    lines = f.readlines()
end = len(lines)
if lines and lines[0].rstrip("\r\n") == "---":
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"), len(lines))
top = next((i for i in range(end) if re.match(r"autoMerge:\s*(#.*)?$", lines[i].rstrip("\r\n"))), None)
if top is None:
    print("REPO.md has no autoMerge block; left as it is")
    sys.exit(0)
block = top + 1
while block < end and (lines[block].startswith(" ") or not lines[block].strip()):
    block += 1
inside = range(top + 1, block)
if any(re.match(r"  requiredChecks:(\s|$)", lines[i]) for i in inside):
    print("requiredChecks already set; left as it is")
    sys.exit(0)
after = next((i for i in inside if re.match(r"  requireChecks:(\s|$)", lines[i])), None)
if after is not None:
    at, where = after + 1, "after requireChecks"
    while at < block and re.match(r"   +#", lines[at]):
        at += 1
else:
    at, where = top + 1, "at the end of the autoMerge block"
    for i in inside:
        if lines[i].strip():
            at = i + 1
if not lines[at - 1].endswith("\n"):
    print("REPO.md ends without a newline inside the autoMerge block; left as it is")
    sys.exit(0)
lines[at:at] = FIELD
with open(path + ".tmp", "w", newline="") as f:
    f.writelines(lines)
shutil.copymode(path, path + ".tmp")
os.replace(path + ".tmp", path)
print("added requiredChecks: [] %s" % where)
PY

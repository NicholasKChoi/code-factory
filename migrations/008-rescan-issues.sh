#!/usr/bin/env bash
# required: no
# unattended: yes
# The standalone scanner used to move its `issue` watermark past every issue it saw, also the ones
# `discovery.maxItems` cut, so those were never filed. Reset the watermark to 0 so the scanner checks
# every open issue again; issues a backlog item, ticket, or board item covers are skipped, and the cap
# drains the rest a few per run. Leaves the run time, base SHA, and other watermarks as they are.
# Usage: 008-rescan-issues.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 008-rescan-issues.sh <state-dir>" >&2
  exit 2
fi
python3 - "$1/discovery.json" <<'PY'
import json, os, sys

path = sys.argv[1]
try:
    with open(path) as f:
        state = json.load(f)
except FileNotFoundError:
    print("discovery.json: none; nothing to reset")
    sys.exit(0)
marks = state.get("standalone", {}).get("marks", {})
if "issue" not in marks:
    print("discovery.json: no standalone issue watermark; nothing to reset")
    sys.exit(0)
old = marks["issue"]
marks["issue"] = "0"
with open(path + ".tmp", "w") as f:
    json.dump(state, f, indent=2, sort_keys=True)
    f.write("\n")
os.replace(path + ".tmp", path)
print("discovery.json: standalone issue watermark %s -> 0; the scanner rechecks open issues" % old)
PY

#!/usr/bin/env bash
# Runs one command in a checkout with the repo's toolchain loaded.
# Usage: run.sh <dir> <command string>
# cd's into <dir>, evaluates REPO.md commands.shellSetup (for example
# `source ~/.nvm/nvm.sh && nvm use 24`) with its output discarded, then runs the command string
# with bash -c. Agents call this instead of chaining setup, cd, and the command in one Bash call,
# which the permission checker often cannot parse and stops for the owner's approval.
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: run.sh <dir> <command string>" >&2
  exit 2
fi
dir=$1
shift
cd "$dir"

factory_dir=$(python3 "$(dirname "$0")/locate.py")
setup=""
if [[ -f "$factory_dir/REPO.md" ]]; then
  setup=$(python3 -c '
import re, sys
for line in open(sys.argv[1]):
    m = re.match(r"\s*shellSetup:\s*\"(.*?)\"\s*(#.*)?$", line)
    if m:
        print(m.group(1))
        break
' "$factory_dir/REPO.md")
fi

if [[ -n "$setup" ]]; then
  set +eu
  eval "$setup" >/dev/null 2>&1 || { echo "run.sh: shellSetup failed: $setup" >&2; exit 2; }
  set -eu
fi

exec bash -c "$*"

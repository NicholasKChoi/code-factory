#!/usr/bin/env bash
# required: yes
# The state dir becomes a standalone clone instead of a git worktree (sandboxes may mount
# .git/worktrees/ read-only), and records the code repo in its config.
# Usage: 001-state-clone.sh <state-dir>
# Exits 3 with a `normal-shell:` command when run inside a sandbox, which mounts the worktree's .git
# file read-only; the conversion then runs once from a normal shell.
# Each script call runs <name>.py with python3 when that file exists, else <name>.sh with bash.
set -euo pipefail
dir=$(realpath "$1")
scripts=$(dirname "${BASH_SOURCE[0]}")/../scripts
resolve() {
  if [[ -f $scripts/$1.py ]]; then cmd=(python3 "$scripts/$1.py"); else cmd=(bash "$scripts/$1.sh"); fi
}
resolve migrate-state
"${cmd[@]}" "$dir"
resolve code-repo
cd "$("${cmd[@]}" "$dir")"
resolve init-state
"${cmd[@]}" "$dir"

#!/usr/bin/env bash
# required: yes
# The state dir becomes a standalone clone instead of a git worktree (sandboxes may mount
# .git/worktrees/ read-only), and records the code repo in its config.
# Usage: 001-state-clone.sh <state-dir>
set -euo pipefail
dir=$(realpath "$1")
scripts=$(dirname "${BASH_SOURCE[0]}")/../scripts
bash "$scripts/migrate-state.sh" "$dir"
cd "$(bash "$scripts/code-repo.sh" "$dir")"
bash "$scripts/init-state.sh" "$dir"

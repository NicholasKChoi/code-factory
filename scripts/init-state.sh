#!/usr/bin/env bash
# Creates (or attaches) the factory state worktree for the current repo.
# Usage: init-state.sh <state-dir> [state-branch]
# The state branch is an orphan branch, so it shares no history or files with the code.
set -euo pipefail

dir=$1
branch=${2:-code-factory-state}

if [[ -e "$dir/.git" ]]; then
  echo "exists: $dir"
  exit 0
fi

git fetch -q origin 2>/dev/null || true

if git show-ref --verify --quiet "refs/remotes/origin/$branch"; then
  git worktree add "$dir" -B "$branch" "origin/$branch"
  echo "attached: $dir ($branch from origin)"
elif git show-ref --verify --quiet "refs/heads/$branch"; then
  git worktree add "$dir" "$branch"
  echo "attached: $dir ($branch)"
else
  git worktree add --orphan -b "$branch" "$dir"
  printf 'worktrees/\n' > "$dir/.gitignore"
  mkdir -p "$dir/projects"
  echo "created: $dir ($branch, orphan)"
fi

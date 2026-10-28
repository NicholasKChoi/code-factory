#!/usr/bin/env bash
# Creates (or attaches) the factory state worktree for the current repo.
# Usage: init-state.sh <state-dir> [state-branch]
# The state branch is an orphan branch, so it shares no history or files with the code.
# A state dir inside the repo is added to .git/info/exclude so the main checkout never sees it.
set -euo pipefail

dir=$1
branch=${2:-code-factory-state}
[[ $dir != /* ]] && dir="$PWD/$dir"

common_dir=$(git rev-parse --path-format=absolute --git-common-dir)
repo_root=$(dirname "$common_dir")
if [[ $dir == "$repo_root"/* ]]; then
  entry="/${dir#"$repo_root"/}/"
  exclude="$common_dir/info/exclude"
  mkdir -p "$(dirname "$exclude")"
  grep -qxF "$entry" "$exclude" 2>/dev/null || printf '%s\n' "$entry" >> "$exclude"
fi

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

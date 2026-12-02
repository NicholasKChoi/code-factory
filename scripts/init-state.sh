#!/usr/bin/env bash
# Creates (or attaches) the factory state dir for the current repo.
# Usage: init-state.sh <state-dir> [state-branch]
# The state dir is a standalone single-branch clone of an orphan branch, so it shares no history or
# files with the code. It is a clone, not a worktree: a worktree's gitdir lives under the code repo's
# .git/worktrees/, which sandboxed sessions may not be able to write (issue #24). A clone keeps its
# .git inside the state dir. Its origin is the code repo's origin, so pushes share it, and its
# config names the code repo (code-factory.repo, read by code-repo.sh).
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
if [[ -f "$dir/.git" ]]; then
  echo "worktree: $dir (run migrate-state.sh to convert it to a clone)"
  exit 0
fi
if [[ -e "$dir/.git" ]]; then
  git -C "$dir" config code-factory.repo "$repo_root"
  echo "exists: $dir"
  exit 0
fi
url=$(git remote get-url origin 2>/dev/null || true)
track() {
  git -C "$dir" config "branch.$branch.remote" origin
  git -C "$dir" config "branch.$branch.merge" "refs/heads/$branch"
}
if [[ -n $url ]] && git ls-remote --exit-code --heads origin "$branch" >/dev/null 2>&1; then
  git clone -q --single-branch -b "$branch" "$url" "$dir"
  echo "cloned: $dir ($branch from origin)"
elif git show-ref --verify --quiet "refs/heads/$branch"; then
  git clone -q --single-branch -b "$branch" "$common_dir" "$dir"
  if [[ -n $url ]]; then git -C "$dir" remote set-url origin "$url"; track
  else git -C "$dir" remote remove origin; fi
  echo "cloned: $dir ($branch from the local branch)"
else
  git init -q -b "$branch" "$dir"
  [[ -n $url ]] && { git -C "$dir" remote add origin "$url"; track; }
  printf 'worktrees/\nscratch/\nscratch-*/\n' > "$dir/.gitignore"
  mkdir -p "$dir/projects"
  echo "created: $dir ($branch, new)"
fi
git -C "$dir" config code-factory.repo "$repo_root"

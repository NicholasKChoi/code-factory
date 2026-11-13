#!/usr/bin/env bash
# Converts a state dir that is a git worktree (older init-state.sh) into a standalone clone, in place.
# Usage: migrate-state.sh <state-dir>
# Files in the state dir stay where they are, so uncommitted state and task worktrees under
# worktrees/ are untouched; only .git changes from a file into a directory. The clone takes every
# commit of the state branch from the code repo, including unpushed ones, and its origin is the code
# repo's origin. Removing the old .git/worktrees/<name> entry may need a normal shell; the script says so.
# Exit 3, before any change: a sandbox bind-mounts the worktree's .git file read-only, so it cannot be
# replaced from inside one; the script prints the command to run from a normal shell instead.
set -euo pipefail
dir=$1
[[ $dir != /* ]] && dir="$PWD/$dir"
if [[ ! -f "$dir/.git" ]]; then
  echo "not a worktree: $dir"
  exit 0
fi
normal_shell() {
  echo "normal-shell: the sandbox mounts $dir/.git read-only; run from a shell outside Claude Code:"
  echo "  bash '$(realpath "${BASH_SOURCE[0]}")' '$dir'"
  exit 3
}
# A mount point cannot be unlinked (EBUSY). mountinfo field 5 is the mount point, spaces as \040.
if [[ -r /proc/self/mountinfo ]] &&
   awk '{print $5}' /proc/self/mountinfo | sed 's/\\040/ /g' | grep -Fxq "$dir/.git"; then
  normal_shell
fi
gitdir=$(git -C "$dir" rev-parse --path-format=absolute --git-dir)
common_dir=$(git -C "$dir" rev-parse --path-format=absolute --git-common-dir)
branch=$(git -C "$dir" symbolic-ref --short HEAD)
url=$(git -C "$common_dir" remote get-url origin 2>/dev/null || true)
tmp=$(mktemp -d "$dir/.migrate.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
git clone -q --no-checkout --single-branch -b "$branch" "$common_dir" "$tmp/clone"
if [[ -n $url ]]; then
  git -C "$tmp/clone" remote set-url origin "$url"
  git -C "$tmp/clone" config "branch.$branch.remote" origin
  git -C "$tmp/clone" config "branch.$branch.merge" "refs/heads/$branch"
else
  git -C "$tmp/clone" remote remove origin
fi
rm "$dir/.git" 2>/dev/null || normal_shell
mv "$tmp/clone/.git" "$dir/.git"
git -C "$dir" reset -q
git -C "$dir" config code-factory.repo "$(dirname "$common_dir")"
[[ -n $url ]] && git -C "$dir" fetch -q origin 2>/dev/null || true
echo "migrated: $dir ($branch, now a clone)"
git -C "$dir" status --short
if rm -rf "$gitdir" 2>/dev/null && [[ ! -e $gitdir ]]; then
  echo "removed: $gitdir"
else
  echo "cleanup: run from a normal shell: rm -rf '$gitdir'"
fi

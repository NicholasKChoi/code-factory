#!/usr/bin/env bash
# Prints a record of a work tree's uncommitted state, taken before and after a mutation check
# (references/common.md, Tests) so the two can be compared.
# Usage: tree-record.sh <dir>
# Output, in order:
#   the `git status --porcelain --untracked-files=all` listing of <dir>, one line per path, none when clean
#   hash <sha>     the last line: one content hash over `git diff --binary HEAD` and the path and
#                  content hash of every untracked, non-ignored file. It changes when a tracked change
#                  or the content of an untracked file changes, and when an untracked file is added,
#                  removed, or renamed. Ignored files do not count.
# Exits: 0 success; 1 <dir> is missing or not a git work tree, or any git command failed (no `hash`
# line is printed, so two failed records can never compare equal); 2 usage, including an empty <dir>.
set -euo pipefail

[[ $# -eq 1 && -n $1 ]] || { echo "usage: tree-record.sh <dir>" >&2; exit 2; }
dir=$1

status=$(git -C "$dir" status --porcelain --untracked-files=all) || exit 1
tracked=$(git -C "$dir" diff --binary HEAD | git hash-object --stdin) || exit 1
untracked=$(git -C "$dir" ls-files -z --others --exclude-standard |
  while IFS= read -r -d '' path; do
    sum=$(git -C "$dir" hash-object -- "$path") || exit 1
    printf '%s %s\n' "$sum" "$path"
  done | git hash-object --stdin) || exit 1
hash=$(printf '%s\n%s\n' "$tracked" "$untracked" | git hash-object --stdin) || exit 1

[[ -z $status ]] || printf '%s\n' "$status"
printf 'hash %s\n' "$hash"

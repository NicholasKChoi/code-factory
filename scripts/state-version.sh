#!/usr/bin/env bash
# Compares a state dir's REPO.md stateVersion with the plugin's migrations.
# Usage: state-version.sh <state-dir>
# Prints `current <n> target <m>`, then one line per pending migration: `<file> required|optional`.
# A REPO.md without stateVersion is version 0. Exit 0 when current, 1 when behind, 2 when REPO.md is missing.
set -euo pipefail
dir=$1
migrations=$(dirname "${BASH_SOURCE[0]}")/../migrations
[[ -f $dir/REPO.md ]] || { echo "no REPO.md in $dir"; exit 2; }
current=$(sed -n 's/^stateVersion:[[:space:]]*\([0-9][0-9]*\).*/\1/p' "$dir/REPO.md" | head -1)
current=$((10#${current:-0}))
target=0
pending=()
for f in "$migrations"/[0-9][0-9][0-9]-*; do
  [[ -e $f ]] || continue
  n=$((10#$(basename "$f" | cut -c1-3)))
  (( n > target )) && target=$n
  if (( n > current )); then
    kind=optional
    [[ $(head -5 "$f") == *'required: yes'* ]] && kind=required
    pending+=("$(realpath "$f") $kind")
  fi
done
echo "current $current target $target"
(( ${#pending[@]} )) && printf '%s\n' "${pending[@]}"
(( current >= target ))

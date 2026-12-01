#!/usr/bin/env bash
# Checks the plugin's migration numbering: unique, numbered from 001 (000 is rejected), contiguous, and the highest equal to the
# stateVersion in templates/REPO.md. Reads the plugin tree this script lives in; takes no arguments.
# A migration's number is the leading three digits (base 10) of a migrations/[0-9][0-9][0-9]-* file,
# whatever its extension, as scripts/state-version.sh reads it.
# Prints one line per violation naming the files or numbers. Exit 0 when all rules hold, 1 otherwise.
set -euo pipefail
root=$(dirname "${BASH_SOURCE[0]}")/..
fail=0
violation() { echo "$1"; fail=1; }

declare -A files
for f in "$root"/migrations/[0-9][0-9][0-9]-*; do
  [[ -e $f ]] || continue
  name=$(basename "$f")
  n=$((10#${name:0:3}))
  (( n == 0 )) && violation "migration $name is numbered 000; numbering starts at 001"
  files[$n]+="${files[$n]:+ }$name"
done

highest=0
for n in "${!files[@]}"; do
  (( n > highest )) && highest=$n
  read -ra names <<<"${files[$n]}"
  (( ${#names[@]} > 1 )) && violation "duplicate migration number $(printf '%03d' "$n"): ${names[*]}"
done
for ((n = 1; n <= highest; n++)); do
  [[ -n ${files[$n]:-} ]] || violation "missing migration number $(printf '%03d' "$n")"
done

template=$root/templates/REPO.md
if [[ ! -f $template ]]; then
  violation "templates/REPO.md is missing"
else
  version=$(sed -n 's/^stateVersion:[[:space:]]*\([0-9][0-9]*\).*/\1/p' "$template" | head -1)
  if [[ -z $version ]]; then
    violation "templates/REPO.md has no stateVersion"
  elif (( 10#$version != highest )); then
    violation "stateVersion $((10#$version)) in templates/REPO.md does not match the highest migration number $highest"
  fi
fi
exit "$fail"

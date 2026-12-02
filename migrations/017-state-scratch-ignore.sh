#!/usr/bin/env bash
# required: no
# unattended: yes
# Keeps agent scratch directories out of the state branch. Adds `scratch/` and `scratch-*/` to the
# state dir's .gitignore (created when absent; every existing line kept, a missing final newline
# supplied, only absent rules added), then untracks in the index only (`git rm -r --cached`; files stay
# on disk) every tracked path the ignore rules now match, and prints how many. Does not commit; the
# upgrade flow commits state. A state dir that is not a git repo still gets the .gitignore update.
# A second run changes nothing and says so.
# Exit 0; exit 1 when listing or untracking the tracked paths fails.
# Usage: 017-state-scratch-ignore.sh <state-dir>
set -euo pipefail
if (( $# != 1 )); then
  echo "usage: 017-state-scratch-ignore.sh <state-dir>" >&2
  exit 2
fi
dir=$1
ignore="$dir/.gitignore"
added=0
if [[ -s $ignore && -n $(tail -c 1 "$ignore") ]]; then
  printf '\n' >> "$ignore"
fi
for rule in 'scratch/' 'scratch-*/'; do
  if ! grep -qxF -- "$rule" "$ignore" 2>/dev/null; then
    printf '%s\n' "$rule" >> "$ignore"
    added=$((added + 1))
  fi
done
echo "added $added rule(s) to $ignore"

top=$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null || true)
untracked=0
if [[ -n $top && $(cd "$dir" && pwd -P) == "$(cd "$top" && pwd -P)" ]]; then
  list=$(mktemp)
  trap 'rm -f "$list"' EXIT
  git -C "$dir" ls-files -z --cached --ignored --exclude-standard > "$list"
  if [[ -s $list ]]; then
    untracked=$(tr -cd '\0' < "$list" | wc -c)
    xargs -0 -a "$list" git -C "$dir" rm -r --cached -q --
  fi
fi
if (( added == 0 && untracked == 0 )); then
  echo "scratch ignore rules already in place; nothing to change"
else
  echo "untracked $untracked path(s) now ignored"
fi

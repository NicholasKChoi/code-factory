#!/usr/bin/env bash
# Decides whether an open PR meets Auto-merge's checks condition at its current head, for a PR
# opened in an earlier pass. Reads only: it never readies, merges, or edits a PR.
# Usage: checks-evidence.sh <host/owner/repo> <pr> <recorded-head> <project-dir> [bound-seconds]
#   <recorded-head>  checkpoint.json openPRs.<pr>.headSha; "" when none is recorded
#   <project-dir>    holds the run logs, reports/run-*.md; its grandparent is the factory dir whose
#                    REPO.md autoMerge.requiredChecks required-checks.py reads, before any gh call
#   [bound-seconds]  how long the CI watch may run, default 300; ci-wait.py polls every 30 seconds
# The current head is the PR's headRefOid from GitHub, never the recorded head. With requiredChecks
# empty, a run-log line `#<pr> babysit: GREEN at <current head>` counts only when the current head
# equals the recorded head; with it non-empty no logged GREEN counts, since one predates the
# required-name check. Otherwise ci-wait.py runs with --factory and --bound.
# Prints one line on stdout: the outcome and the head it judged (ci-wait.py's output goes to stderr).
# Exit 0: qualified, by a logged GREEN at the current head or a ci-wait.py pass in this call.
# Exit 1: gh pr view failed or returned no head (nothing else ran), or ci-wait.py exited 1.
# Exit 2: usage error; no gh call.
# Exit 5: autoMerge.requiredChecks could not be read (required-checks.py's stderr says why); no gh
#   call, and the line does not read as qualified.
# Exit 124: checks still pending at the bound, or a required check still absent or pending (the
#   line names each).
# Any other non-zero: ci-wait.py's exit (a check failed, no checks, or gh errored).
set -uo pipefail

CONFIG=5

usage() {
  echo "usage: checks-evidence.sh <host/owner/repo> <pr> <recorded-head> <project-dir> [bound-seconds]" >&2
  exit 2
}

[[ $# -eq 4 || $# -eq 5 ]] || usage
repo=$1 pr=$2 recorded=$3 project=$4 bound=${5:-300}
[[ -n $repo && $pr =~ ^[1-9][0-9]*$ && -n $project ]] || usage
[[ $bound =~ ^[1-9][0-9]*$ ]] || usage
scripts=$(dirname "${BASH_SOURCE[0]}")
factory=$(dirname "$(dirname "$project")")

if ! required=$(python3 "$scripts/required-checks.py" "$factory"); then
  echo "#$pr: checks not judged (autoMerge.requiredChecks in $factory/REPO.md is unreadable)"
  exit "$CONFIG"
fi

if ! head=$(gh pr view "$pr" --repo "$repo" --json headRefOid --jq .headRefOid); then
  echo "#$pr: no current head (gh pr view failed)"
  exit 1
fi
if [[ ! $head =~ ^[0-9a-f]{7,40}$ ]]; then
  echo "#$pr: no current head (gh pr view returned '${head}')"
  exit 1
fi

if [[ -z $required && $head == "$recorded" ]]; then
  shopt -s nullglob
  logs=("$project"/reports/run-*.md)
  if ((${#logs[@]})) && grep -Eq -- "#$pr babysit: GREEN at $head([^0-9a-f]|\$)" "${logs[@]}"; then
    echo "#$pr: qualified at $head (logged babysit GREEN)"
    exit 0
  fi
fi

errs=$(mktemp)
trap 'rm -f "$errs"' EXIT
python3 "$scripts/ci-wait.py" "$repo" "$pr" 30 --factory "$factory" --bound "$bound" 2>"$errs" >&2
code=$?
cat "$errs" >&2
case $code in
  0) echo "#$pr: qualified at $head (checks passed)" ;;
  124)
    missing=$(sed -n -E 's/^ci-wait\.(sh|py): bound [0-9]*s reached; required checks absent or pending: //p' "$errs")
    if [[ -n $missing ]]; then
      echo "#$pr: not qualified at $head (required checks absent or pending after ${bound}s: $missing)"
    else
      echo "#$pr: not qualified at $head (checks still pending after ${bound}s)"
    fi
    ;;
  *) echo "#$pr: not qualified at $head (ci-wait.py exited $code)" ;;
esac
exit "$code"

#!/usr/bin/env bash
# Decides whether an open PR meets Auto-merge's checks condition at its current head, for a PR
# opened in an earlier pass. Reads only: it never readies, merges, or edits a PR.
# Usage: checks-evidence.sh <host/owner/repo> <pr> <recorded-head> <project-dir> <true|false> [bound-seconds]
#   <recorded-head>  checkpoint.json openPRs.<pr>.headSha; "" when none is recorded
#   <project-dir>    holds the run logs, reports/run-*.md
#   <true|false>     REPO.md `babysit`: whether this call may watch CI
#   [bound-seconds]  how long the CI watch may run, default 300; ci-wait.sh polls every 30 seconds
# The current head is the PR's headRefOid from GitHub, never the recorded head. A run-log line
# `#<pr> babysit: GREEN at <current head>` counts only when the current head equals the recorded
# head. Otherwise, with babysit true, ci-wait.sh runs under the bound.
# Prints one line on stdout: the outcome and the head it judged (ci-wait.sh's output goes to stderr).
# Exit 0: qualified, by a logged GREEN at the current head or a ci-wait.sh pass in this call.
# Exit 1: gh pr view failed or returned no head (nothing else ran), or ci-wait.sh exited 1.
# Exit 2: usage error; no gh call.
# Exit 3: not qualified; babysit false, so no CI was watched.
# Exit 124: checks still pending at the bound.
# Any other non-zero: ci-wait.sh's exit (a check failed, no checks, or gh errored).
set -uo pipefail

usage() {
  echo "usage: checks-evidence.sh <host/owner/repo> <pr> <recorded-head> <project-dir> <true|false> [bound-seconds]" >&2
  exit 2
}

[[ $# -eq 5 || $# -eq 6 ]] || usage
repo=$1 pr=$2 recorded=$3 project=$4 babysit=$5 bound=${6:-300}
[[ -n $repo && $pr =~ ^[1-9][0-9]*$ && -n $project ]] || usage
[[ $babysit == true || $babysit == false ]] || usage
[[ $bound =~ ^[1-9][0-9]*$ ]] || usage

if ! head=$(gh pr view "$pr" --repo "$repo" --json headRefOid --jq .headRefOid); then
  echo "#$pr: no current head (gh pr view failed)"
  exit 1
fi
if [[ ! $head =~ ^[0-9a-f]{7,64}$ ]]; then
  echo "#$pr: no current head (gh pr view returned '${head}')"
  exit 1
fi

if [[ $head == "$recorded" ]]; then
  shopt -s nullglob
  logs=("$project"/reports/run-*.md)
  if ((${#logs[@]})) && grep -Eq -- "#$pr babysit: GREEN at $head([^0-9a-f]|\$)" "${logs[@]}"; then
    echo "#$pr: qualified at $head (logged babysit GREEN)"
    exit 0
  fi
fi

if [[ $babysit == false ]]; then
  echo "#$pr: not qualified at $head (no logged babysit GREEN at this head; babysit is false)"
  exit 3
fi

timeout "$bound" bash "$(dirname "${BASH_SOURCE[0]}")/ci-wait.sh" "$repo" "$pr" 30 >&2
code=$?
case $code in
  0) echo "#$pr: qualified at $head (checks passed)" ;;
  124) echo "#$pr: not qualified at $head (checks still pending after ${bound}s)" ;;
  *) echo "#$pr: not qualified at $head (ci-wait.sh exited $code)" ;;
esac
exit "$code"

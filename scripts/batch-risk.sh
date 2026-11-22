#!/usr/bin/env bash
# Decides a Batch gate's risk-keyed steps (commands/manage.md Batch gate) from its members' risks.
# Usage: batch-risk.sh <branch> <low|standard|high> [<branch> <risk> ...]
#   One pair per batch member, bottom-up. Members only: a base-only branch is never passed.
# Output, exit 0, in this order:
#   risk: <low|standard|high>     the batch risk, the highest risk among the members
#   tech-lead: <sonnet|opus>      sonnet for a low or standard batch, opus for a high one; the table's
#                                 model only, before any REPO.md `models` override
#   simplify: <run|none>          run when any member is high, else none
#   member: <branch> <trim|skip>  one per member, in input order: trim for a high member, skip for
#                                 every other
# A risk word other than exactly `low`, `standard`, or `high` counts as `high` for that member, with
# one warning line on stderr naming the branch and the word; the exit is still 0.
# Exits: 0 decided; 2 usage (no arguments or an odd argument count), with nothing on stdout.
# Reads no file and calls nothing.
set -euo pipefail

if (( $# == 0 || $# % 2 != 0 )); then
  echo "usage: batch-risk.sh <branch> <low|standard|high> [<branch> <risk> ...]" >&2
  exit 2
fi

rank_low=0 rank_standard=1 rank_high=2
batch=$rank_low
members=()
while (( $# )); do
  branch=$1 word=$2
  shift 2
  case $word in
    low) rank=$rank_low ;;
    standard) rank=$rank_standard ;;
    high) rank=$rank_high ;;
    *)
      echo "batch-risk.sh: unknown risk '$word' for $branch; counted as high" >&2
      rank=$rank_high
      ;;
  esac
  if (( rank > batch )); then batch=$rank; fi
  if (( rank == rank_high )); then members+=("$branch trim"); else members+=("$branch skip"); fi
done

case $batch in
  "$rank_low") echo "risk: low"; echo "tech-lead: sonnet"; echo "simplify: none" ;;
  "$rank_standard") echo "risk: standard"; echo "tech-lead: sonnet"; echo "simplify: none" ;;
  *) echo "risk: high"; echo "tech-lead: opus"; echo "simplify: run" ;;
esac
for m in "${members[@]}"; do
  echo "member: $m"
done

#!/usr/bin/env bash
# Auto-merge's one merge call and its decline-line rule (manage.md, Auto-merge). The manager judges
# whether a PR qualifies; this script does everything after that, so every caller merges the same way.
# Usage: merge.sh run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <admin> [trailer]
#        merge.sh decline <project-dir> <pr> <class> [detail] [head]
#
# run: prepares the commit message (merge-message.sh prepare), reads the PR's base branch
#   (`gh pr view --json baseRefName`) and REPO.md `baseBranch` (<project-dir>/../../REPO.md, its
#   column-0 frontmatter line, quotes and a ` #` comment dropped), and goes on only when both are
#   non-empty and equal; then runs `gh pr ready`, then
#   `gh pr merge --<method> --match-head-commit <pin>` (with `--admin` when <admin> is true, and
#   `--subject`/`--body-file` exactly when prepare printed them), then always merge-message.sh clean.
#   Every value reaches gh as one argument, never through a shell string.
#   <pin>    the head the qualifying evidence judged: 7 to 40 hex digits
#   <admin>  true or false (REPO.md autoMerge.admin)
#   [trailer] the co-author trailer line; empty or absent: none
#   Prints one result line:
#     merged #<pr> at <pin>                                   exit 0
#     declined #<pr> merge-failed: <detail>                   exit 3
#   <detail> is prepare's output line; or, with no ready or merge run, `PR base read failed`,
#   `no baseBranch in REPO.md`, or `PR base <base> is not baseBranch <baseBranch>`; or
#   `gh pr ready: <first stderr line>` (no merge ran, the PR
#   keeps its state); or `gh pr merge: <first stderr line>`, then `; head moved from <pin> to <head>`
#   when one diagnostic `gh pr view` read finds another head (that head is never a pin). A clean that
#   fails adds a line `issue: <clean's output>` and changes no exit. Nothing is retried.
#
# decline: applies the repeat rule of declines.py to the PR's latest decline line in
#   <project-dir>/reports/run-*.md (logs in name order, lines in file order; a later
#   `resolved: PR #<pr> <file> (merged)` or `(closed)` line clears it). Prints
#   `needs-you: #<pr> not auto-merged: <class>[ <detail>][ head <head>]` for the manager to log (with
#   its time prefix), or nothing. The line prints when there is no latest decline, its class differs,
#   or its class cannot be read. For the same class, stack, no-head, checks-pending, checks-failed, and
#   merge-failed never print; risk, gate, and stale-body print only when <head> is given and the
#   latest line carries no head or one that is not the same commit (one a prefix of the other).
#   <class>  risk | gate | stale-body | stack | no-head | checks-pending | checks-failed | merge-failed
#   [head]   the PR's recorded head, 7 to 40 lowercase hex digits; empty or absent: none
#   A detail that ends in ` head <hex>` (or is `head <hex>`) would fake a carried head, so it is
#   dropped: the call goes on as with an empty detail, then prints one more line
#   `issue: #<pr> decline detail dropped: ...`, printed whether or not the decline line printed.
#   Exit 0 in each case.
#
# Exit 2: usage error (argument count, a non-numeric pr, a bad method, pin, admin, class, or head, a
#   missing project dir, a trailer or detail holding a line break), with a stderr message; no gh call.
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")
CLASSES="risk gate stale-body stack no-head checks-pending checks-failed merge-failed"

usage() {
  [[ -n ${1-} ]] && echo "merge.sh: $1" >&2
  echo "usage: merge.sh run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <true|false> [trailer]" >&2
  echo "       merge.sh decline <project-dir> <pr> <class> [detail] [head]" >&2
  exit 2
}

nl=$'\n'
case ${1-}:$# in
  run:7 | run:8)
    repo=$2 pr=$3 project=$4 method=$5 pin=$6 admin=$7 trailer=${8-}
    [[ $method =~ ^(squash|merge|rebase)$ ]] || usage "bad method: $method"
    [[ $pin =~ ^[0-9a-f]{7,40}$ ]] || usage "bad pin: '$pin'"
    [[ $admin =~ ^(true|false)$ ]] || usage "admin is not true or false: $admin"
    [[ $trailer != *"$nl"* ]] || usage "trailer holds a line break" ;;
  decline:4 | decline:5 | decline:6)
    project=$2 pr=$3 class=$4 detail=${5-} head=${6-}
    [[ " $CLASSES " == *" $class "* ]] || usage "unknown class: $class"
    [[ -z $head || $head =~ ^[0-9a-f]{7,40}$ ]] || usage "bad head: '$head'"
    [[ $detail != *"$nl"* ]] || usage "detail holds a line break" ;;
  *) usage ;;
esac
[[ $pr =~ ^[1-9][0-9]*$ ]] || usage "pr is not a number: $pr"
[[ -d $project ]] || usage "no project dir: $project"

if [[ $1 == decline ]]; then
  python3 - "$here" "$project" "$pr" "$class" "$detail" "$head" <<'PY'
import os, sys

here, project, pr, cls, detail, head = sys.argv[1:7]
sys.path.insert(0, os.path.abspath(here))
import declines

dropped = bool(detail) and declines.carried_head(" " + detail) is not None
if dropped:
    detail = ""
if declines.prints(declines.latest(project, pr), cls, head or None):
    print("needs-you: #%s not auto-merged: %s" % (pr, " ".join(
        p for p in (cls, detail, head and "head " + head) if p)))
if dropped:
    print("issue: #%s decline detail dropped: it ended in a head SHA, which only the head argument "
          "may carry" % pr)
PY
  exit 0
fi

first_line() { sed -n '/./{p;q}' <<< "$1"; }

clean() {
  local out
  out=$(bash "$here/merge-message.sh" clean "$project" "$pr" 2>&1) || echo "issue: ${out:-merge-message.sh clean failed}"
}

declined() {
  echo "declined #$pr merge-failed: $1"
  clean
  exit 3
}

prep=$(bash "$here/merge-message.sh" prepare "$repo" "$pr" "$project" "$method" "$trailer" 2>&1)
code=$?
if ((code != 0)); then
  echo "declined #$pr merge-failed: $(first_line "${prep:-merge-message.sh prepare exited $code}")"
  exit 3
fi
subject=$(sed -n 's/^subject: //p' <<< "$prep")
body=$(sed -n 's/^body-file: //p' <<< "$prep")

# A stacked child still based on its parent's branch would merge into that branch, which a revert on
# the base branch does not undo.
base=$(gh pr view "$pr" --repo "$repo" --json baseRefName -q .baseRefName 2>/dev/null) || base=""
[[ -n $base ]] || declined "PR base read failed"
want=$(python3 - "$here" "$project/../../REPO.md" <<'PY'
import os, sys
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import next as nx
print(nx.frontmatter_value(nx.read(sys.argv[2]), "baseBranch") or "")
PY
) || want=""
[[ -n $want ]] || declined "no baseBranch in REPO.md"
[[ $base == "$want" ]] || declined "PR base $base is not baseBranch $want"

err=$(gh pr ready "$pr" --repo "$repo" 2>&1 >/dev/null) ||
  declined "gh pr ready: $(first_line "${err:-exited non-zero}")"

args=(pr merge "$pr" --repo "$repo" "--$method" --match-head-commit "$pin")
[[ $admin == true ]] && args+=(--admin)
[[ -n $subject && -n $body ]] && args+=(--subject "$subject" --body-file "$body")
if ! err=$(gh "${args[@]}" 2>&1 >/dev/null); then
  why="gh pr merge: $(first_line "${err:-exited non-zero}")"
  head=$(gh pr view "$pr" --repo "$repo" --json headRefOid -q .headRefOid 2>/dev/null) || head=""
  [[ -n $head && $head != "$pin"* ]] && why+="; head moved from $pin to $head"
  declined "$why"
fi
echo "merged #$pr at $pin"
clean
exit 0

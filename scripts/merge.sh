#!/usr/bin/env bash
# Auto-merge's qualification decision, its one merge call, its decline-line rule, the list of open
# declines, and the base merge that gives a checks-failed PR a new head (manage.md, Auto-merge and run
# step 0.5). The manager passes its gate judgment and checks result to qualify and acts on the exit, so
# every caller decides and merges the same way.
# Usage: merge.sh qualify <host/owner/repo> <pr> <project-dir> <caller> <log> <gate> <checks>
#        merge.sh run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <admin> [trailer]
#        merge.sh decline <project-dir> <pr> <class> [detail] [head]
#        merge.sh open <project-dir>
#        merge.sh refresh <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>
#
# qualify: decides whether the PR qualifies (scripts/automerge.py; its docstring states each class).
#   <caller>  batch | babysit | open-pr
#   <log>     the current run log; stale-body.sh check appends to it
#   <gate>    pass | fail: every gate passed and no human-stop or other open needs-you: line is on it
#   <checks>  none, or <exit>:<line>: the integer exit and the output line of the ci-wait.sh or
#             checks-evidence.sh call that judged the head; <line> holds no line break
#   Checks, in order, each before any gh call or file write; the first that fails decides:
#   1. the arguments (exit 2);
#   2. REPO.md (<project-dir>/../../REPO.md) autoMerge.maxMergeRisk: an unknown value is exit 2;
#      empty, absent, or no REPO.md is exit 4, so 3 and 4 are then not checked;
#   3. autoMerge.requireChecks (same block, same unquoting): true or false, absent or empty reading
#      as true, any other value exit 2; true needs <checks> <exit>:<line>, false needs none (exit 2);
#   4. checkpoint.json and TASK-GRAPH.md readable (exit 2).
#   Then the classes risk, gate, stale-body, stack, no-head, checks-pending, checks-failed, in that
#   order; stale-body.sh check runs only once risk and gate hold. Output and exit:
#     qualified #<pr> <pin>                     exit 0; the pin is never empty
#     what merge.sh decline prints for the first unmet class, its detail, and the recorded head
#       (nothing when the repeat rule holds the line back)  exit 3
#     (nothing)                                 exit 4: maxMergeRisk empty, nothing qualifies
#   It writes nothing but what stale-body.sh check writes, and never runs gh pr ready or merge.
#
# open: prints `open #<pr> needs-you: #<pr> not auto-merged: ...` per PR whose latest decline is open
#   (declines.latest is not None and no graph row with that pr is integrated), in ascending PR order;
#   automerge.py's docstring states the rule. Reads no gh. Exit 0, also when none is open.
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
#   or its class cannot be read. For the same class, stack, no-head, checks-pending, and merge-failed
#   never print; risk, gate, stale-body, and checks-failed print only when <head> is given and the
#   latest line carries no head or one that is not the same commit (one a prefix of the other).
#   <class>  risk | gate | stale-body | stack | no-head | checks-pending | checks-failed | merge-failed
#   [head]   the PR's recorded head, 7 to 40 lowercase hex digits; empty or absent: none
#   A detail that ends in ` head <hex>` (or is `head <hex>`) would fake a carried head, so it is
#   dropped: the call goes on as with an empty detail, then prints one more line
#   `issue: #<pr> decline detail dropped: ...`, printed whether or not the decline line printed.
#   Exit 0 in each case.
#
# refresh: brings a standalone PR declined checks-failed up to date with the base, so CI runs on a new
#   head (scripts/refresh.py). In order, stopping at the first that applies:
#   - skip unless exactly one `graph.sh list` row of <project-dir>/TASK-GRAPH.md has pr <pr>, with
#     milestone none and status in_review or awaiting_merge (a failed graph read is `failed`);
#   - skip unless the PR's latest decline (as decline reads it) is checks-failed carrying a head;
#   - read <project-dir>/checkpoint.json (missing: {}); not a JSON object, or an `openPRs` or
#     `openPRs.<pr>` present and not an object, is `failed`. No gh call comes before this step;
#   - `gh pr view <pr> --json state,headRefOid,baseRefName`: a failed read or no head is `failed`;
#     skip a PR not OPEN or whose base is not <base-branch>;
#   - head not the same commit as the carried head: write it to `openPRs.<pr>.headSha` and print
#     `recorded`, or skip when that field already is the same commit;
#   - skip when the PR's latest `refresh: #<pr> ` line in reports/run-*.md (logs in name order, lines
#     in file order) is `failed` at the same commit as <base-tip>;
#   - `gh api repos/<owner>/<repo>/compare/<base-tip>...<head>`: a failed read or no integer
#     `behind_by` is `failed`; skip at `behind_by` 0;
#   - one `gh api -X PUT repos/<owner>/<repo>/pulls/<pr>/update-branch -f expected_head_sha=<head>`,
#     never repeated: non-zero is `failed` with gh's first stderr line. Then up to
#     CODE_FACTORY_REFRESH_READS (default 12) `gh pr view` head reads, each after
#     CODE_FACTORY_REFRESH_INTERVAL seconds (default 5); the first head not the same commit as <head>
#     is written to `openPRs.<pr>.headSha` and printed as `pushed`; none within the bound is `failed`.
#   The checkpoint write replaces the file atomically (temp file in <project-dir>, then rename), keeps
#   every other key and entry field, and creates `openPRs` or the entry when absent; a failed write is
#   `failed`, naming the head (after a push: the pushed head, not recorded).
#   Two heads are the same commit when one is a prefix of the other. Output:
#     (skip: nothing on stdout, one reason line on stderr)            exit 0
#     refresh: #<pr> recorded at <base-tip> head <head>               exit 0
#     refresh: #<pr> pushed at <base-tip> head <new head>             exit 0
#     refresh: #<pr> failed at <base-tip>: <reason>                   exit 1
#   It never merges, readies, opens, closes, or force-pushes a PR, and writes no file but
#   checkpoint.json.
#
# Exit 2: usage error (argument count, a non-numeric pr, a bad method, pin, admin, class, or head, a
#   missing project dir, a trailer or detail holding a line break; for refresh and qualify, a repo
#   that is not host/owner/repo; for refresh, an empty base branch, a base tip that is not 7 to 40
#   lowercase hex digits, or a refresh environment variable that is not a number of the kind above;
#   for qualify, a bad caller, gate, or <checks>, an empty log, or checks 2 to 4 above; for open, an
#   unreadable TASK-GRAPH.md or run log), with a stderr message; no gh call and no file written.
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")
CLASSES="risk gate stale-body stack no-head checks-pending checks-failed merge-failed"

usage() {
  [[ -n ${1-} ]] && echo "merge.sh: $1" >&2
  echo "usage: merge.sh qualify <host/owner/repo> <pr> <project-dir> <batch|babysit|open-pr> <log> <pass|fail> <none|exit:line>" >&2
  echo "       merge.sh run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <true|false> [trailer]" >&2
  echo "       merge.sh decline <project-dir> <pr> <class> [detail] [head]" >&2
  echo "       merge.sh open <project-dir>" >&2
  echo "       merge.sh refresh <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>" >&2
  exit 2
}

nl=$'\n'
case ${1-}:$# in
  qualify:8)
    repo=$2 pr=$3 project=$4 caller=$5 log=$6 gate=$7 checks=$8
    [[ $repo =~ ^[^/[:space:]]+/[^/[:space:]]+/[^/[:space:]]+$ ]] || usage "repo is not host/owner/repo: $repo"
    [[ $caller =~ ^(batch|babysit|open-pr)$ ]] || usage "bad caller: $caller"
    [[ -n $log ]] || usage "empty log path"
    [[ $gate =~ ^(pass|fail)$ ]] || usage "gate is not pass or fail: $gate"
    [[ $checks == none || $checks =~ ^[0-9]+: ]] || usage "checks is not none or <exit>:<line>: $checks"
    [[ $checks != *"$nl"* && $checks != *$'\r'* ]] || usage "checks holds a line break" ;;
  open:2) project=$2 ;;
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
  refresh:6)
    repo=$2 pr=$3 project=$4 branch=$5 tip=$6
    [[ $repo =~ ^[^/[:space:]]+/[^/[:space:]]+/[^/[:space:]]+$ ]] || usage "repo is not host/owner/repo: $repo"
    [[ -n $branch ]] || usage "empty base branch"
    [[ $tip =~ ^[0-9a-f]{7,40}$ ]] || usage "bad base tip: '$tip'"
    [[ ${CODE_FACTORY_REFRESH_READS:-12} =~ ^[1-9][0-9]*$ ]] ||
      usage "CODE_FACTORY_REFRESH_READS is not a positive integer"
    [[ ${CODE_FACTORY_REFRESH_INTERVAL:-5} =~ ^[0-9]+(\.[0-9]+)?$ ]] ||
      usage "CODE_FACTORY_REFRESH_INTERVAL is not a non-negative number" ;;
  *) usage ;;
esac
[[ $1 == open || $pr =~ ^[1-9][0-9]*$ ]] || usage "pr is not a number: $pr"
[[ -d $project ]] || usage "no project dir: $project"

if [[ $1 == qualify ]]; then
  exec python3 "$here/automerge.py" qualify "$repo" "$pr" "$project" "$caller" "$log" "$gate" "$checks"
fi
if [[ $1 == open ]]; then
  exec python3 "$here/automerge.py" open "$project"
fi
if [[ $1 == refresh ]]; then
  exec python3 "$here/refresh.py" "$repo" "$pr" "$project" "$branch" "$tip"
fi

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

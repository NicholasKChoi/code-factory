#!/usr/bin/env bash
# Decides whether a Rebases run starts or restarts babysitting, and at which PR and head
# (manage.md, Rebases). It reads state and writes nothing; the manager makes the start.
# Usage: babysit-start.sh <project-dir> <caller> [--in-flight <PR>]... <branch>=<sha>...
#   <project-dir>  the project's state dir; REPO.md is read from realpath <project-dir>/../.. for
#                  babysit
#   <caller>       update-push  a tech-lead update push: the walk list is the pushed PRs of the
#                               stack at their pushed heads, then the rebased children
#                  fixed        a babysitter FIXED push: the FIXED PR at its FIXED SHA, then the
#                               rebased children
#                  direct       any other Rebases run: the rebased children
#   --in-flight <PR>  direct only: a PR of the same stack whose babysitting started in this session
#                  and whose walk has not ended; repeatable
#   <branch>=<sha> the walk list, bottom-up, each branch once with the last tip recorded for it
#                  (sha 7 to 40 lowercase hex digits); the first entry is where the walk starts
#
# Order of checks and reads:
#   1. Arguments; a usage error exits 2 before any file is read.
#   2. REPO.md and its babysit value, on every call.
#   3. Skip rules, from the arguments and babysit alone, before the graph or checkpoint is read:
#      babysit false with update-push or direct; direct with any --in-flight PR. fixed is never
#      skipped: it continues a walk already running.
#   4. Otherwise `graph.py <project-dir>/TASK-GRAPH.md list branch pr` gives each listed branch's PR
#      (exactly one row per branch, a bare PR number), and <project-dir>/checkpoint.json gives
#      openPRs.<PR>.headSha. Every listed entry's recorded head must equal its sha.
#
# Stdout:
#   start #<PR> <branch> <sha>   exit 0, for the first listed entry
#   skip: <reason>               exit 0, naming the rule that decided
#   head-mismatch #<PR> <branch>: recorded <sha>|none, passed <sha>
#                                exit 3, one line per entry whose recorded head is absent or differs
#   nothing                      on exit 1 or 2
# Exit codes:
#   0  a start or skip line was printed
#   1  read failure, with a stderr message: no project dir or REPO.md, a babysit value other than
#      true or false (absent included); on the start path only, an unreadable graph or checkpoint,
#      a listed branch with no graph row, more than one, or a PR cell that is not a number, or an
#      openPRs entry that is not an object or whose headSha is not a string
#   2  usage error, with a stderr message: unknown caller, no entry, a malformed <branch>=<sha>, a
#      bad branch name or sha, a repeated branch, --in-flight after an entry, without a value, with a
#      value that is not a PR number, or with a caller other than direct
#   3  head mismatch on the start path; no start line
set -euo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

usage() {
  [[ -n ${1-} ]] && echo "babysit-start.sh: $1" >&2
  echo "usage: babysit-start.sh <project-dir> update-push|fixed|direct [--in-flight <PR>]... <branch>=<sha>..." >&2
  exit 2
}
fail() { echo "babysit-start.sh: $1" >&2; exit 1; }

(($# >= 2)) || usage
project=$1 caller=$2
shift 2
case $caller in update-push | fixed | direct) ;; *) usage "unknown caller: '$caller'" ;; esac

in_flight=() entries=()
while (($#)); do
  if [[ $1 == --in-flight ]]; then
    ((${#entries[@]} == 0)) || usage "--in-flight comes before the entries"
    (($# >= 2)) || usage "--in-flight needs a PR number"
    [[ $2 =~ ^[1-9][0-9]*$ ]] || usage "bad --in-flight PR: '$2'"
    in_flight+=("$2")
    shift 2
  else
    entries+=("$1")
    shift
  fi
done
((${#in_flight[@]} == 0)) || [[ $caller == direct ]] || usage "--in-flight is accepted only with direct"
((${#entries[@]})) || usage "no <branch>=<sha> entry"

branches=() shas=()
for e in "${entries[@]}"; do
  [[ $e == *=* ]] || usage "malformed entry: '$e'"
  b=${e%=*} s=${e##*=}
  [[ -n $b && $b != -* ]] && git check-ref-format --branch "$b" >/dev/null 2>&1 ||
    usage "bad branch name in entry: '$e'"
  [[ $s =~ ^[0-9a-f]{7,40}$ ]] || usage "bad sha in entry: '$e'"
  for seen in ${branches[@]+"${branches[@]}"}; do
    [[ $seen != "$b" ]] || usage "branch repeated: $b"
  done
  branches+=("$b") shas+=("$s")
done

[[ -d $project ]] || fail "no project dir: $project"
factory=$(realpath "$project/../..")
[[ -f $factory/REPO.md ]] || fail "no REPO.md in $factory"
babysit=$(sed -n 's/^babysit:[[:space:]]*"\{0,1\}\([^"[:space:]#]*\).*/\1/p' "$factory/REPO.md" | head -1)
case $babysit in true | false) ;; *) fail "REPO.md babysit is '$babysit', not true or false" ;; esac

if [[ $babysit == false && $caller != fixed ]]; then
  echo "skip: REPO.md babysit is false, so $caller starts no babysitting"
  exit 0
fi
if ((${#in_flight[@]})); then
  echo "skip: babysitting in flight on$(printf ' #%s' "${in_flight[@]}"), which reaches the rebased PRs"
  exit 0
fi

rows=$(python3 "$here/graph.py" "$project/TASK-GRAPH.md" list branch pr 2>&1) ||
  fail "graph.py list: $rows"

python3 - "$project/checkpoint.json" "$rows" "${branches[@]}" -- "${shas[@]}" <<'PY'
import json, re, sys

path, rows, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
cut = rest.index("--")
branches, shas = rest[:cut], rest[cut + 1:]


def fail(msg):
    print("babysit-start.sh: " + msg, file=sys.stderr)
    sys.exit(1)


cells = [line.split("\t") for line in rows.splitlines()]
prs = {}
for b in branches:
    mine = [c for c in cells if len(c) == 3 and c[1] == b]
    if len(mine) != 1:
        fail("%d graph rows have branch %s" % (len(mine), b))
    if not re.fullmatch(r"[1-9][0-9]*", mine[0][2]):
        fail("graph row %s for branch %s has PR '%s', not a PR number" % (mine[0][0], b, mine[0][2]))
    prs[b] = mine[0][2]

try:
    with open(path) as f:
        checkpoint = json.load(f)
except (OSError, ValueError) as e:
    fail("cannot read %s: %s" % (path, e))
if not isinstance(checkpoint, dict):
    fail("%s is not a JSON object" % path)
open_prs = checkpoint.get("openPRs", {})
if not isinstance(open_prs, dict):
    fail("%s openPRs is not an object" % path)

stale = []
for b, sha in zip(branches, shas):
    entry = open_prs.get(prs[b], {})
    if not isinstance(entry, dict):
        fail("%s openPRs.%s is not an object" % (path, prs[b]))
    head = entry.get("headSha")
    if head is not None and not isinstance(head, str):
        fail("%s openPRs.%s.headSha is not a string" % (path, prs[b]))
    if head != sha:
        stale.append("head-mismatch #%s %s: recorded %s, passed %s" % (prs[b], b, head or "none", sha))
if stale:
    print("\n".join(stale))
    sys.exit(3)
print("start #%s %s %s" % (prs[branches[0]], branches[0], shas[0]))
PY

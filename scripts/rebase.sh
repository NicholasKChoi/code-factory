#!/usr/bin/env bash
# Rebases a stack of open-PR branches onto their parent after the parent moved, or one open PR with
# no PR below or above it, standalone or milestone, onto the base it fell behind (manage.md,
# Rebases): checks the whole stack, then replays, verifies, and force-pushes each child bottom-up,
# stopping at the first failure. It never resolves a conflict, edits a PR, re-points a base, or merges.
# Usage: rebase.sh <project-dir> [--caller <caller>] <parent> <old-tip> [--merged <merged>] <child>...
#        rebase.sh <project-dir> [--caller behind] <parent> fork --expect <tip> <child>
#   <project-dir>  the project's state dir; REPO.md is read from realpath <project-dir>/../.. for
#                  host, repo, prAuthor, and baseBranch
#   --caller <caller>  the manage.md Rebases caller: update-push, fixed, automerge, reconcile, behind,
#                  or direct. With it the script records each pushed head and ends stdout with one
#                  `action:` line (below). `behind` is accepted only with the fork form, and the fork
#                  form with --caller only with `behind`. Without it, output and checkpoint.json are
#                  what they were before --caller existed.
#   <parent>       the branch the lowest child must now sit on; the new parent tip is origin/<parent>
#                  as this script's own fetch sees it
#   <old-tip>      the commit the lowest child was built on (7 to 40 hex digits), or `fork`: the
#                  merge base of origin/<parent> and origin/<child> after step 1's fetch (the fork
#                  form, one PR with no PR below or above it; no --merged)
#   --expect <tip> required with `fork` and accepted only with it (7 to 40 hex digits): the commit
#                  origin/<child> must be at step 1's fetch
#   --merged <merged>  <merged> is the branch that was just merged into <parent>, by Auto-merge or by
#                  hand on GitHub (a merge the manager's reconcile discovers)
#   <child>...     the open-PR branches above, bottom-up
#
# Steps, in order:
#   1. `checkout.py scratch <project-dir> rebase-<parent> origin/<parent>` (characters of <parent>
#      outside [A-Za-z0-9._-] become `-`), which fetches origin; a fetch that falls back to old refs
#      is a failure.
#   2. `gh pr list --repo <host>/<repo> --search "is:open is:pr author:<prAuthor>"
#      --json number,headRefName,baseRefName --limit 100` (the fork form adds mergeStateStatus).
#   3. Stack check, before any push; each rule failing is a base mismatch:
#      - every child is the head of exactly one open PR;
#      - each child's PR base is the child below it; the lowest child's is <parent>, or with --merged
#        <parent> or <merged>;
#      - no open PR is based on the top child, and none is based on a lower child unless its head is
#        the next child (PRs based on <parent> or <merged> are not checked);
#      - each child's old parent tip (<old-tip> for the lowest, origin/<child below> for the rest) is
#        an ancestor of origin/<child>, with at least one commit above it;
#      - without --merged: <old-tip> is not origin/<parent> and equals the merge base of
#        origin/<parent> and origin/<lowest child>;
#      - fork form only: the child's PR reads mergeStateStatus DIRTY or BEHIND; `graph.py
#        <project-dir>/TASK-GRAPH.md list` has exactly one row whose branch is <child>, and it has
#        status `in_review`, whatever its milestone (a graph that cannot be read is exit 1); `fork`
#        resolves to a merge base (none is a mismatch), and origin/<child> is the commit <tip> names.
#   4. Per child, bottom-up, on a detached HEAD at origin/<child>:
#      replay: `git rebase --onto <new parent tip> <old parent tip>`; a commit already on the new
#        parent (patch-identical) is dropped by git;
#      verify: the new parent tip is an ancestor of HEAD, and the commits above it are the child's own
#        commits (old parent tip..origin/<child>), matched by author, author date, and message, in
#        order, less only those patch-identical to a commit in origin/<child>..<new parent tip>;
#      push: `push.py <scratch> --force-with-lease=<child>:<origin/<child> from step 1>
#        HEAD:refs/heads/<child>`, so a child that moved on origin after step 1 is rejected.
#      The pushed tip is the next child's new parent tip; the child's step-1 origin tip is the next
#      child's old parent tip.
#   5. On every exit after step 1: `git rebase --abort` when a rebase is stopped, then
#      `checkout.py remove <project-dir> rebase-<parent>`.
#
# Stdout:
#   pushed <child> <sha> from <old>  right after each push, on every exit; <old> is origin/<child> from
#                                   step 1, the next child's old parent tip
#   <outcome> <child>: <cause>; unprocessed above: <child>... | none
#                                   on exit 1, 3, or 4 (not when a signal ends the run), after the
#                                   pushed lines and before any cleanup line; <child> is where it
#                                   stopped and <outcome> is `failed`, `conflict`, or `base-mismatch`
#   cleanup: <text>                 the scratch could not be removed; the exit code is unchanged
#   action: <next>                  with --caller only: exactly one, the last line, on every exit
#                                   path after --caller parsed (a signal exit included), from the
#                                   exit code:
#                                   0 automerge, reconcile    action: bookkeeping
#                                   0 behind                  action: resync <child>
#                                   0 update-push, fixed, direct  action: babysit-start
#                                   3 behind                  action: rebase-agent one-pr <child>
#                                   3 other callers           action: rebase-agent from <child stopped at>
#                                   4 behind, a refusal       action: needs-you
#                                   4 behind, other causes    action: rebase-agent whole-stack
#                                   4 other callers           action: rebase-agent whole-stack
#                                   1, 2, any other           action: needs-you
#                                   A refusal (owner answer Q219: no agent launch) is a fork-form
#                                   check on the PR itself: its merge state is not DIRTY or BEHIND,
#                                   its graph rows are not exactly one `in_review` row (an
#                                   `awaiting_merge` row included), or origin/<child> is missing or is
#                                   not the --expect tip.
# Head record, with --caller only: after each `pushed` line, openPRs.<PR>.headSha in
#   <project-dir>/checkpoint.json is set to the pushed SHA, the PR being the `pr` cell of the one graph
#   row whose branch is the child (state.py update_checkpoint; other keys kept). No such row, several,
#   a `pr` cell that is not a bare PR number, or a graph or checkpoint that cannot be read or written:
#   one stderr line naming the child, nothing written, exit code and action line unchanged.
# Exit codes:
#   0  every child was rebased, verified, and pushed
#   1  other failure: the checkout call, the fetch, gh, reading the graph (fork form), a rebase that
#      stopped without a conflict, verify, or a push rejected for any reason (lease included); that
#      child and those above it are not pushed, those below it were
#   2  usage error (a --caller value outside the six or missing: nothing on stdout; --caller behind
#      without fork, or fork with another --caller; argument count or form, a bad branch name, old tip, or --expect tip, a child
#      repeated or equal to <parent>, <merged>, or baseBranch, a missing project dir or REPO.md, an
#      empty host, repo, or prAuthor; `fork` without --expect, with --merged anywhere, or with other
#      than one child after `--expect <tip>`; --expect with a hex <old-tip>), with a stderr message,
#      before any checkout or gh call
#   3  conflict: the rebase of <child> stopped on a conflict and was aborted; it and those above it are
#      not pushed, those below it were
#   4  base mismatch: the stack check (with the fork form's checks) failed; nothing was pushed
set -uo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

usage() {
  [[ -n ${1-} ]] && echo "rebase.sh: $1" >&2
  echo "usage: rebase.sh <project-dir> [--caller <caller>] <parent> <old-tip> [--merged <merged>] <child>..." >&2
  echo "       rebase.sh <project-dir> [--caller behind] <parent> fork --expect <tip> <child>" >&2
  exit 2
}

first_line() { sed -n '/./{p;q}' <<< "$1"; }

caller="" stopped="" refused=""
if [[ ${2-} == --caller ]]; then
  case ${3-} in
    update-push | fixed | automerge | reconcile | behind | direct) caller=$3 ;;
    *) usage "--caller takes update-push, fixed, automerge, reconcile, behind, or direct" ;;
  esac
  set -- "$1" "${@:4}"
fi

# The one action line, from the exit code; printed after cleanup so it is the last stdout line.
action() {
  case $1:$caller in
    0:automerge | 0:reconcile) echo "action: bookkeeping" ;;
    0:behind) echo "action: resync ${children[0]}" ;;
    0:*) echo "action: babysit-start" ;;
    3:behind) echo "action: rebase-agent one-pr ${children[0]}" ;;
    3:*) echo "action: rebase-agent from $stopped" ;;
    4:behind) if [[ -n $refused ]]; then echo "action: needs-you"; else echo "action: rebase-agent whole-stack"; fi ;;
    4:*) echo "action: rebase-agent whole-stack" ;;
    *) echo "action: needs-you" ;;
  esac
}
on_exit() {
  local code=$?
  cleanup
  [[ -z $caller ]] || action "$code"
}
cleanup() { :; }
children=()
trap on_exit EXIT
trap 'exit 1' INT TERM

(($# >= 4)) || usage
project=$1 parent=$2 old=$3 merged="" expect=""
shift 3
if [[ $old == fork ]]; then
  for a in "$@"; do [[ $a != --merged ]] || usage "fork does not take --merged"; done
  [[ $1 == --expect ]] || usage "fork needs --expect <tip>"
  (($# == 3)) || usage "fork takes exactly one child after --expect <tip>"
  expect=$2
  shift 2
else
  for a in "$@"; do [[ $a != --expect ]] || usage "--expect is accepted only with fork"; done
  if [[ $1 == --merged ]]; then
    (($# >= 3)) || usage
    merged=$2
    shift 2
  fi
fi
children=("$@")
if [[ $caller == behind && $old != fork ]]; then
  usage "--caller behind takes only the fork form"
elif [[ -n $caller && $caller != behind && $old == fork ]]; then
  usage "the fork form takes only --caller behind"
fi

valid_branch() { [[ $1 != -* ]] && git check-ref-format --branch "$1" >/dev/null 2>&1; }
for b in "$parent" ${merged:+"$merged"} "${children[@]}"; do
  valid_branch "$b" || usage "bad branch name: '$b'"
done
if [[ -n $expect ]]; then
  [[ $expect =~ ^[0-9a-f]{7,40}$ ]] || usage "bad --expect tip: '$expect'"
else
  [[ $old =~ ^[0-9a-f]{7,40}$ ]] || usage "bad old tip: '$old'"
fi
[[ -d $project ]] || usage "no project dir: $project"
factory=$(realpath "$project/../..")
[[ -f $factory/REPO.md ]] || usage "no REPO.md in $factory"
field() { sed -n "s/^$1:[[:space:]]*\"\{0,1\}\([^\"[:space:]#]*\).*/\1/p" "$factory/REPO.md" | head -1; }
host=$(field host) repo=$(field repo) author=$(field prAuthor) base_branch=$(field baseBranch)
for key in host repo author; do
  [[ -n ${!key} ]] || usage "REPO.md has no ${key/author/prAuthor}"
done
seen=" $parent ${merged:+$merged }${base_branch:+$base_branch }"
for c in "${children[@]}"; do
  [[ $seen != *" $c "* ]] || usage "child $c is repeated or is the parent, merged, or base branch"
  seen+="$c "
done

stop() {
  local outcome=$1 code=$2 i=$3 cause=$4 above
  above=${children[*]:i+1}
  stopped=${children[i]}
  printf '%s %s: %s; unprocessed above: %s\n' "$outcome" "${children[i]}" "${cause//$'\n'/ }" "${above:-none}"
  exit "$code"
}

name=rebase-${parent//[^A-Za-z0-9._-]/-}
dir=""
in_rebase() {
  local d
  for d in rebase-merge rebase-apply; do
    [[ -d $(git -C "$dir" rev-parse --path-format=absolute --git-path "$d") ]] && return 0
  done
  return 1
}
gh_err=""
cleanup() {
  local out
  [[ -z $gh_err ]] || rm -f -- "$gh_err"
  [[ -n $dir ]] || return 0
  if in_rebase; then git -C "$dir" rebase --abort >/dev/null 2>&1; fi
  out=$(python3 "$here/checkout.py" remove "$project" "$name" 2>&1) ||
    echo "cleanup: checkout.py remove $name failed: $(first_line "$out")"
}
# Writes openPRs.<PR>.headSha for a pushed child (header, Head record); stdout stays the script's.
record_head() {
  python3 - "$here" "$project" "$1" "$2" <<'PY' >&2
import re, sys

here, project, child, sha = sys.argv[1:5]
sys.path.insert(0, here)


def skip(why):
    print("rebase.sh: head of %s not recorded: %s" % (child, why), file=sys.stderr)
    sys.exit(0)


try:
    import mdtable
    import state

    _, rows = state.graph(project)
    mine = [r for r in rows if r.get("branch") == child]
    if len(mine) != 1:
        skip("%d graph rows have branch %s" % (len(mine), child))
    pr = mine[0].get("pr", "")
    if not re.fullmatch(r"[1-9][0-9]*", pr):
        skip("pr cell '%s' is not a PR number" % pr)

    def put(cp):
        prs = cp.setdefault("openPRs", {})
        if not isinstance(prs, dict):
            raise state.StateError("checkpoint.json openPRs is not an object")
        entry = prs.setdefault(pr, {})
        if not isinstance(entry, dict):
            raise state.StateError("checkpoint.json openPRs.%s is not an object" % pr)
        entry["headSha"] = sha

    state.update_checkpoint(project, put)
except (ImportError, ValueError, OSError) as e:  # mdtable.TableError and StateError are ValueErrors
    skip(e)
PY
}

out=$(python3 "$here/checkout.py" scratch "$project" "$name" "origin/$parent" 2>&1) ||
  stop failed 1 0 "checkout.py scratch: $(first_line "$out")"
dir=$(sed -n 's/^created \(.*\) [0-9a-f]\{40\}$/\1/p' <<< "$out")
[[ -n $dir ]] || stop failed 1 0 "checkout.py scratch printed no checkout: $(first_line "$out")"
if grep -q 'using the last-fetched refs' <<< "$out"; then
  stop failed 1 0 "fetch from origin failed"
fi

gh_err=$(mktemp "${TMPDIR:-/tmp}/rebase-gh.XXXXXX") || stop failed 1 0 "mktemp failed"
fields=number,headRefName,baseRefName
[[ -z $expect ]] || fields+=,mergeStateStatus
prs=$(gh pr list --repo "$host/$repo" --search "is:open is:pr author:$author" \
  --json "$fields" --limit 100 2>"$gh_err") ||
  stop failed 1 0 "gh pr list: $(first_line "$(cat "$gh_err")${prs:-exited non-zero}")"

check=$(python3 - "$prs" "${expect:+fork}" "$parent" "$merged" "${children[@]}" <<'PY'
import json, sys

raw, form, parent, merged, children = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
try:
    prs = json.loads(raw)
    rows = [(str(p["number"]), p["headRefName"], p["baseRefName"]) for p in prs]
    states = {p["headRefName"]: p["mergeStateStatus"] for p in prs} if form else {}
except (ValueError, TypeError, KeyError) as e:
    print("0\tgh pr list output is not a PR list: %s" % e)
    sys.exit(3)


def mismatch(i, why):
    print("%d\t%s" % (i, why))
    sys.exit(1)


lowest = {parent, merged} - {""}
for i, child in enumerate(children):
    mine = [r for r in rows if r[1] == child]
    if len(mine) != 1:
        mismatch(i, "%d open PRs have head %s" % (len(mine), child))
    want = {children[i - 1]} if i else lowest
    if mine[0][2] not in want:
        mismatch(i, "PR #%s base is %s, not %s" % (mine[0][0], mine[0][2], " or ".join(sorted(want))))
index = {c: i for i, c in enumerate(children)}
for number, head, base in rows:
    i = index.get(base)
    if i is not None and (i == len(children) - 1 or head != children[i + 1]):
        mismatch(i, "unlisted PR #%s (%s) is based on %s" % (number, head, base))
if form and states[children[0]] not in ("DIRTY", "BEHIND"):
    print("refused")
    mismatch(0, "PR merge state is %s, not DIRTY or BEHIND" % states[children[0]])
PY
)
case $? in
  0) ;;
  1)
    if [[ $check == refused$'\n'* ]]; then refused=1 check=${check#refused$'\n'}; fi
    stop base-mismatch 4 "${check%%$'\t'*}" "${check#*$'\t'}"
    ;;
  *) stop failed 1 0 "${check#*$'\t'}" ;;
esac

# The graph row, not the caller's selection, is what keeps a force push off a PR a human reviews.
if [[ -n $expect ]]; then
  c=${children[0]}
  graph=$(python3 "$here/graph.py" "$project/TASK-GRAPH.md" list branch status 2>&1) ||
    stop failed 1 0 "graph.py list: $(first_line "$graph")"
  rows=$(awk -F '\t' -v b="$c" '$2 == b' <<< "$graph")
  [[ -n $rows && $rows != *$'\n'* ]] || refused=1
  [[ -z $refused ]] ||
    stop base-mismatch 4 0 "$(grep -c . <<< "$rows") graph rows have branch $c, not one"
  IFS=$'\t' read -r _ _ row_status <<< "$rows"
  [[ $row_status == in_review ]] || refused=1
  [[ -z $refused ]] || stop base-mismatch 4 0 "graph row status is '$row_status', not in_review"
fi

rev() { git -C "$dir" rev-parse -q --verify "$1^{commit}" 2>/dev/null; }
# 0 yes, 1 no; any other merge-base status is a failure, so a broken repo never passes a check.
ancestor() {
  local rc=0
  git -C "$dir" merge-base --is-ancestor "$1" "$2" 2>/dev/null || rc=$?
  ((rc <= 1)) || stop failed 1 "$3" "git merge-base --is-ancestor exited $rc"
  return "$rc"
}

new=$(rev "refs/remotes/origin/$parent") || stop failed 1 0 "no origin/$parent"
if [[ -n $expect ]]; then
  tip=$(rev "refs/remotes/origin/${children[0]}") || { refused=1; stop base-mismatch 4 0 "no origin/${children[0]}"; }
  want=$(rev "$expect") || want="none"
  [[ $tip == "$want" ]] || refused=1
  [[ -z $refused ]] ||
    stop base-mismatch 4 0 "origin/${children[0]} is $tip, not the expected tip $expect"
  old=$(git -C "$dir" merge-base "$new" "$tip" 2>/dev/null) ||
    stop base-mismatch 4 0 "origin/$parent and origin/${children[0]} have no merge base"
fi
prev=$(rev "$old") || stop base-mismatch 4 0 "old tip $old is not a commit"
olds=() tips=()
for i in "${!children[@]}"; do
  c=${children[i]}
  tip=$(rev "refs/remotes/origin/$c") || stop base-mismatch 4 "$i" "no origin/$c"
  ancestor "$prev" "$tip" "$i" || stop base-mismatch 4 "$i" "old parent tip $prev is not an ancestor of origin/$c"
  n=$(git -C "$dir" rev-list --count "$prev..$tip") || stop failed 1 "$i" "git rev-list failed"
  ((n > 0)) || stop base-mismatch 4 "$i" "no own commits above $prev"
  olds+=("$prev") tips+=("$tip")
  prev=$tip
done
if [[ -z $merged ]]; then
  [[ ${olds[0]} != "$new" ]] || stop base-mismatch 4 0 "old tip is the new parent tip $new"
  fork=$(git -C "$dir" merge-base "$new" "${tips[0]}" 2>/dev/null) || fork="none"
  [[ $fork == "${olds[0]}" ]] ||
    stop base-mismatch 4 0 "old tip ${olds[0]} is not the fork point ($fork) of origin/$parent and origin/${children[0]}"
fi

verify() {
  python3 - "$dir" "$1" "$2" "$3" <<'PY'
import subprocess, sys

d, new, base, tip = sys.argv[1:5]


def git(*args, stdin=None):
    return subprocess.run(["git", "-C", d, *args], input=stdin, capture_output=True, text=True,
                          check=True).stdout


def commits(spec):
    out = git("log", "--reverse", "-z", "--format=%H%x01%an%x01%ae%x01%at%x01%B", spec)
    return [tuple(r.lstrip("\n").split("\x01")) for r in out.split("\0") if r.strip()]


def patch_ids(*spec):
    out = git("patch-id", "--stable", stdin=git("log", "-p", "--no-color", *spec))
    return dict(reversed(line.split()) for line in out.splitlines())


def fail(why):
    print(why)
    sys.exit(1)


if subprocess.run(["git", "-C", d, "merge-base", "--is-ancestor", new, "HEAD"]).returncode:
    fail("the new parent tip is not an ancestor of HEAD")
own, got = commits("%s..%s" % (base, tip)), commits("%s..HEAD" % new)
j, dropped = 0, []
for g in got:
    while j < len(own) and own[j][1:] != g[1:]:
        dropped.append(own[j])
        j += 1
    if j == len(own):
        fail("commit %s is not one of the child's own commits in order" % g[0][:12])
    j += 1
dropped += own[j:]
if dropped:
    applied = set(patch_ids("%s..%s" % (tip, new)).values())
    ids = patch_ids("--no-walk", *(c[0] for c in dropped))
    lost = [c[0] for c in dropped if ids.get(c[0]) not in applied]
    if lost:
        fail("own commit %s is missing" % lost[0][:12])
PY
}

push_error() {
  local line
  line=$(grep -m1 -E '^( ! |error:|fatal:|remote: error)' <<< "$1")
  echo "${line:-$(first_line "$1")}"
}

for i in "${!children[@]}"; do
  c=${children[i]}
  git -C "$dir" checkout -q --detach "${tips[i]}" 2>/dev/null || stop failed 1 "$i" "git checkout of origin/$c failed"
  if ! out=$(git -C "$dir" -c rebase.autoSquash=false -c rebase.autoStash=false -c rebase.updateRefs=false \
      rebase --onto "$new" "${olds[i]}" 2>&1); then
    if in_rebase && unmerged=$(git -C "$dir" diff --name-only --diff-filter=U) && [[ -n $unmerged ]]; then
      cause=$(grep -m1 '^CONFLICT' <<< "$out") || cause="unmerged $(first_line "$unmerged")"
      stop conflict 3 "$i" "$cause"
    fi
    stop failed 1 "$i" "git rebase: $(first_line "${out:-exited non-zero}")"
  fi
  why=$(verify "$new" "${olds[i]}" "${tips[i]}" 2>&1) ||
    stop failed 1 "$i" "verify: $(first_line "${why:-exited non-zero}")"
  head=$(rev HEAD) || stop failed 1 "$i" "no HEAD after the rebase"
  out=$(python3 "$here/push.py" "$dir" "--force-with-lease=$c:${tips[i]}" "HEAD:refs/heads/$c" 2>&1) ||
    stop failed 1 "$i" "push: $(push_error "${out:-push.py exited non-zero}")"
  echo "pushed $c $head from ${tips[i]}"
  [[ -z $caller ]] || record_head "$c" "$head" || echo "rebase.sh: head of $c not recorded: python3 failed" >&2
  new=$head
done
exit 0

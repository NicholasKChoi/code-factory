#!/usr/bin/env bash
# Checks a Batch gate simplify report (commands/manage.md Batch gate step 2) for a proof line per
# trimmed member, and decides whether the gate passes, relaunches simplify, or stops.
# Usage: simplify-proof.sh first|relaunch <report> <branch> <checkout> trim|skip [<branch> <checkout> trim|skip ...]
#   first:    the first simplify run of the batch; relaunch: the one relaunch over a printed range.
#   Members are given bottom-up. `trim`: simplify ran `/simplify` on it in this run; `skip`: it did
#   not (a skipped trim, a `skip` member of `batch-risk.sh`, or a rebase-only member of the relaunch
#   range).
# Proof line, one per trimmed member, anywhere in the report (an optional leading `- ` is allowed):
#   simplify-proof: <branch> skill <a line of the skill's output>
#   simplify-proof: <branch> commit <trim commit SHA>
#   simplify-proof: <branch> no-change <a sentence naming /simplify>
# A line whose value has no alphanumeric character (empty, or only punctuation or backticks) counts
# as no proof line. Only the `commit` kind is verified against git: its proof verifies only when
# `git -C <checkout> merge-base --is-ancestor <SHA> <branch>` exits 0. `skill` and `no-change` are
# checked for presence only (a `no-change` value must also contain `/simplify`); the script cannot
# tell real skill output from invented text, and the manager's brief, not the script, is what asks
# for real output. A line for a branch that is not a trimmed member is ignored. Any verified line
# satisfies its member.
# Output, one fact per line:
#   missing <branch>     each trimmed member without a verified proof line, bottom-up
#   rerun <branch>       first run only, when any is missing: the relaunch range, from the lowest
#   rebase <branch>        missing member through the top, in order; rerun lacks proof, rebase is
#                          only rebased onto the new tip below it
#   verdict pass|relaunch|stop
# Exits: 0 pass; 3 relaunch; 4 stop; 2 error (usage, an unreadable report, or a checkout that is not
# a directory). A missing proof on the relaunch run is always stop.
set -euo pipefail

usage="usage: simplify-proof.sh first|relaunch <report> <branch> <checkout> trim|skip ..."
run=${1:-}
report=${2:-}
if [[ $run != first && $run != relaunch ]] || [[ -z $report ]]; then
  echo "$usage" >&2
  exit 2
fi
shift 2
if (( $# == 0 || $# % 3 != 0 )); then
  echo "$usage" >&2
  exit 2
fi

python3 - "$run" "$report" "$@" <<'PY'
import os, re, subprocess, sys

def fail(message):
    print(f"simplify-proof.sh: {message}", file=sys.stderr)
    sys.exit(2)

run, report, args = sys.argv[1], sys.argv[2], sys.argv[3:]
members, seen = [], set()
for i in range(0, len(args), 3):
    branch, checkout, mark = args[i:i + 3]
    if not branch or mark not in ("trim", "skip") or branch in seen:
        fail(f"bad member {branch!r} {checkout!r} {mark!r}")
    seen.add(branch)
    members.append((branch, checkout, mark == "trim"))
for branch, checkout, _ in members:
    if not os.path.isdir(checkout):
        fail(f"checkout for {branch} is not a directory: {checkout}")

try:
    with open(report, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
except OSError as e:
    fail(f"cannot read report {report}: {e}")

PROOF = re.compile(r"^\s*(?:[-*]\s+)?`?simplify-proof:\s+(\S+)\s+(skill|commit|no-change)\s+(.*?)`?\s*$")
proofs = {}
for line in lines:
    m = PROOF.match(line)
    value = m.group(3).strip() if m else ""
    if any(c.isalnum() for c in value):
        proofs.setdefault(m.group(1), []).append((m.group(2), value))

def verified(branch, checkout, kind, value):
    if kind == "skill":
        return True
    if kind == "no-change":
        return "/simplify" in value
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", value):
        return False
    done = subprocess.run(["git", "-C", checkout, "merge-base", "--is-ancestor", value, branch],
                          capture_output=True, timeout=60)
    return done.returncode == 0

missing = [i for i, (branch, checkout, trimmed) in enumerate(members)
           if trimmed and not any(verified(branch, checkout, k, v) for k, v in proofs.get(branch, []))]
for i in missing:
    print(f"missing {members[i][0]}")
if not missing:
    print("verdict pass")
    sys.exit(0)
if run == "relaunch":
    print("verdict stop")
    sys.exit(4)
for i in range(missing[0], len(members)):
    print(f"{'rerun' if i in missing else 'rebase'} {members[i][0]}")
print("verdict relaunch")
sys.exit(3)
PY

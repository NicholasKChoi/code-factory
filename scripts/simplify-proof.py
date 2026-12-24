#!/usr/bin/env python3
"""Checks a Batch gate simplify report (scripts/gate.py simplified) for a proof line per
trimmed member, and decides whether the gate passes, relaunches simplify, or stops.
Usage: simplify-proof.py first|relaunch <report> <branch> <checkout> trim|skip [<branch> <checkout> trim|skip ...]
  first:    the first simplify run of the batch; relaunch: the one relaunch over a printed range.
  Members are given bottom-up. `trim`: simplify ran `/simplify` on it in this run; `skip`: it did
  not (a skipped trim, a `skip` member of `batch-risk.py`, or a rebase-only member of the relaunch
  range).
Proof line, one per trimmed member, anywhere in the report (an optional leading `- ` is allowed):
  simplify-proof: <branch> skill <a line of the skill's output>
  simplify-proof: <branch> commit <trim commit SHA>
  simplify-proof: <branch> no-change <a sentence naming /simplify>
A line whose value has no alphanumeric character (empty, or only punctuation or backticks) counts
as no proof line. Only the `commit` kind is verified against git: its proof verifies only when
`git -C <checkout> merge-base --is-ancestor <SHA> <branch>` exits 0. `skill` and `no-change` are
checked for presence only (a `no-change` value must also contain `/simplify`); the script cannot
tell real skill output from invented text, and agents/simplify.md, not the script, is what asks
for real output. A line for a branch that is not a trimmed member is ignored. Any verified line
satisfies its member.
Output, one fact per line:
  missing <branch>     each trimmed member without a verified proof line, bottom-up
  rerun <branch>       first run only, when any is missing: the relaunch range, from the lowest
  rebase <branch>        missing member through the top, in order; rerun lacks proof, rebase is
                         only rebased onto the new tip of the branch its brief line names
  verdict pass|relaunch|stop
Exits: 0 pass; 3 relaunch; 4 stop; 2 error (usage, an unreadable report, or a checkout that is not
a directory). A missing proof on the relaunch run is always stop.
"""
import os
import re
import subprocess
import sys

USAGE = "usage: simplify-proof.py first|relaunch <report> <branch> <checkout> trim|skip ..."
PROOF = re.compile(r"^\s*(?:[-*]\s+)?`?simplify-proof:\s+(\S+)\s+(skill|commit|no-change)\s+(.*?)`?\s*$")


def fail(message):
    print(f"simplify-proof.py: {message}", file=sys.stderr)
    sys.exit(2)


def usage():
    print(USAGE, file=sys.stderr)
    sys.exit(2)


def read_members(args):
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
    return members


def read_proofs(report):
    try:
        with open(report, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError as e:
        fail(f"cannot read report {report}: {e}")
    proofs = {}
    for line in lines:
        m = PROOF.match(line)
        value = m.group(3).strip() if m else ""
        if any(c.isalnum() for c in value):
            proofs.setdefault(m.group(1), []).append((m.group(2), value))
    return proofs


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


def main(argv):
    run = argv[0] if argv else ""
    report = argv[1] if len(argv) > 1 else ""
    if run not in ("first", "relaunch") or not report:
        usage()
    args = argv[2:]
    if not args or len(args) % 3:
        usage()
    members = read_members(args)
    proofs = read_proofs(report)
    missing = [i for i, (branch, checkout, trimmed) in enumerate(members)
               if trimmed and not any(verified(branch, checkout, k, v) for k, v in proofs.get(branch, []))]
    for i in missing:
        print(f"missing {members[i][0]}")
    if not missing:
        print("verdict pass")
        return 0
    if run == "relaunch":
        print("verdict stop")
        return 4
    for i in range(missing[0], len(members)):
        print(f"{'rerun' if i in missing else 'rebase'} {members[i][0]}")
    print("verdict relaunch")
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

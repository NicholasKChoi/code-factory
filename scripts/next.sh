#!/usr/bin/env bash
# Computes the early, file-decidable picks of manage.md Mode `next` step 2, so a drive pass cannot
# skip work it can see (tagged backlog items, a due scanner) by reasoning from an old run log.
# Usage: next.sh <PROJECT_DIR>
#        next.sh <PROJECT_DIR> lean
#        next.sh <PROJECT_DIR> report <id> <agent> [count]
#        next.sh <PROJECT_DIR> gaps <id>
# The pick form prints three lines:
#   pick: <mode>     milestone <id> | debug <id> | debug item | discover | run | continue
#                    | drained (lean only)
#   why: <reason>
#   forced: yes|no   yes: a pass on this pick always changes state (it files, tags, records, or
#                    starts the work), so a pass that changes nothing has skipped it
# `continue` means none of these rules matched: the pass goes on with step 2 from "No active
# milestone". A `milestone` record whose step is not a stage 0-4 name is stale and ignored; the
# reason says so.
# `lean` (manage.md, Lean) picks only work a lean pass can do: a milestone record, an RCA, and a
# (debug) item are deferred (named in the reason) instead of picked; discovery and tagged backlog
# items pick as above; then rows of any milestone with risk `low` count (a re-specced one forces
# `run`, one in a gate status picks `run` unforced), and every other row is ignored. With none of
# these it prints `pick: drained` (forced: no) in place of `continue`.
# Reports of one id share one counter: reports/<id>-<kind>-<n>.md, any kind, and a higher n is a
# newer report. Names without a -<n>.md tail do not count, and <kind> is a lowercase letter, then
# lowercase letters and `-`, so a longer id's report such as <id>-2-x-9.md does not count for <id>.
#   report  prints the absolute paths of the id's next <count> reports for <agent> (default 1), one
#           per line with consecutive n; the first n is one above the highest n of any of the id's
#           reports (1 when none). Creates nothing.
#   gaps    prints the absolute path of the id's latest spec-gate report when no ticket report of
#           the id is newer; prints nothing otherwise.
# Exit 0; 1 when the <PROJECT_DIR> argument is missing or a state file cannot be read; 2 when
# <PROJECT_DIR> is not a directory, or on an unknown subcommand, a wrong argument count, an id that
# is empty or holds a `/`, an agent that is empty, holds a `/`, or (for report) is not a lowercase
# letter then lowercase letters and `-` (the form the counter counts), or a count that is not a
# positive integer (each with a stderr message and empty stdout).
set -euo pipefail

project=${1:?usage: next.sh <PROJECT_DIR> [lean | report <id> <agent> [count] | gaps <id>]}
[[ -d $project ]] || { echo "next.sh: no project dir: $project" >&2; exit 2; }
sub=${2-}
case $sub:$# in
  :1 | lean:2 | report:4 | report:5 | gaps:3) ;;
  lean:* | report:* | gaps:*)
    echo "usage: next.sh <PROJECT_DIR> [lean | report <id> <agent> [count] | gaps <id>]" >&2; exit 2 ;;
  *) echo "next.sh: unknown subcommand: $sub" >&2; exit 2 ;;
esac
for arg in "${@:3:2}"; do
  [[ -n $arg && $arg != */* ]] || { echo "next.sh: bad id or agent: '$arg'" >&2; exit 2; }
done
[[ $sub != report || $4 =~ ^[a-z][a-z-]*$ ]] ||
  { echo "next.sh: agent is not a lowercase name the counter counts: '$4'" >&2; exit 2; }
[[ ${5-1} =~ ^0*[1-9][0-9]*$ ]] ||
  { echo "next.sh: count is not a positive integer: '${5-}'" >&2; exit 2; }
here=$(dirname "${BASH_SOURCE[0]}")
factory=$(dirname "$(dirname "$project")")
due="" due_rc=1 board=""
if [[ -z $sub || $sub == lean ]]; then
  due=$(bash "$here/discovery.sh" due "$factory" 2>/dev/null) && due_rc=0 || due_rc=$?
  board=$(python3 "$here/../bot/board.py" "$project/QUESTIONS.md" list 2>/dev/null || true)
fi

python3 - "$project" "$factory" "$due_rc" "$due" "$board" "${@:2}" <<'PY'
import glob, json, os, re, sys

project, factory, due_rc, due, board = sys.argv[1:6]
sub = sys.argv[6:]
lean = sub == ["lean"]
if lean:
    sub = []
reports_dir = os.path.join(os.path.abspath(project), "reports")
STAGES = {"0 criteria", "1 design", "1b design approval", "2 plan", "2b design questions",
          "3 tickets", "4 questions"}
ELIGIBLE = {"draft", "spec_ready", "ready", "rework", "needs_review", "reviewed", "tested"}
notes = []


def out(pick, why, forced):
    if notes:
        why = "%s (%s)" % (why, "; ".join(notes))
    print("pick: %s\nwhy: %s\nforced: %s" % (pick, why, "yes" if forced else "no"))
    sys.exit(0)


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        return ""


def numbered(task):
    """(n, kind, path) for each reports/<task>-<kind>-<n>.md."""
    name = re.compile(r"%s-([a-z][a-z-]*)-(\d+)\.md" % re.escape(task))
    try:
        files = os.listdir(reports_dir)
    except FileNotFoundError:
        files = []
    return [(int(m.group(2)), m.group(1), os.path.join(reports_dir, f))
            for f in files if (m := name.fullmatch(f))]


def latest(task, kind):
    """(n, path) of the task's highest-n report of this kind, or (-1, None)."""
    return max(((n, p) for n, k, p in numbered(task) if k == kind), default=(-1, None))


def awaits_gate(task):
    """The task's latest ticket report is newer than its latest spec-gate report, or it has a
    ticket report and no gate report: a re-spec the gate has not seen."""
    return latest(task, "ticket")[0] > latest(task, "spec-gate")[0]


if sub and sub[0] == "report":
    first = max((n for n, _, _ in numbered(sub[1])), default=0) + 1
    for n in range(first, first + int(sub[3] if len(sub) > 3 else 1)):
        print(os.path.join(reports_dir, "%s-%s-%d.md" % (sub[1], sub[2], n)))
    sys.exit(0)
if sub and sub[0] == "gaps":
    gate = latest(sub[1], "spec-gate")[1]
    if gate and not awaits_gate(sub[1]):
        print(gate)
    sys.exit(0)

# 1. A live milestone step record resumes that milestone.
try:
    ms = json.load(open(os.path.join(project, "checkpoint.json"))).get("milestone")
except (FileNotFoundError, ValueError):
    ms = None
if isinstance(ms, dict) and ms.get("id"):
    if ms.get("step") in STAGES and lean:
        notes.append("lean defers milestone %s at step %s" % (ms["id"], ms["step"]))
    elif ms.get("step") in STAGES:
        out("milestone %s" % ms["id"], "checkpoint milestone at step %s" % ms["step"], False)
    else:
        notes.append("stale checkpoint milestone record: %s step %r is not a stage 0-4; delete it"
                     % (ms["id"], ms.get("step")))

# 2. An RCA under investigation, or waiting on board items now answered.
answered = {line.split("\t")[0] for line in board.splitlines()
            if len(line.split("\t")) > 2 and line.split("\t")[2] == "answered"}
for path in sorted(glob.glob(os.path.join(project, "reports", "*-rca.md"))):
    m = re.search(r"(?mi)^\**Status\**:?\**\s*`?(\w+)([^\n]*)", read(path))
    if not m:
        continue
    rid = os.path.basename(path)[:-len("-rca.md")]
    why = None
    if m.group(1) == "investigating":
        why = "RCA %s is investigating" % rid
    if m.group(1) == "waiting" and set(re.findall(r"Q\d+", m.group(2))) & answered:
        why = "RCA %s waits on an answered board item" % rid
    if why and lean:
        notes.append("lean defers debug %s" % rid)
    elif why:
        out("debug %s" % rid, why, True)

# Backlog items are lines that start with "- "; the tag is the item's leading "(...)".
items = re.findall(r"(?m)^- \(([^)]*)\)", read(os.path.join(factory, "BACKLOG.md")))

# 3. A (debug) item.
if "debug" in items and lean:
    notes.append("lean defers the (debug) item")
elif "debug" in items:
    out("debug item", "a (debug) item in BACKLOG.md", True)

# 4. A due discovery scanner.
if due_rc == "0":
    out("discover", "discovery due: %s" % " ".join(due.split()), True)

# 5. Standalone work: tagged backlog items, or standalone rows a gate can take.
tagged = [t for t in items if t in ("standalone bug", "standalone chore", "docs")]
if tagged:
    out("run", "%d tagged standalone/docs item(s) in BACKLOG.md" % len(tagged), True)
rows = []
for line in read(os.path.join(project, "TASK-GRAPH.md")).splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if line.startswith("|") and len(cells) > 1 and cells[0] not in ("id", "") \
            and not set(cells[0]) <= set("-"):
        rows.append(cells)
header = next((l for l in read(os.path.join(project, "TASK-GRAPH.md")).splitlines()
               if l.startswith("| id |")), "")
cols = [c.strip() for c in header.strip().strip("|").split("|")]
if "status" in cols and "milestone" in cols:
    st, mi = cols.index("status"), cols.index("milestone")
    if lean:
        # Lean takes low-risk rows of any milestone, and no other row.
        rk = cols.index("risk") if "risk" in cols else None
        standalone = [r for r in rows if rk is not None and len(r) > max(st, rk)
                      and r[rk] == "low"]
    else:
        standalone = [r for r in rows if len(r) > max(st, mi) and r[mi] == "none"]
    # A needs_spec row re-specced since its last spec-gate (its latest ticket report has a higher
    # shared-counter n than its latest spec-gate report) waits on spec-gate, not on the owner.
    regate = [r[0] for r in standalone if r[st] == "needs_spec" and awaits_gate(r[0])]
    if regate:
        out("run", "re-specced row(s) awaiting spec-gate: %s" % ", ".join(regate), True)
    ready = [r[0] for r in standalone if r[st] in ELIGIBLE]
    if ready:
        out("run", "%s row(s) in a gate status: %s"
            % ("low-risk" if lean else "standalone", ", ".join(ready)), False)

if lean:
    out("drained", "lean: no low-risk work", False)

out("continue", "no early pick; go on from 'No active milestone'", False)
PY

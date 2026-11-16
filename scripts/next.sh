#!/usr/bin/env bash
# Computes the early, file-decidable picks of manage.md Mode `next` step 2, so a drive pass cannot
# skip work it can see (tagged backlog items, a due scanner) by reasoning from an old run log.
# Usage: next.sh <PROJECT_DIR>
# Prints three lines:
#   pick: <mode>     milestone <id> | debug <id> | debug item | discover | run | continue
#   why: <reason>
#   forced: yes|no   yes: a pass on this pick always changes state (it files, tags, records, or
#                    starts the work), so a pass that changes nothing has skipped it
# `continue` means none of these rules matched: the pass goes on with step 2 from "No active
# milestone". A `milestone` record whose step is not a stage 0-4 name is stale and ignored; the
# reason says so. Exit 0, or 2 on a usage or read error.
set -euo pipefail

project=${1:?usage: next.sh <PROJECT_DIR>}
[[ -d $project ]] || { echo "next.sh: no project dir: $project" >&2; exit 2; }
here=$(dirname "${BASH_SOURCE[0]}")
factory=$(dirname "$(dirname "$project")")
due=$(bash "$here/discovery.sh" due "$factory" 2>/dev/null) && due_rc=0 || due_rc=$?
board=$(python3 "$here/../bot/board.py" "$project/QUESTIONS.md" list 2>/dev/null || true)

python3 - "$project" "$factory" "$due_rc" "$due" "$board" <<'PY'
import glob, json, os, re, sys

project, factory, due_rc, due, board = sys.argv[1:6]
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


# 1. A live milestone step record resumes that milestone.
try:
    ms = json.load(open(os.path.join(project, "checkpoint.json"))).get("milestone")
except (FileNotFoundError, ValueError):
    ms = None
if isinstance(ms, dict) and ms.get("id"):
    if ms.get("step") in STAGES:
        out("milestone %s" % ms["id"], "checkpoint milestone at step %s" % ms["step"], False)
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
    if m.group(1) == "investigating":
        out("debug %s" % rid, "RCA %s is investigating" % rid, True)
    if m.group(1) == "waiting" and set(re.findall(r"Q\d+", m.group(2))) & answered:
        out("debug %s" % rid, "RCA %s waits on an answered board item" % rid, True)

def last(task, kind):
    """The highest <n> of reports/<task>-<kind>-<n>.md, or 0."""
    ns = [int(m.group(1)) for p in glob.glob(os.path.join(project, "reports", "%s-%s-*.md" % (task, kind)))
          if (m := re.search(r"-(\d+)\.md$", p))]
    return max(ns, default=0)


# Backlog items are lines that start with "- "; the tag is the item's leading "(...)".
items = re.findall(r"(?m)^- \(([^)]*)\)", read(os.path.join(factory, "BACKLOG.md")))

# 3. A (debug) item.
if "debug" in items:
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
    standalone = [r for r in rows if len(r) > max(st, mi) and r[mi] == "none"]
    # A needs_spec row re-specced since its last spec-gate (a newer reports/<id>-ticket-<n>.md than
    # any <id>-spec-gate-<n>.md) waits on spec-gate, not on the owner.
    regate = [r[0] for r in standalone if r[st] == "needs_spec"
              and last(r[0], "ticket") > last(r[0], "spec-gate")]
    if regate:
        out("run", "re-specced row(s) awaiting spec-gate: %s" % ", ".join(regate), True)
    ready = [r[0] for r in standalone if r[st] in ELIGIBLE]
    if ready:
        out("run", "standalone row(s) in a gate status: %s" % ", ".join(ready), False)

out("continue", "no early pick; go on from 'No active milestone'", False)
PY

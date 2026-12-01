#!/usr/bin/env bash
# Computes the early, file-decidable picks of manage.md Mode `next` step 2, so a drive pass cannot
# skip work it can see (tagged backlog items, a due scanner) by reasoning from an old run log.
# Usage: next.sh <PROJECT_DIR>
#        next.sh <PROJECT_DIR> lean
#        next.sh <PROJECT_DIR> report <id> <agent> [count]
#        next.sh <PROJECT_DIR> gaps <id>
# The pick form prints three lines, or four with `merge`:
#   pick: <mode>     milestone <id> | debug <id> | debug item | discover | run | merge | continue
#                    | drained (lean only) | wait
#   why: <reason>
#   forced: yes|no   yes: a pass on this pick always changes state (it files, tags, records, or
#                    starts the work), so a pass that changes nothing has skipped it
#   then: <pick>     only with `merge`: the pick the same state gives with the merge rule off
#                    (continue, wait, milestone <id>, run, or drained)
# `continue` means none of these rules matched: the pass goes on with step 2 from "No active
# milestone". A `milestone` record whose step is not a stage 0-4 name is stale and ignored; the
# reason says so.
# `merge` (forced: no; plain and lean) comes after the forced standalone (plain) or low-risk (lean)
# `run` picks (a tagged item, a re-specced row) and before every later pick (the unforced `run` for
# a row in a gate status, lean's pass-for `run`, `drained`, the blocked milestone's pick, `wait`,
# `continue`), which it names on `then:`. Its candidates are TASK-GRAPH.md rows with
# milestone `none`, status `in_review` or `awaiting_merge`, and a `pr` cell that is a positive
# integer. One fires when declines.py `fires` holds for the PR's latest decline line in
# reports/run-*.md and its recorded head, `checkpoint.json` `openPRs.<pr>.headSha` (none when
# `openPRs` or the entry is not an object, or `headSha` is not a string of 7 to 40 lowercase hex
# digits), or when no run log holds a decline or `resolved:` line for the PR at all (declines.py
# `seen`): a PR Auto-merge never considered, named `#<pr> unconsidered`. Only when one fires is REPO.md read: no file, no column-0 `autoMerge:` frontmatter line,
# no indented `maxMergeRisk:` under it, or an empty or `""` value turns the rule off; `low`,
# `medium`, or `high` (one pair of quotes allowed, a ` #` comment dropped) turns it on; `why:` names
# each firing PR and its decline class.
# `wait` means a pass would change nothing, so drive-loop.sh skips it: the milestone record's step
# waits on board items that are all still open, and nothing else can move: no other early pick, no
# answered board item, no `checkpoint.json` `openPRs` (a merge needs a gh read), no graph row in a
# gate-eligible status, and no untagged BACKLOG.md item while the board has a free slot (`board.py
# free` prints `none` or a number above 0; a missing QUESTIONS.md is no free slot). When any of
# those holds, the milestone pick stands (another early pick, such as a tagged item, comes first).
# A firing merge candidate prints `merge` in place of either, with that pick on `then:`.
# A BACKLOG.md item is a line starting `- `; it is untagged when no known tag `(milestone)`,
# `(standalone bug)`, `(standalone chore)`, `(debug)`, or `(docs)` appears anywhere on it.
# `lean` (manage.md, Lean) picks only work a lean pass can do: a milestone record, an RCA, and a
# (debug) item are deferred (named in the reason) instead of picked; discovery and tagged backlog
# items pick as above; then rows of any milestone with risk `low` count (a re-specced one forces
# `run`, one in a gate status picks `run` unforced), and every other row is ignored. With none of
# these it prints `pick: drained` (forced: no) in place of `continue`, but only when there is no
# answered board item, no `openPRs`, and no untagged item while the board has a free slot; when one
# of those holds it prints `pick: run`, `forced: no`, with `why: lean: no low-risk work; pass for
# <answered Q<n>, ...; open PRs; untagged backlog items>` naming each that holds. A firing merge
# candidate prints `pick: merge` in place of either, with that pick (`drained` or `run`) on `then:`.
# Env CODE_FACTORY_DRIVE_PASS=1 (a drive-loop.sh session, which runs due scanners at loop start):
# the pick form, plain and lean, does not run `discovery.sh due`, so it never picks `discover`. Any
# other value, or unset, keeps that rule.
# Reports of one id share one counter: reports/<id>-<kind>-<n>.md, any kind, and a higher n is a
# newer report. Names without a -<n>.md tail do not count, and <kind> is a lowercase letter, then
# lowercase letters and `-`, so a longer id's report such as <id>-2-x-9.md does not count for <id>.
#   report  prints the absolute paths of the id's next <count> reports for <agent> (default 1), one
#           per line with consecutive n; the first n is one above the highest n of any of the id's
#           reports (1 when none). Creates nothing.
#   gaps    prints the absolute path of the id's latest spec-gate report when no ticket report of
#           the id is newer; prints nothing otherwise.
# Exit 0; 1 when the <PROJECT_DIR> argument is missing or a state file cannot be read (including a
# `maxMergeRisk` value other than those above while a candidate fires, or a TASK-GRAPH.md row whose
# cell count differs from its header's, cells split on unescaped `|`: stderr names it, stdout is
# empty); 2 when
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
due="" due_rc=1 board="" free=""
if [[ -z $sub || $sub == lean ]]; then
  if [[ ${CODE_FACTORY_DRIVE_PASS-} != 1 ]]; then
    due=$(bash "$here/discovery.sh" due "$factory" 2>/dev/null) && due_rc=0 || due_rc=$?
  fi
  board=$(python3 "$here/../bot/board.py" "$project/QUESTIONS.md" list 2>/dev/null || true)
  free=$(python3 "$here/../bot/board.py" "$project/QUESTIONS.md" free 2>/dev/null || true)
fi

python3 - "$here" "$project" "$factory" "$due_rc" "$due" "$board" "$free" "${@:2}" <<'PY'
import glob, json, os, re, sys

here, project, factory, due_rc, due, board, free = sys.argv[1:8]
sub = sys.argv[8:]
sys.path.insert(0, os.path.abspath(here))
import declines
import mdtable
lean = sub == ["lean"]
if lean:
    sub = []
reports_dir = os.path.join(os.path.abspath(project), "reports")
STAGES = {"0 criteria", "1 design", "1b design approval", "2 plan", "2b design questions",
          "3 tickets", "4 questions"}
ELIGIBLE = {"draft", "spec_ready", "ready", "rework", "needs_review", "reviewed", "tested"}
notes = []


def out(pick, why, forced, then=None):
    if notes:
        why = "%s (%s)" % (why, "; ".join(notes))
    print("pick: %s\nwhy: %s\nforced: %s" % (pick, why, "yes" if forced else "no"))
    if then:
        print("then: %s" % then)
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

# 1. A live milestone step record resumes that milestone, unless every board item it waits on is
# still open (then it can only move when nothing else can either; see the end).
try:
    checkpoint = json.load(open(os.path.join(project, "checkpoint.json")))
except (FileNotFoundError, ValueError):
    checkpoint = {}
ms = checkpoint.get("milestone")
states = {}
for line in board.splitlines():
    cells = line.split("\t")
    if len(cells) > 2:
        states[cells[0]] = cells[2]
blocked = None
if isinstance(ms, dict) and ms.get("id"):
    waiting = ms.get("waiting") or []
    if ms.get("step") in STAGES and lean:
        notes.append("lean defers milestone %s at step %s" % (ms["id"], ms["step"]))
    elif ms.get("step") in STAGES and waiting and all(states.get(q) in ("open", "queued") for q in waiting):
        blocked = ("milestone %s" % ms["id"], "checkpoint milestone at step %s" % ms["step"],
                   "milestone %s waits on open %s" % (ms["id"], ", ".join(waiting)))
    elif ms.get("step") in STAGES:
        out("milestone %s" % ms["id"], "checkpoint milestone at step %s" % ms["step"], False)
    else:
        notes.append("stale checkpoint milestone record: %s step %r is not a stage 0-4; delete it"
                     % (ms["id"], ms.get("step")))

# 2. An RCA under investigation, or waiting on board items now answered.
answered = {q for q, state in states.items() if state == "answered"}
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

# Backlog items are lines that start with "- "; the tag is the first known "(...)" on that line,
# and an item with no known tag anywhere on it is untagged.
TAG = re.compile(r"\((milestone|standalone bug|standalone chore|debug|docs)\)")
items = []
untagged = 0
for line in read(os.path.join(factory, "BACKLOG.md")).splitlines():
    if line.startswith("- "):
        m = TAG.search(line)
        if m:
            items.append(m.group(1))
        else:
            untagged += 1
slots = free.strip() == "none" or (free.strip().isdigit() and int(free) > 0)


def movers():
    """What a pass can act on while no other pick matched: answered board items, open PRs (a merge
    needs a gh read), and untagged backlog items triage can ask about."""
    found = []
    if answered:
        found.append("answered " + ", ".join(sorted(answered, key=lambda q: (len(q), q))))
    if checkpoint.get("openPRs"):
        found.append("open PRs")
    if untagged and slots:
        found.append("untagged backlog items")
    return found

# 3. A (debug) item.
if "debug" in items and lean:
    notes.append("lean defers the (debug) item")
elif "debug" in items:
    out("debug item", "a (debug) item in BACKLOG.md", True)

# 4. A due discovery scanner.
if due_rc == "0":
    out("discover", "discovery due: %s" % " ".join(due.split()), True)

# 5. Standalone work: tagged backlog items, or standalone rows a gate can take (the latter picked
# after the merge rule computes, below, so a firing merge candidate comes first).
ready_why = None
tagged = [t for t in items if t in ("standalone bug", "standalone chore", "docs")]
if tagged:
    out("run", "%d tagged standalone/docs item(s) in BACKLOG.md" % len(tagged), True)
graph_path = os.path.join(project, "TASK-GRAPH.md")
graph_text = read(graph_path)
cols = next((h for h, _ in mdtable.tables(graph_text) if h and h[0] == "id"), [])
try:
    rows = [[r[c] for c in cols] for r in mdtable.rows(graph_text, {"id"}, where=graph_path)
            if r["id"] and list(r) == cols]
except mdtable.TableError as e:
    print("next.sh: %s" % e, file=sys.stderr)
    sys.exit(1)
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
        ready_why = "%s row(s) in a gate status: %s" % ("low-risk" if lean else "standalone",
                                                         ", ".join(ready))


def recorded_head(pr):
    """openPRs.<pr>.headSha when it is a hex SHA, else None."""
    prs = checkpoint.get("openPRs")
    entry = prs.get(pr) if isinstance(prs, dict) else None
    sha = entry.get("headSha") if isinstance(entry, dict) else None
    return sha if isinstance(sha, str) and declines.HEX.fullmatch(sha) else None


def max_merge_risk():
    """REPO.md autoMerge.maxMergeRisk: low, medium, or high; None when unset or empty. Exits 1 on
    any other value."""
    lines = read(os.path.join(factory, "REPO.md")).splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    block = False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line and not line[0].isspace():
            block = re.fullmatch(r"autoMerge:\s*(#.*)?", line) is not None
        elif block and (m := re.match(r"\s+maxMergeRisk:(.*)", line)):
            value = re.sub(r"(^| )#.*", "", m.group(1)).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if value in ("", "low", "medium", "high"):
                return value or None
            print("next.sh: unknown autoMerge.maxMergeRisk value in REPO.md: %r" % value,
                  file=sys.stderr)
            sys.exit(1)
    return None


# 6. Merge retries: standalone PRs in review whose latest Auto-merge decline can change on a retry.
retry = []
if "status" in cols and "milestone" in cols and "pr" in cols:
    st, mi, pc = cols.index("status"), cols.index("milestone"), cols.index("pr")
    for r in rows:
        if len(r) > max(st, mi, pc) and r[mi] == "none" and r[st] in ("in_review", "awaiting_merge") \
                and re.fullmatch(r"[1-9][0-9]*", r[pc]):
            last = declines.latest(project, r[pc])
            if declines.fires(last, recorded_head(r[pc])):
                retry.append("#%s %s" % (r[pc], last.cls))
            elif last is None and not declines.seen(project, r[pc]):
                retry.append("#%s unconsidered" % r[pc])
if retry and not max_merge_risk():
    retry = []


def rest(pick, why):
    """The picks after the merge rule: `merge` names them on its `then:` line while a PR fires."""
    if retry:
        out("merge", "Auto-merge retry for open PR(s): %s" % ", ".join(retry), False, then=pick)
    out(pick, why, False)


if ready_why:
    rest("run", ready_why)
moving = movers()
if lean and moving:
    rest("run", "lean: no low-risk work; pass for %s" % "; ".join(moving))
if lean:
    rest("drained", "lean: no low-risk work")

if blocked:
    rows_live = "status" in cols and any(len(r) > cols.index("status") and r[cols.index("status")] in ELIGIBLE
                                         for r in rows)
    if moving or rows_live:
        rest(blocked[0], blocked[1])
    rest("wait", blocked[2] + "; nothing else can move")

rest("continue", "no early pick; go on from 'No active milestone'")
PY

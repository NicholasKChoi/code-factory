#!/usr/bin/env python3
"""Computes the early, file-decidable picks of manage.md Mode `next` step 2, so a drive pass cannot
skip work it can see (tagged backlog items, a due scanner) by reasoning from an old run log. Stdlib
only. Callers run it as `python3 scripts/next.py`.

Usage: next.py <PROJECT_DIR>
       next.py <PROJECT_DIR> lean
       next.py <PROJECT_DIR> candidates
       next.py <PROJECT_DIR> report <id> <agent> [count]
       next.py <PROJECT_DIR> gaps <id>
The pick form prints three lines, or four with `merge`:
  pick: <mode>     milestone <id> | debug <id> | debug item | discover | run | merge | continue
                   | drained (lean only) | wait
  why: <reason>    names every answered board item, sorted by id number, as `answered Q<n>, ...`
                   in the parenthesis after the reason whenever one exists (the lean pass-for
                   reason already names them)
  forced: yes|no   yes: a pass on this pick always changes state (it files, tags, records, or
                   starts the work, or routes an answered board item and deletes it), so a pass
                   that changes nothing has skipped it; always yes while an answered board item
                   exists
  then: <pick>     only with `merge`: the pick the same state gives with the merge rule off
                   (continue, wait, milestone <id>, run, or drained)
`continue` means none of these rules matched: the pass goes on with step 2 from "No active
milestone". A `milestone` record whose step is not a stage 0-4 name is stale and ignored; the
reason says so.
The rules are one ordered table (RULES); the first row whose condition holds gives the pick.
`merge` (forced: no, yes with an answered board item; plain and lean) comes after the forced standalone (plain) or low-risk (lean)
`run` picks (a tagged item, a re-specced row) and before every later pick (the unforced `run` for
a row in a gate status, lean's pass-for `run`, `drained`, the blocked milestone's pick, `wait`,
`continue`), which it names on `then:`. Its candidates are TASK-GRAPH.md rows of any
milestone with status `in_review` or `awaiting_merge` and a `pr` cell that is a positive integer,
except a row whose `dependsOn` cell (ids split on commas and whitespace) names a graph row whose
status is not `integrated`; an id with no graph row, or no `dependsOn` column, holds no row back.
So no two candidates stack on each other. One fires when declines.py `fires` holds for the PR's latest decline line in
reports/run-*.md and its recorded head, `checkpoint.json` `openPRs.<pr>.headSha` (none when
`openPRs` or the entry is not an object, or `headSha` is not a string of 7 to 40 lowercase hex
digits), or when no run log holds a decline or `resolved:` line for the PR at all (declines.py
`seen`): a PR Auto-merge never considered, named `#<pr> unconsidered`. Only when one fires is
REPO.md read: no file, no column-0 `autoMerge:` frontmatter line, no indented `maxMergeRisk:` under
it, or an empty or `""` value turns the rule off; `low`, `medium`, or `high` (one pair of quotes
allowed, a ` #` comment dropped) turns it on; `why:` names each firing PR and its decline class.
`wait` means a pass would change nothing, so drive-loop.py skips it: the milestone record is
blocked, and nothing else can move: no other early pick, no answered board item, no
`checkpoint.json` `openPRs` (a merge needs a gh read), no graph row in a gate-eligible status, and
no untagged BACKLOG.md item while the board has a free slot (`board.py free` prints `none` or a
number above 0; a missing QUESTIONS.md is no free slot). When any of those holds, the milestone
pick stands (another early pick, such as a tagged item, comes first). A firing merge candidate
prints `merge` in place of either, with that pick on `then:`.
The record is blocked when its step waits on board items that are all still open (`open` or
`queued` on `board.py list`), or, in the plain form under CODE_FACTORY_DRIVE_PASS=1, when all of
these hold: its step is `0 criteria`, `1 design`, `1b design approval`, `2 plan`, or
`2b design questions`; PROJECT.md `designQuestions` is `chat`; and `board.py list` holds an `open`
or `queued` item of kind `handoff` whose `blocks` cell's first token (split on whitespace and
commas) is the milestone id. Those stages run only in an interactive session then, so a pass would
only file the handoff again. The reasons name the milestone, its step, and the handoff ids.
PROJECT.md is read only when the env and step conditions hold: its frontmatter's column-0
`designQuestions:` line (one pair of quotes allowed, a ` #` comment dropped); no file, no
frontmatter, no line, or `board` is board mode, `chat` is chat mode.
A BACKLOG.md item is a line starting `- `; it is untagged when no known tag `(milestone)`,
`(standalone bug)`, `(standalone chore)`, `(debug)`, or `(docs)` appears anywhere on it.
`lean` (manage.md, Lean) picks only work a lean pass can do: a milestone record, an RCA, and a
(debug) item are deferred (named in the reason) instead of picked; discovery and tagged backlog
items pick as above; then rows of any milestone with risk `low` count (a re-specced one forces
`run`, one in a gate status picks `run` unforced unless an answered board item exists), and every other row is ignored. With none of
these it prints `pick: drained` (forced: no) in place of `continue`, but only when there is no
answered board item, no `openPRs`, and no untagged item while the board has a free slot; when one
of those holds it prints `pick: run`, `forced: no` (`yes` when an answered board item is among
them), with `why: lean: no low-risk work; pass for <answered Q<n>, ...; open PRs; untagged backlog items>` naming each that holds. A firing merge
candidate prints `pick: merge` in place of either, with that pick (`drained` or `run`) on `then:`.
Env CODE_FACTORY_DRIVE_PASS=1 (a drive-loop.py session, which runs due scanners at loop start):
the pick form, plain and lean, does not run `discovery.py due`, so it never picks `discover`. Any
other value, or unset, keeps that rule. A failed `discovery.py due` is not due, and a failed
`board.py list` or `board.py free` reads as empty output.
Reports of one id share one counter: reports/<id>-<kind>-<n>.md, any kind, and a higher n is a
newer report. Names without a -<n>.md tail do not count, and <kind> is a lowercase letter, then
lowercase letters and `-`, so a longer id's report such as <id>-2-x-9.md does not count for <id>.
  report  prints the absolute paths of the id's next <count> reports for <agent> (default 1), one
          per line with consecutive n; the first n is one above the highest n of any of the id's
          reports (1 when none). Creates nothing.
  gaps    prints the absolute path of the id's latest spec-gate report when no ticket report of
          the id is newer; prints nothing otherwise.
  candidates  prints `#<pr>` for each merge candidate above, one per line in graph row order, and
          nothing when there is none. It reads only TASK-GRAPH.md (no run log, checkpoint, or
          REPO.md), so a candidate whose latest decline cannot change is printed too.
Exit 0; 1 when the <PROJECT_DIR> argument is missing or empty, or a state file cannot be read
(checkpoint.json that is not an object; a `maxMergeRisk` value other than those above while a
candidate fires; a `designQuestions` value other than `board` or `chat` while it is read; a
TASK-GRAPH.md row whose cell count differs from its header's, cells split on unescaped `|`: stderr
names it, stdout is empty); 2 when <PROJECT_DIR> is not a directory, or on an unknown subcommand, a
wrong argument count, an id that is empty or holds a `/`, an agent that is empty, holds a `/`, or
(for report) is not a lowercase letter then lowercase letters and `-` (the form the counter
counts), or a count that is not a positive integer (each with a stderr message and empty stdout).
"""
import glob
import os
import re
import subprocess
import sys
from collections import namedtuple
from dataclasses import dataclass, field

import backlog
import declines
import mdtable
import state as statefile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402
USAGE = "usage: next.py <PROJECT_DIR> [lean | candidates | report <id> <agent> [count] | gaps <id>]"
DESIGN_STAGES = ("0 criteria", "1 design", "1b design approval", "2 plan", "2b design questions")
STAGES = frozenset(DESIGN_STAGES + ("3 tickets", "4 questions"))
ELIGIBLE = {"draft", "spec_ready", "ready", "rework", "needs_review", "reviewed", "tested"}
FAIL = "exit 1"


class Failure(Exception):
    """A state file that cannot be read: exit 1, the message on stderr."""


@dataclass
class State:
    lean: bool = False
    drive_pass: bool = False
    milestone: object = None
    chat: bool = False
    design_error: str = None
    board: list = field(default_factory=list)
    free: str = ""
    open_prs: object = None
    rcas: list = field(default_factory=list)
    tags: list = field(default_factory=list)
    untagged: int = 0
    due: str = None
    graph_error: str = None
    regate: list = field(default_factory=list)
    ready: list = field(default_factory=list)
    rows_live: bool = False
    retry: list = field(default_factory=list)
    merge_error: str = None


Board = namedtuple("Board", "id kind state blocks")
Pick = namedtuple("Pick", "pick why forced then")
Rule = namedtuple("Rule", "name when pick why forced")


def bash_dirname(path):
    path = path.rstrip("/")
    if not path:
        return "/"
    parent = os.path.dirname(path).rstrip("/")
    return parent or ("/" if path.startswith("/") else ".")


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        return ""


def numbered(reports_dir, task):
    """(n, kind, path) for each reports/<task>-<kind>-<n>.md."""
    name = re.compile(r"%s-([a-z][a-z-]*)-(\d+)\.md" % re.escape(task))
    try:
        files = os.listdir(reports_dir)
    except FileNotFoundError:
        files = []
    return [(int(m.group(2)), m.group(1), os.path.join(reports_dir, f))
            for f in files if (m := name.fullmatch(f))]


def latest(reports_dir, task, kind):
    """(n, path) of the task's highest-n report of this kind, or (-1, None)."""
    return max(((n, p) for n, k, p in numbered(reports_dir, task) if k == kind), default=(-1, None))


def awaits_gate(reports_dir, task):
    """The task's latest ticket report is newer than its latest spec-gate report, or it has a
    ticket report and no gate report: a re-spec the gate has not seen."""
    return latest(reports_dir, task, "ticket")[0] > latest(reports_dir, task, "spec-gate")[0]


def frontmatter_value(text, key):
    """The value of a column-0 `key:` frontmatter line, quotes and ` #` comment dropped; None
    without frontmatter or the line."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            return None
        if m := re.match(r"%s:(.*)" % re.escape(key), line):
            return unquote(m.group(1))
    return None


def unquote(raw):
    value = re.sub(r"(^| )#.*", "", raw).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def max_merge_risk(factory):
    """REPO.md autoMerge.maxMergeRisk: low, medium, or high; None when unset or empty. Raises
    Failure on any other value."""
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
            value = unquote(m.group(1))
            if value in ("", "low", "medium", "high"):
                return value or None
            raise Failure("unknown autoMerge.maxMergeRisk value in REPO.md: %r" % value)
    return None


def tool(*cmd):
    """(exit code, stdout) of cmd, stderr dropped; a command that cannot start exits 127."""
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    except OSError:
        return 127, ""
    return done.returncode, done.stdout


def board_out(project, cmd):
    code, out = tool(sys.executable, os.path.join(HERE, "..", "bot", "board.py"),
                     os.path.join(project, "QUESTIONS.md"), cmd)
    return out if code == 0 else ""


def read_milestone_mode(state, project):
    """Sets state.chat (or state.design_error) from PROJECT.md, read only when the chat rule's env
    and step conditions hold."""
    ms = state.milestone
    if not (state.drive_pass and not state.lean and isinstance(ms, dict) and ms.get("id")
            and ms.get("step") in DESIGN_STAGES):
        return
    value = frontmatter_value(read(os.path.join(project, "PROJECT.md")), "designQuestions")
    if value == "chat":
        state.chat = True
    elif value not in (None, "board"):
        state.design_error = "unknown designQuestions value in PROJECT.md: %r" % value


def graph_rows(project):
    """(columns, rows) of TASK-GRAPH.md's id table; raises mdtable.TableError on a bad row."""
    cols, rows = statefile.graph(project)
    return cols, [[r[c] for c in cols] for r in rows]


def merge_candidates(cols, rows):
    """The pr cell of each merge candidate, in row order: any milestone, status in_review or
    awaiting_merge, a positive-integer pr, and no dependsOn id naming a row that is not integrated
    (an id with no row holds nothing back)."""
    if "status" not in cols or "pr" not in cols:
        return []
    st, pc = cols.index("status"), cols.index("pr")
    dc = cols.index("dependsOn") if "dependsOn" in cols else None
    status = {r[0]: r[st] for r in rows}
    return [r[pc] for r in rows
            if r[st] in ("in_review", "awaiting_merge") and re.fullmatch(r"[1-9][0-9]*", r[pc])
            and (dc is None or all(status.get(d, "integrated") == "integrated"
                                   for d in re.split(r"[\s,]+", r[dc]) if d))]


def read_graph(state, project, factory, checkpoint):
    try:
        cols, rows = graph_rows(project)
    except mdtable.TableError as e:
        state.graph_error = str(e)
        return
    reports_dir = os.path.join(os.path.abspath(project), "reports")
    if "status" in cols:
        st = cols.index("status")
        state.rows_live = any(r[st] in ELIGIBLE for r in rows)
    if "status" in cols and "milestone" in cols:
        st, mi = cols.index("status"), cols.index("milestone")
        if state.lean:
            rk = cols.index("risk") if "risk" in cols else None
            standalone = [r for r in rows if rk is not None and r[rk] == "low"]
        else:
            standalone = [r for r in rows if r[mi] == "none"]
        state.regate = [r[0] for r in standalone
                        if r[st] == "needs_spec" and awaits_gate(reports_dir, r[0])]
        state.ready = [r[0] for r in standalone if r[st] in ELIGIBLE]
    for pr in merge_candidates(cols, rows):
        last = declines.latest(project, pr)
        if declines.fires(last, statefile.recorded_head(checkpoint, pr)):
            state.retry.append("#%s %s" % (pr, last.cls))
        elif last is None and not declines.seen(project, pr):
            state.retry.append("#%s unconsidered" % pr)
    if state.retry:
        try:
            if not max_merge_risk(factory):
                state.retry = []
        except Failure as e:
            state.merge_error = str(e)


def read_state(project, factory, lean):
    state = State(lean=lean, drive_pass=os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1")
    if not state.drive_pass:
        try:
            code, out = tool(*plugin.script_cmd("discovery", "due", factory))
        except FileNotFoundError:
            code, out = 127, ""
        state.due = out if code == 0 else None
    for line in board_out(project, "list").splitlines():
        cells = line.split("\t")
        if len(cells) > 2:
            state.board.append(Board(cells[0], cells[1], cells[2], cells[3] if len(cells) > 3 else ""))
    state.free = board_out(project, "free")
    try:
        checkpoint = statefile.checkpoint(project)
    except statefile.NotAnObject as e:
        raise Failure(str(e))
    except statefile.StateError:
        checkpoint = {}
    state.milestone = checkpoint.get("milestone")
    state.open_prs = checkpoint.get("openPRs")
    read_milestone_mode(state, project)
    for path in sorted(glob.glob(os.path.join(project, "reports", "*-rca.md"))):
        m = re.search(r"(?mi)^\**Status\**:?\**\s*`?(\w+)([^\n]*)", read(path))
        if m:
            state.rcas.append((os.path.basename(path)[:-len("-rca.md")], m.group(1), m.group(2)))
    for line in read(os.path.join(factory, "BACKLOG.md")).splitlines():
        if line.startswith("- "):
            found = backlog.tag(line)
            if found != "none":
                state.tags.append(found)
            else:
                state.untagged += 1
    read_graph(state, project, factory, checkpoint)
    return state


def states(s):
    return {b.id: b.state for b in s.board}


def answered(s):
    return {q for q, st in states(s).items() if st == "answered"}


def record(s):
    """The live milestone record (id, step), or None when there is none or it is stale."""
    ms = s.milestone
    if isinstance(ms, dict) and ms.get("id") and ms.get("step") in STAGES:
        return ms["id"], ms["step"]
    return None


def open_handoffs(s, mid):
    ids = []
    for b in s.board:
        token = (re.split(r"[\s,]+", b.blocks.strip()) or [""])[0]
        if b.kind == "handoff" and b.state in ("open", "queued") and token == mid:
            ids.append(b.id)
    return ids


def blocked(s):
    """(pick why, wait why) when the live record cannot move, else None."""
    rec = record(s)
    if not rec or s.lean:
        return None
    mid, step = rec
    waiting = s.milestone.get("waiting") or []
    board = states(s)
    if waiting and all(board.get(q) in ("open", "queued") for q in waiting):
        return ("checkpoint milestone at step %s" % step,
                "milestone %s waits on open %s" % (mid, ", ".join(waiting)))
    handoffs = open_handoffs(s, mid)
    if s.drive_pass and s.chat and step in DESIGN_STAGES and handoffs:
        named = ", ".join(handoffs)
        return ("checkpoint milestone at step %s; chat design handoff %s open" % (step, named),
                "milestone %s at step %s waits on chat design handoff %s" % (mid, step, named))
    return None


def rca_due(s):
    """(id, why) of each RCA under investigation or waiting on an answered board item."""
    done = answered(s)
    found = []
    for rid, status, rest in s.rcas:
        if status == "investigating":
            found.append((rid, "RCA %s is investigating" % rid))
        elif status == "waiting" and set(re.findall(r"Q\d+", rest)) & done:
            found.append((rid, "RCA %s waits on an answered board item" % rid))
    return found


def tagged(s):
    return [t for t in s.tags if t in ("standalone bug", "standalone chore", "docs")]


def answered_note(s):
    return "answered " + ", ".join(sorted(answered(s), key=lambda q: (len(q), q)))


def movers(s):
    """What a pass can act on while no other pick matched: answered board items, open PRs (a merge
    needs a gh read), and untagged backlog items triage can ask about."""
    free = s.free.strip()
    slots = free == "none" or (free.isdigit() and int(free) > 0)
    found = []
    if answered(s):
        found.append(answered_note(s))
    if s.open_prs:
        found.append("open PRs")
    if s.untagged and slots:
        found.append("untagged backlog items")
    return found


def notes(s, rule):
    ms = s.milestone
    found = []
    if answered(s) and rule.name != "lean pass":
        found.append(answered_note(s))
    if isinstance(ms, dict) and ms.get("id"):
        if ms.get("step") in STAGES and s.lean:
            found.append("lean defers milestone %s at step %s" % (ms["id"], ms["step"]))
        elif ms.get("step") not in STAGES:
            found.append("stale checkpoint milestone record: %s step %r is not a stage 0-4; delete it"
                         % (ms["id"], ms.get("step")))
    if s.lean:
        found += ["lean defers debug %s" % rid for rid, _ in rca_due(s)]
        if "debug" in s.tags:
            found.append("lean defers the (debug) item")
    return found


RULES = [
    Rule("designQuestions unreadable", lambda s: s.design_error, FAIL, lambda s: s.design_error, False),
    Rule("milestone record", lambda s: record(s) and not s.lean and not blocked(s),
         lambda s: "milestone %s" % record(s)[0],
         lambda s: "checkpoint milestone at step %s" % record(s)[1], False),
    Rule("rca", lambda s: not s.lean and rca_due(s), lambda s: "debug %s" % rca_due(s)[0][0],
         lambda s: rca_due(s)[0][1], True),
    Rule("debug item", lambda s: not s.lean and "debug" in s.tags, "debug item",
         "a (debug) item in BACKLOG.md", True),
    Rule("discover", lambda s: s.due is not None, "discover",
         lambda s: "discovery due: %s" % " ".join(s.due.split()), True),
    Rule("tagged item", tagged, "run",
         lambda s: "%d tagged standalone/docs item(s) in BACKLOG.md" % len(tagged(s)), True),
    Rule("graph unreadable", lambda s: s.graph_error, FAIL, lambda s: s.graph_error, False),
    Rule("re-specced row", lambda s: s.regate, "run",
         lambda s: "re-specced row(s) awaiting spec-gate: %s" % ", ".join(s.regate), True),
    Rule("maxMergeRisk unreadable", lambda s: s.merge_error, FAIL, lambda s: s.merge_error, False),
    Rule("merge", lambda s: s.retry, "merge",
         lambda s: "Auto-merge retry for open PR(s): %s" % ", ".join(s.retry), False),
    Rule("gate-status row", lambda s: s.ready, "run",
         lambda s: "%s row(s) in a gate status: %s" % ("low-risk" if s.lean else "standalone",
                                                       ", ".join(s.ready)), False),
    Rule("lean pass", lambda s: s.lean and movers(s), "run",
         lambda s: "lean: no low-risk work; pass for %s" % "; ".join(movers(s)), False),
    Rule("lean drained", lambda s: s.lean, "drained", "lean: no low-risk work", False),
    Rule("blocked milestone moves", lambda s: blocked(s) and (movers(s) or s.rows_live),
         lambda s: "milestone %s" % record(s)[0], lambda s: blocked(s)[0], False),
    Rule("wait", blocked, "wait", lambda s: blocked(s)[1] + "; nothing else can move", False),
    Rule("continue", lambda s: True, "continue", "no early pick; go on from 'No active milestone'",
         False),
]


def value(cell, s):
    return cell(s) if callable(cell) else cell


def decide(s, rules=RULES):
    """The Pick of the first rule whose condition holds; raises Failure on an unreadable-file row.
    A `merge` pick carries on `then` the pick the rules after it give."""
    for i, rule in enumerate(rules):
        if not rule.when(s):
            continue
        pick, why = value(rule.pick, s), value(rule.why, s)
        if pick == FAIL:
            raise Failure(why)
        then = decide(s, rules[i + 1:]).pick if rule.name == "merge" else None
        extra = notes(s, rule)
        if extra:
            why = "%s (%s)" % (why, "; ".join(extra))
        return Pick(pick, why, rule.forced or bool(answered(s)), then)
    raise AssertionError("the continue row always matches")


def check_args(argv):
    """Exits 1 or 2 on a bad command line, as the usage above states."""
    if not argv or not argv[0]:
        print(USAGE, file=sys.stderr)
        sys.exit(1)
    if not os.path.isdir(argv[0]):
        print("next.py: no project dir: %s" % argv[0], file=sys.stderr)
        sys.exit(2)
    sub = argv[1] if len(argv) > 1 else ""
    counts = {"": (1,), "lean": (2,), "candidates": (2,), "report": (4, 5), "gaps": (3,)}
    if sub not in counts or (sub == "" and len(argv) > 1):
        print("next.py: unknown subcommand: %s" % sub, file=sys.stderr)
        sys.exit(2)
    if len(argv) not in counts[sub]:
        print(USAGE, file=sys.stderr)
        sys.exit(2)
    for arg in argv[2:4]:
        if not arg or "/" in arg:
            print("next.py: bad id or agent: '%s'" % arg, file=sys.stderr)
            sys.exit(2)
    if sub == "report" and not re.fullmatch(r"[a-z][a-z-]*", argv[3]):
        print("next.py: agent is not a lowercase name the counter counts: '%s'" % argv[3], file=sys.stderr)
        sys.exit(2)
    if len(argv) > 4 and not re.fullmatch(r"0*[1-9][0-9]*", argv[4]):
        print("next.py: count is not a positive integer: '%s'" % argv[4], file=sys.stderr)
        sys.exit(2)


def main(argv):
    check_args(argv)
    project, sub = argv[0], argv[1:]
    reports_dir = os.path.join(os.path.abspath(project), "reports")
    if sub and sub[0] == "report":
        first = max((n for n, _, _ in numbered(reports_dir, sub[1])), default=0) + 1
        for n in range(first, first + int(sub[3] if len(sub) > 3 else 1)):
            print(os.path.join(reports_dir, "%s-%s-%d.md" % (sub[1], sub[2], n)))
        return 0
    if sub and sub[0] == "gaps":
        gate = latest(reports_dir, sub[1], "spec-gate")[1]
        if gate and not awaits_gate(reports_dir, sub[1]):
            print(gate)
        return 0
    if sub == ["candidates"]:
        try:
            prs = merge_candidates(*graph_rows(project))
        except mdtable.TableError as e:
            print("next.py: %s" % e, file=sys.stderr)
            return 1
        for pr in prs:
            print("#%s" % pr)
        return 0
    try:
        got = decide(read_state(project, bash_dirname(bash_dirname(project)), sub == ["lean"]))
    except Failure as e:
        print("next.py: %s" % e, file=sys.stderr)
        return 1
    print("pick: %s\nwhy: %s\nforced: %s" % (got.pick, got.why, "yes" if got.forced else "no"))
    if got.then:
        print("then: %s" % got.then)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validates, routes, and retires the lines of <PROJECT_DIR>/reports/driver-handoff.md, the file
run-pass.py writes for the manager to route. Stdlib only.

Usage:
  driver-handoff.py list <PROJECT_DIR>                      read only
  driver-handoff.py route <PROJECT_DIR> <key> [<pr state>]  read only
  driver-handoff.py done <PROJECT_DIR> <key>

Line grammar, single-space separated: `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`.
  key     h<digits>, not the first field of an earlier non-blank line
  id      a task id, or `<first id>-<last id>` for a batch-level item (any non-empty field)
  kind    return | error | state | ci | auto-merge
  agent   `-`, `babysitter`, or one of spec-gate ticket implementer docs review acceptance-test suite
          tech-lead
  report  `-` or a path relative to PROJECT_DIR; the file need not exist
  word    `-` or the agent's verdict word or exit
  why     the rest of the line, non-empty
  Per kind: `return` has agent, report, and word all other than `-`; `ci` has agent `babysitter` and
  why `#<digits>`; `auto-merge` has why `#<digits>`. An empty field among the first six (two spaces
  in a row before the why) is malformed. The why is everything after the sixth space, so spaces in it,
  leading or two in a row, are kept as written; a why of only spaces is malformed.

list: prints `line: <the line as written>` per valid line and `malformed: <line number> <text>` per
invalid one, in file order (line numbers count from 1, blank lines included); blank lines are skipped.
  Exits: 0 no malformed line (also when no line is printed); 1 no handoff file, nothing printed;
  3 at least one malformed line (the valid ones still printed); 2 usage, or PROJECT_DIR is not a
  directory; 4 the file cannot be read (one stderr line).

route: the routing decision for the valid line (one `list` prints as `line:`) whose key is <key>.
Changes no file. Prints exactly one line:
  `route: <key> <kind>`        return, error
  `relaunch: <key> <id>`       state, the row's status in TASK-GRAPH.md is in_progress
  `retire: <key> <reason>`     state on any other status; ci or auto-merge whose PR is not live
  `route: <key> <kind> #<n>`   ci or auto-merge whose PR #<n> (the why) is live: the row's status is
                               in_review, checkpoint.json openPRs has the key <n>, and <pr state> is OPEN
  The row is read with `graph.sh <PROJECT_DIR>/TASK-GRAPH.md get <id>` beside this script. <pr state> is
  the `state` field of `gh pr view <n> --json state` (OPEN, MERGED, or CLOSED), required for ci and
  auto-merge and refused for the other kinds.
  Exits: 0 one line printed; 1 no handoff file, or no valid line with that key (a key only a
  malformed line holds included), nothing printed; 2 usage: PROJECT_DIR is not a directory, a
  <pr state> missing for ci or auto-merge, given for another kind, or not one of the three; 4 the
  handoff file, TASK-GRAPH.md, or checkpoint.json cannot be read or parsed, or the line's id has no
  graph row (one stderr line).

done: removes every line whose first field is <key>, keeping the other lines in order, and deletes
the file when no non-blank line remains. That includes a later line that reuses the key, which `list`
reports as malformed. The rewrite is a temp file in reports/ renamed over the original, so a failure
leaves the file as it was.
  Exits: 0 removed; 1 no handoff file, or no line with that key (the file is unchanged, so a second
  `done` of a key is a no-op); 2 usage, or PROJECT_DIR is not a directory; 4 the file cannot be read,
  written, or deleted (one stderr line, the file unchanged).
"""
import json
import os
import re
import subprocess
import sys
import tempfile

KINDS = ("return", "error", "state", "ci", "auto-merge")
AGENTS = ("-", "babysitter", "spec-gate", "ticket", "implementer", "docs", "review", "acceptance-test",
          "suite", "tech-lead")
KEY = re.compile(r"h[0-9]+")
PR = re.compile(r"#[0-9]+")
FILE = os.path.join("reports", "driver-handoff.md")
PR_STATES = ("OPEN", "MERGED", "CLOSED")
GRAPH_SH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graph.sh")
USAGE = ("usage: driver-handoff.py list <PROJECT_DIR> | route <PROJECT_DIR> <key> [<pr state>]"
         " | done <PROJECT_DIR> <key>")


class Fail(Exception):
    pass


def problem(line, seen):
    """The reason `line` is malformed, or None when it is valid."""
    fields = line.split(" ", 6)
    if len(fields) < 7 or "" in fields or not fields[6].strip():
        return "needs 7 non-empty fields"
    key, _id, kind, agent, report, word, why = fields
    if not KEY.fullmatch(key):
        return "bad key"
    if key in seen:
        return "key used by an earlier line"
    if kind not in KINDS:
        return "unknown kind"
    if agent not in AGENTS:
        return "unknown agent"
    if kind == "return" and "-" in (agent, report, word):
        return "return needs agent, report, and word"
    if kind == "ci" and agent != "babysitter":
        return "ci needs agent babysitter"
    if kind in ("ci", "auto-merge") and not PR.fullmatch(why):
        return "why must be #<n>"
    return None


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as e:
        raise Fail(f"driver-handoff.py: cannot read {path}: {e}")


def entries(text):
    """(line number, line, valid) per non-blank line, in file order."""
    seen = set()
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        yield number, line, problem(line, seen) is None
        seen.add(line.split(" ", 1)[0])


def cmd_list(path):
    text = read(path)
    if text is None:
        return 1
    bad = False
    for number, line, valid in entries(text):
        if valid:
            print(f"line: {line}")
        else:
            print(f"malformed: {number} {line}")
            bad = True
    return 3 if bad else 0


def row_status(project, rid):
    graph = os.path.join(project, "TASK-GRAPH.md")
    p = subprocess.run(["bash", GRAPH_SH, graph, "get", rid], capture_output=True, text=True)
    if p.returncode != 0:
        raise Fail(f"driver-handoff.py: graph.sh get {rid}: {p.stderr.strip() or f'exit {p.returncode}'}")
    for line in p.stdout.splitlines():
        if line.startswith("status="):
            return line[len("status="):]
    raise Fail(f"driver-handoff.py: {graph} has no status column")


def open_prs(project):
    path = os.path.join(project, "checkpoint.json")
    text = read(path)
    if text is None:
        raise Fail(f"driver-handoff.py: cannot read {path}: no such file")
    try:
        cp = json.loads(text)
    except ValueError as e:
        raise Fail(f"driver-handoff.py: cannot parse {path}: {e}")
    if not isinstance(cp, dict):
        raise Fail(f"driver-handoff.py: {path} is not a JSON object")
    prs = cp.get("openPRs")
    if prs is None:
        return {}
    if not isinstance(prs, dict):
        raise Fail(f"driver-handoff.py: {path}: openPRs is not an object")
    return prs


def cmd_route(project, path, key, state):
    text = read(path)
    if text is None:
        return 1
    line = next((ln for _, ln, valid in entries(text) if valid and ln.split(" ", 1)[0] == key), None)
    if line is None:
        return 1
    _, rid, kind, _, _, _, why = line.split(" ", 6)
    wants_state = kind in ("ci", "auto-merge")
    if wants_state != (state is not None) or (wants_state and state not in PR_STATES):
        print(f"driver-handoff.py: {kind} line {key}: a <pr state> ({', '.join(PR_STATES)}) is given "
              "for ci and auto-merge lines only", file=sys.stderr)
        return 2
    if kind in ("return", "error"):
        print(f"route: {key} {kind}")
        return 0
    status = row_status(project, rid)
    if kind == "state":
        print(f"relaunch: {key} {rid}" if status == "in_progress" else f"retire: {key} row {rid} is {status}")
        return 0
    n = why[1:]
    prs = open_prs(project)
    if status != "in_review":
        print(f"retire: {key} row {rid} is {status}, not in_review")
    elif n not in prs:
        print(f"retire: {key} checkpoint.json openPRs has no #{n}")
    elif state != "OPEN":
        print(f"retire: {key} PR #{n} is {state}")
    else:
        print(f"route: {key} {kind} {why}")
    return 0


def cmd_done(path, key):
    text = read(path)
    if text is None:
        return 1
    lines = text.splitlines(keepends=True)
    kept = [line for line in lines if line.rstrip("\r\n").split(" ", 1)[0] != key]
    if len(kept) == len(lines):
        return 1
    try:
        if not any(line.strip() for line in kept):
            os.remove(path)
            return 0
        fd, tmp = tempfile.mkstemp(prefix=".driver-handoff.", dir=os.path.dirname(path))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write("".join(kept))
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise
    except OSError as e:
        raise Fail(f"driver-handoff.py: cannot rewrite {path}: {e}")
    return 0


def main(argv):
    arity = {"list": (2,), "done": (3,), "route": (3, 4)}
    if not argv or len(argv) not in arity.get(argv[0], ()):
        print(USAGE, file=sys.stderr)
        return 2
    if not os.path.isdir(argv[1]):
        print(f"driver-handoff.py: not a directory: {argv[1]}", file=sys.stderr)
        return 2
    path = os.path.join(argv[1], FILE)
    try:
        if argv[0] == "route":
            return cmd_route(argv[1], path, argv[2], argv[3] if len(argv) == 4 else None)
        return cmd_list(path) if argv[0] == "list" else cmd_done(path, argv[2])
    except Fail as e:
        print(e, file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validates, routes, and retires the lines of <PROJECT_DIR>/reports/driver-handoff.md, the file
run-pass.py writes for the manager to route. Stdlib only.

Usage:
  driver-handoff.py list <PROJECT_DIR>                         read only
  driver-handoff.py next <PROJECT_DIR> <log> <host/owner/repo>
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

next: plans the routing of every valid line, in file order, in one call. <log> is the current run
log; each line this script appends to it is `HH:MM ` prefixed. Per line it does one of:
  malformed           logs `issue: driver handoff line <n> malformed: <text>` and prints a needs-you
                      line; the line stays for the owner to fix
  retire              logs `handoff <key> <id> <kind>: retired (<reason>)` and removes the line, for:
                      a state line whose row is not in_progress; a ci or auto-merge line whose PR is
                      not live (row not in_review, no checkpoint.json openPRs.<n>, or gh state not OPEN)
  error               logs `handoff <key> <id> error: needs you`, an `issue:` naming the why, prints a
                      needs-you line, and removes the line (the driver already made its rerun)
  route               logs `handoff <key> <id> <kind>: <action word>` and prints the action:
                        action: return <key> <id> <agent> <report>    route the report as <agent>'s return
                        action: relaunch <key> <id>                   state line, row in_progress
                        action: babysit <key> <id> <n>                ci line, PR #<n> live
                        action: auto-merge <key> <id> <n>             auto-merge line, PR #<n> live
                      the manager removes these lines with `done` when their routing is far enough
  kept                a line whose decision fails (no graph row, an unreadable TASK-GRAPH.md or
                      checkpoint.json, or a failed `gh pr view <n> --repo <host/owner/repo> --json
                      state`) logs an `issue:` and prints a needs-you line; the line stays for the
                      next pass
  A live PR: the row's status in TASK-GRAPH.md (`graph.sh get <id>` beside this script) is in_review,
  checkpoint.json openPRs has the key <n>, and gh reports state OPEN. gh is called only for a ci or
  auto-merge line whose row and openPRs entry are live.
  Stdout: zero or more `needs-you: <text>` lines (already logged as `needs-you:` in <log>; the manager
  carries each under Needs you, a handoff item in a drive pass), then zero or more action lines.
  Exits: 0 planned (also when nothing is printed); 1 no handoff file, nothing printed or logged;
  2 usage, or PROJECT_DIR is not a directory; 4 the handoff file or <log> cannot be read or written, or
  a retire's rewrite fails (one stderr line; stdout empty, so the manager routes nothing; lines
  retired before the failure stay retired and logged).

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
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

KINDS = ("return", "error", "state", "ci", "auto-merge")
AGENTS = ("-", "babysitter", "spec-gate", "ticket", "implementer", "docs", "review", "acceptance-test",
          "suite", "tech-lead")
KEY = re.compile(r"h[0-9]+")
PR = re.compile(r"#[0-9]+")
FILE = os.path.join("reports", "driver-handoff.md")
USAGE = ("usage: driver-handoff.py list <PROJECT_DIR> | next <PROJECT_DIR> <log> <host/owner/repo>"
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
    try:
        cmd = plugin.script_cmd("graph", graph, "get", rid)
    except FileNotFoundError as e:
        raise Fail(f"driver-handoff.py: graph.sh get {rid}: no script named {e}")
    p = subprocess.run(cmd, capture_output=True, text=True)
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


def pr_state(repo, n):
    try:
        p = subprocess.run(["gh", "pr", "view", n, "--repo", repo, "--json", "state", "-q", ".state"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Fail(f"gh pr view #{n}: {e}")
    if p.returncode != 0:
        raise Fail(f"gh pr view #{n}: {p.stderr.strip() or f'exit {p.returncode}'}")
    return p.stdout.strip()


def decide(project, repo, rid, kind, why):
    """(action word, rest) for a routed line, or ("retired", reason)."""
    if kind == "state":
        status = row_status(project, rid)
        return ("relaunch", "") if status == "in_progress" else ("retired", f"row {rid} is {status}")
    n = why[1:]
    status = row_status(project, rid)
    if status != "in_review":
        return "retired", f"row {rid} is {status}, not in_review"
    if n not in open_prs(project):
        return "retired", f"checkpoint.json openPRs has no #{n}"
    state = pr_state(repo, n)
    if state != "OPEN":
        return "retired", f"PR #{n} is {state}"
    return ("babysit" if kind == "ci" else "auto-merge"), n


def cmd_next(project, path, log, repo):
    text = read(path)
    if text is None:
        return 1
    out = []

    def logline(line):
        try:
            with open(log, "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%H:%M')} {line}\n")
        except OSError as e:
            raise Fail(f"driver-handoff.py: cannot write {log}: {e}")

    def needs_you(line):
        logline(f"needs-you: {line}")
        out.append(f"needs-you: {line}")

    for number, line, valid in list(entries(text)):
        if not valid:
            logline(f"issue: driver handoff line {number} malformed: {line}")
            needs_you(f"driver handoff line {number} is malformed; fix or delete it in {FILE}: {line}")
            continue
        key, rid, kind, agent, report, _, why = line.split(" ", 6)
        if kind == "return":
            logline(f"handoff {key} {rid} return: route {agent} return")
            out.append(f"action: return {key} {rid} {agent} {report}")
            continue
        if kind == "error":
            logline(f"handoff {key} {rid} error: needs you")
            logline(f"issue: driver handoff {key} {rid}: {why}")
            needs_you(f"{rid}: the pass driver failed twice ({why}); see the run log")
            cmd_done(path, key)
            continue
        try:
            word, rest = decide(project, repo, rid, kind, why)
        except Fail as e:
            logline(f"issue: driver handoff {key} {rid} {kind}: {e}; line kept")
            needs_you(f"driver handoff {key} ({rid} {kind}) could not be routed: {e}")
            continue
        if word == "retired":
            logline(f"handoff {key} {rid} {kind}: retired ({rest})")
            cmd_done(path, key)
            continue
        logline(f"handoff {key} {rid} {kind}: {word}")
        out.append(f"action: {word} {key} {rid}" + (f" {rest}" if rest else ""))
    for line in out:
        print(line)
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
    arity = {"list": (2,), "done": (3,), "next": (4,)}
    if not argv or len(argv) not in arity.get(argv[0], ()):
        print(USAGE, file=sys.stderr)
        return 2
    if not os.path.isdir(argv[1]):
        print(f"driver-handoff.py: not a directory: {argv[1]}", file=sys.stderr)
        return 2
    path = os.path.join(argv[1], FILE)
    try:
        if argv[0] == "next":
            return cmd_next(argv[1], path, argv[2], argv[3])
        return cmd_list(path) if argv[0] == "list" else cmd_done(path, argv[2])
    except Fail as e:
        print(e, file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validates and retires the lines of <PROJECT_DIR>/reports/driver-handoff.md, the file run-pass.py
writes for the manager to route. Stdlib only.

Usage:
  driver-handoff.py list <PROJECT_DIR>         read only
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
  why `#<digits>`; `auto-merge` has why `#<digits>`. Any empty field (two spaces in a row) is malformed.

list: prints `line: <the line as written>` per valid line and `malformed: <line number> <text>` per
invalid one, in file order (line numbers count from 1, blank lines included); blank lines are skipped.
  Exits: 0 no malformed line (also when no line is printed); 1 no handoff file, nothing printed;
  3 at least one malformed line (the valid ones still printed); 2 usage, or PROJECT_DIR is not a
  directory; 4 the file cannot be read (one stderr line).

done: removes every line whose first field is <key>, keeping the other lines in order, and deletes
the file when no non-blank line remains. The rewrite is a temp file in reports/ renamed over the
original, so a failure leaves the file as it was.
  Exits: 0 removed; 1 no handoff file, or no line with that key (the file is unchanged, so a second
  `done` of a key is a no-op); 2 usage, or PROJECT_DIR is not a directory; 4 the file cannot be read,
  written, or deleted (one stderr line, the file unchanged).
"""
import os
import re
import sys
import tempfile

KINDS = ("return", "error", "state", "ci", "auto-merge")
AGENTS = ("-", "babysitter", "spec-gate", "ticket", "implementer", "docs", "review", "acceptance-test",
          "suite", "tech-lead")
KEY = re.compile(r"h[0-9]+")
PR = re.compile(r"#[0-9]+")
FILE = os.path.join("reports", "driver-handoff.md")
USAGE = "usage: driver-handoff.py list <PROJECT_DIR> | done <PROJECT_DIR> <key>"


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


def cmd_list(path):
    text = read(path)
    if text is None:
        return 1
    seen, bad = set(), False
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        if problem(line, seen) is None:
            print(f"line: {line}")
        else:
            print(f"malformed: {number} {line}")
            bad = True
        seen.add(line.split(" ", 1)[0])
    return 3 if bad else 0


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
    if not ((len(argv) == 2 and argv[0] == "list") or (len(argv) == 3 and argv[0] == "done")):
        print(USAGE, file=sys.stderr)
        return 2
    if not os.path.isdir(argv[1]):
        print(f"driver-handoff.py: not a directory: {argv[1]}", file=sys.stderr)
        return 2
    path = os.path.join(argv[1], FILE)
    try:
        return cmd_list(path) if argv[0] == "list" else cmd_done(path, argv[2])
    except Fail as e:
        print(e, file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

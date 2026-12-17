#!/usr/bin/env python3
"""Decides what the end of a drive loop's log means for the owner. Read-only; calls no gh.

Usage: drive-end.py classify <drive log> [<QUESTIONS.md>]

`classify` prints these `key: value` lines, one per key, in this order:
  end      ended | interrupted | running
  class    stop | pause | wait | drained | nochange | cap | yield | none
  reason   the stop or pause line's text after "HH:MM ", or the pick's reason for wait and drained;
           `-` for nochange, none, or an empty reason
  passes   count of `HH:MM pass <N>: ` lines (`not run` and `hit the usage limit` lines excluded)
  cost     the value of the last `total cost:` line, or `-`
  new      space-separated ids `Q<n>`, ascending, of board items numbered at least the log's
           `board: Q<n> <path>` mark that are open or answered (queued and unanswered items are
           neither); `-` when none, when the log has no mark or `board: none`, or when the mark's
           board cannot be read. The board is <QUESTIONS.md> when given, else the mark's path.
  notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained,
           nochange, or none while `new` is not `-`; interrupted; running with class `pause`)
  pauses   count of `paused until` lines

`end` is `ended` when a line is `HH:MM ended`; else `interrupted` when no live manager lock of the
project (the log's grandparent directory) has an owner starting with `drive-` and the log was last
written more than 120 seconds ago; else `running`. `lock.sh status` is run only in the second case.

Exit codes: 0 printed; 1 the log, or a board named on the command line, cannot be read, or the
`lock.sh status` call failed (message on stderr; never a guessed `end`); 2 usage error.

Importable (load by path; the name has a hyphen): summarize(log, board=None) -> End, the values
`classify` prints, and DriveEndError, raised for every exit-1 case. Callers: the question bot.
"""
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "bot"))
import board as boardlib  # noqa: E402

OLD_SECONDS = 120
STAMP = r"\d\d:\d\d "
ENDED = re.compile(rf"^{STAMP}ended$")
YIELD = re.compile(rf"^{STAMP}(stopped before pass \d+: an interactive session.*)$")
CAP = re.compile(rf"^{STAMP}(stopped at the \d+-pass cap.*)$")
STOP = re.compile(rf"^{STAMP}(stopped\b.*)$")
NOT_RUN = re.compile(rf"^{STAMP}pass \d+ not run: next\.sh pick (wait|drained) \((.*)\)$")
PASS = re.compile(rf"^{STAMP}pass \d+: ")
CHANGED = re.compile(r"\bchanged=(yes|no)\b")
PAUSE = re.compile(rf"^{STAMP}(pass \d+ hit the usage limit; paused until .*)$")
COST = re.compile(rf"^{STAMP}total cost: (.*)$")
MARK = re.compile(rf"^{STAMP}board: (?:Q(\d+) (.+)|none)$")


class DriveEndError(Exception):
    pass


@dataclass
class End:
    end: str
    cls: str
    reason: str
    passes: int
    cost: str
    new: list
    notify: bool
    pauses: int


def read_text(path, what):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError as e:
        raise DriveEndError(f"cannot read {what} {path}: {e.strerror or e}")


def live_drive_lock(project):
    done = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "lock.sh"), "status", project],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise DriveEndError(f"lock.sh status {project} failed: {done.stderr.strip() or done.returncode}")
    try:
        locks = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    except ValueError as e:
        raise DriveEndError(f"lock.sh status {project} printed unreadable output: {e}")
    return any(str(lock.get("owner", "")).startswith("drive-") for lock in locks)


def end_of(log, lines):
    if any(ENDED.match(line) for line in lines):
        return "ended"
    if time.time() - os.stat(log).st_mtime <= OLD_SECONDS:
        return "running"
    project = os.path.dirname(os.path.dirname(os.path.realpath(log)))
    return "running" if live_drive_lock(project) else "interrupted"


def last_match(pattern, lines):
    found = [m for line in lines if (m := pattern.match(line))]
    return found[-1] if found else None


def classify(lines, end):
    """Returns the class and its reason from the log's lines."""
    for pattern in (YIELD, CAP, STOP):
        if m := last_match(pattern, lines):
            return {YIELD: "yield", CAP: "cap", STOP: "stop"}[pattern], m.group(1)
    if m := last_match(NOT_RUN, lines):
        return m.group(1), m.group(2)
    others = [line for line in lines if not PASS.match(line)]
    if end == "running" and others and (m := PAUSE.match(others[-1])):
        return "pause", m.group(1)
    passes = [line for line in lines if PASS.match(line)]
    if passes and (m := CHANGED.search(passes[-1])) and m.group(1) == "no":
        return "nochange", ""
    return "none", ""


def new_items(lines, board_arg):
    mark = next((m for line in lines if (m := MARK.match(line))), None)
    usable = mark is not None and mark.group(1) is not None
    path = board_arg or (mark.group(2) if usable else None)
    if path is None:
        return []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        if board_arg:
            raise DriveEndError(f"cannot read board {path}: {e.strerror or e}")
        return []
    if not usable:
        return []
    first = int(mark.group(1))
    items = [i for i in boardlib.parse(text).items
             if int(i.id[1:]) >= first and (boardlib.is_open(i) or i.answer)]
    return [i.id for i in sorted(items, key=lambda i: int(i.id[1:]))]


def owner_needed(end, cls, new):
    if end == "interrupted":
        return True
    if end == "running":
        return cls == "pause"
    if cls in ("stop", "cap"):
        return True
    return cls != "yield" and bool(new)


def summarize(log, board=None):
    lines = read_text(log, "log").splitlines()
    end = end_of(log, lines)
    cls, reason = classify(lines, end)
    cost = last_match(COST, lines)
    new = new_items(lines, board)
    return End(end=end, cls=cls, reason=reason.strip() or "-",
               passes=sum(1 for line in lines if PASS.match(line)),
               cost=cost.group(1).strip() if cost else "-", new=new,
               notify=owner_needed(end, cls, new), pauses=sum(1 for line in lines if PAUSE.match(line)))


def render(e):
    return "".join(f"{k}: {v}\n" for k, v in (
        ("end", e.end), ("class", e.cls), ("reason", e.reason), ("passes", e.passes), ("cost", e.cost),
        ("new", " ".join(e.new) or "-"), ("notify", "yes" if e.notify else "no"), ("pauses", e.pauses)))


def main(argv):
    if len(argv) not in (2, 3) or argv[0] != "classify":
        print("usage: drive-end.py classify <drive log> [<QUESTIONS.md>]", file=sys.stderr)
        return 2
    try:
        sys.stdout.write(render(summarize(*argv[1:])))
    except DriveEndError as e:
        print(f"drive-end.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

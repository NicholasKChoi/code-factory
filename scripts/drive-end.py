#!/usr/bin/env python3
"""Decides what the end of a drive loop's log means for the owner. Read-only; calls no gh.

Usage: drive-end.py classify <drive log> [<QUESTIONS.md>]
       drive-end.py footer <FACTORY_DIR> [--disconnected]

`classify` prints these `key: value` lines, one per key, in this order:
  end      ended | interrupted | running
  class    stop | pause | wait | drained | nochange | cap | yield | none; yield is a stop for a
           waiting interactive session or a `plugin-updated:` line (a script the loop calls was gone,
           and its drive request restarts it on the updated plugin)
           (`drained` is only in logs of older versions)
  reason   the stop or pause line's text after "HH:MM ", or the pick's reason for wait and drained;
           `-` for nochange, none, or an empty reason
  passes   count of `HH:MM pass <N>: ` lines (`not run` and `hit the usage limit` lines excluded)
  cost     the value of the last `total cost:` line, or `-`
  new      space-separated ids `Q<n>`, ascending, of board items numbered at least the log's
           `board: Q<n> <path>` mark that are open or answered (queued and unanswered items are
           neither); `-` when none, when the log has no mark or `board: none`, or when the mark's
           board cannot be read. The board is <QUESTIONS.md> when given, else the mark's path.
  notify   yes | no: whether the owner is needed (ended with stop or cap, or with wait, drained,
           nochange, or none while `new` is not `-`; interrupted; running with class `pause`); never
           for an ended yield, a plugin update included
  pauses   count of `paused until` lines (a usage-limit or usage-cap pause)

`end` is `ended` when a line is `HH:MM ended`; else `interrupted` when no live manager lock of the
project (the log's grandparent directory) has an owner starting with `drive-` and the log was last
written more than 120 seconds ago; else `running`. `lock.py status` is run only in the second case, and
a caller summarizing several logs passes one LockReader so it runs at most once per project.

Exit codes of `classify`: 0 printed; 1 the log, or a board named on the command line, cannot be read,
or the `lock.py status` call failed or did not return within LOCK_TIMEOUT seconds (message on stderr;
never a guessed `end`); 2 usage error.

`footer` prints one line, or nothing when nothing waits: `◇ factory: <parts>`, or
`◇ factory: disconnected · <parts>` with `--disconnected`. <parts> are joined with ` · `: first
`<slug> drive stopped` for each project under <FACTORY_DIR>/projects (name order) whose newest
`reports/drive-*.md` has `end` ended with `class` stop or cap, or `end` interrupted, and that has no
live lock of any owner (`lock.py status <project>`, read once per project); then `<n> open`, the board items for which
`bot/board.py` `is_open` holds across every project's QUESTIONS.md, omitted when 0. A project whose
log, board, or lock status cannot be read contributes nothing, with the reason on stderr.
Exit codes of `footer`: 0 printed (an empty output included); 1 <FACTORY_DIR>/projects cannot be
listed (message on stderr); 2 usage error.

Importable (load by path; the name has a hyphen): summarize(log, board=None, locks=None) -> End, the values
`classify` prints, LockReader (`locks`: shares one lock read per project across summarize calls; a
failed or timed-out read is kept and raised again, never read as no locks), and DriveEndError, raised
for every exit-1 case of `classify`. Callers: the
question bot, and the prompt footer hook (hooks/register.ts) through `footer`.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "bot"))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import board as boardlib  # noqa: E402
import plugin  # noqa: E402

OLD_SECONDS = 120
LOCK_TIMEOUT = 30  # seconds; lock.py waits on a mutex that a stuck holder can keep
STAMP = r"\d\d:\d\d "
ENDED = re.compile(rf"^{STAMP}ended$")
YIELD = re.compile(rf"^{STAMP}(stopped before pass \d+: an interactive session.*)$")
UPDATED = re.compile(rf"^{STAMP}(plugin-updated: .*)$")
CAP = re.compile(rf"^{STAMP}(stopped at the \d+-pass cap.*)$")
STOP = re.compile(rf"^{STAMP}(stopped\b.*)$")
NOT_RUN = re.compile(rf"^{STAMP}pass \d+ not run: next\.(?:sh|py) pick (wait|drained) \((.*)\)$")
PASS = re.compile(rf"^{STAMP}pass \d+: ")
CHANGED = re.compile(r"\bchanged=(yes|no)\b")
PAUSE = re.compile(rf"^{STAMP}((?:pass \d+ hit the usage limit|usage cap before pass \d+: [^;]*); paused until .*)$")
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


def live_locks(project):
    try:
        done = subprocess.run(plugin.script_cmd("lock", "status", project),
                              capture_output=True, text=True, timeout=LOCK_TIMEOUT)
    except FileNotFoundError as e:
        raise DriveEndError(f"lock.py status {project} failed: no script named {e}")
    except subprocess.TimeoutExpired:
        raise DriveEndError(f"lock.py status {project} did not return within {LOCK_TIMEOUT} seconds")
    if done.returncode != 0:
        raise DriveEndError(f"lock.py status {project} failed: {done.stderr.strip() or done.returncode}")
    try:
        return [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    except ValueError as e:
        raise DriveEndError(f"lock.py status {project} printed unreadable output: {e}")


class LockReader:
    """Reads each project's lock status once and serves every later call from that read, a failure
    included, so a failed read is never taken for an empty lock list."""

    def __init__(self):
        self.reads = {}

    def __call__(self, project):
        if project not in self.reads:
            try:
                self.reads[project] = (live_locks(project), None)
            except DriveEndError as e:
                self.reads[project] = (None, e)
        found, error = self.reads[project]
        if error:
            raise error
        return found


def live_drive_lock(project, locks):
    return any(str(lock.get("owner", "")).startswith("drive-") for lock in locks(project))


def end_of(log, lines, locks):
    if any(ENDED.match(line) for line in lines):
        return "ended"
    if time.time() - os.stat(log).st_mtime <= OLD_SECONDS:
        return "running"
    project = os.path.dirname(os.path.dirname(os.path.realpath(log)))
    return "running" if live_drive_lock(project, locks) else "interrupted"


def last_match(pattern, lines):
    found = [m for line in lines if (m := pattern.match(line))]
    return found[-1] if found else None


def classify(lines, end):
    """Returns the class and its reason from the log's lines."""
    for pattern in (YIELD, UPDATED, CAP, STOP):
        if m := last_match(pattern, lines):
            return {YIELD: "yield", UPDATED: "yield", CAP: "cap", STOP: "stop"}[pattern], m.group(1)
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


def summarize(log, board=None, locks=None):
    lines = read_text(log, "log").splitlines()
    end = end_of(log, lines, locks or live_locks)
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


USAGE = ("usage: drive-end.py classify <drive log> [<QUESTIONS.md>]\n"
         "       drive-end.py footer <FACTORY_DIR> [--disconnected]")


def open_count(project):
    try:
        with open(os.path.join(project, "QUESTIONS.md"), encoding="utf-8", errors="replace") as f:
            text = f.read()
    except FileNotFoundError:
        return 0
    except OSError as e:
        raise DriveEndError(f"cannot read board {project}/QUESTIONS.md: {e.strerror or e}")
    return boardlib.open_count(boardlib.parse(text))


def drive_stopped(project):
    logs = sorted(glob.glob(os.path.join(glob.escape(project), "reports", "drive-*.md")))
    if not logs:
        return False
    locks = LockReader()
    found = summarize(logs[-1], locks=locks)
    if found.end != "interrupted" and not (found.end == "ended" and found.cls in ("stop", "cap")):
        return False
    return not locks(os.path.realpath(project))


def footer_parts(factory):
    """Returns (stopped slugs, open count); a project that cannot be read adds nothing."""
    root = os.path.join(factory, "projects")
    try:
        names = sorted(n for n in os.listdir(root) if os.path.isdir(os.path.join(root, n)))
    except OSError as e:
        raise DriveEndError(f"cannot list {root}: {e.strerror or e}")
    stopped, total = [], 0
    for name in names:
        project = os.path.join(root, name)
        try:
            count, down = open_count(project), drive_stopped(project)
        except DriveEndError as e:
            print(f"drive-end.py: {name}: {e}", file=sys.stderr)
            continue
        total += count
        if down:
            stopped.append(name)
    return stopped, total


def footer_main(args):
    flags = [a for a in args if a.startswith("--")]
    rest = [a for a in args if not a.startswith("--")]
    if len(rest) != 1 or flags not in ([], ["--disconnected"]):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        stopped, total = footer_parts(rest[0])
    except DriveEndError as e:
        print(f"drive-end.py: {e}", file=sys.stderr)
        return 1
    parts = [f"{name} drive stopped" for name in stopped] + ([f"{total} open"] if total else [])
    if parts:
        prefix = "◇ factory: disconnected · " if flags else "◇ factory: "
        print(prefix + " · ".join(parts))
    return 0


def main(argv):
    if argv[:1] == ["footer"]:
        return footer_main(argv[1:])
    if len(argv) not in (2, 3) or argv[0] != "classify":
        print(USAGE, file=sys.stderr)
        return 2
    try:
        sys.stdout.write(render(summarize(*argv[1:])))
    except DriveEndError as e:
        print(f"drive-end.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

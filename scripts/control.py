#!/usr/bin/env python3
"""The owner's remote actions on one project, shared by the Discord bot and session commands.

Usage:
  control.py <PROJECT_DIR> file <bug|chore|docs|feature> <summary words...> [--source Discord|session]
  control.py <PROJECT_DIR> drive [--source Discord|session]
  control.py <PROJECT_DIR> status

file appends a tagged bullet to the repo's BACKLOG.md and, when PROJECT.md sets
`driveOnAnswer: true`, also leaves a drive request. drive checks the manager lock, then leaves a
drive request. A request is a file in the per-user state dir, left for the question bot to start
drive-loop.sh --from-answer from. A bot serves a project when its bot.alive heartbeat there is
fresh and lists the resolved project dir. Neither action commits.

status prints where the project stands: manager lock, task counts, ready ids, question board, and
the newest drive log. It only reads: no file is written and no manager lock is taken. A source that
fails prints `<Section>: unavailable (<error>)` on its own line and the exit stays 0.

stdout is one reply of at most 1900 characters; stderr carries the reason for exits 1 and 2.
Exit codes:
  0  done: the item was filed, or the request was written and a running bot serves the project;
     status printed its summary
  1  unexpected failure (drive: lock.sh status failed; file or drive: a write raised OSError; file: reading PROJECT.md raised OSError)
  2  usage or input error, or PROJECT_DIR has no TASK-GRAPH.md
  3  drive refused: an interactive manager holds the project; stdout is its holder summary
  4  the request was written but no running bot serves the project (for file, the item was filed);
     the reply tells how to start the drive, and when the project path is too long for the reply to
     fit with it, a shorter form without the path says so
  5  file duplicate: the same tag and text is already in BACKLOG.md; nothing written
"""
import argparse
import collections
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "bot"))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import board  # noqa: E402
import intake  # noqa: E402
import plugin  # noqa: E402

CAP = 1900
TASK_ORDER = ("draft spec_ready ready in_progress needs_review reviewed tested in_review awaiting_merge "
              "integrated needs_spec rework bounced blocked superseded discarded").split()
QUESTION_MAX = 100
OPEN_LINES_MAX = 10
DRIVE_LOG = re.compile(r"^drive-(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(?:\d\d(?:_\d\d)?)?\.md$")


class Failed(Exception):
    def __init__(self, step, error):
        super().__init__(f"{step}: {error}")


def fit(head, text, tail=""):
    """The reply head + text + tail, with text cut to end in … so the reply fits CAP."""
    over = len(head) + len(text) + len(tail) + len("\n") - CAP  # print adds the newline
    if over > 0 and text:
        text = text[:max(len(text) - over - 1, 0)] + "…"
    return head + text + tail


def holder_summary(lock):
    """A lock.sh status line in the format lock.sh prints after HELD."""
    return "%s manager (owner %s), mode %s, phase %r, updated %s" % (
        lock.get("kind"), lock.get("owner"), lock.get("mode"), lock.get("phase"), lock.get("updated"))


def lock_holder(project):
    try:
        cmd = plugin.script_cmd("lock", "status", project)
    except FileNotFoundError as e:
        raise Failed("lock.sh status", f"no script named {e}")
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed("lock.sh status", done.stderr.strip() or f"exit {done.returncode}")
    try:
        locks = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    except ValueError as e:
        raise Failed("lock.sh status", e)
    return locks[0] if locks else None


def write_request(project, source):
    try:
        path = intake.drive_request_path(project)
    except OSError as e:
        raise Failed("create state dir for drive request", e)
    try:
        fd, tmp = tempfile.mkstemp(dir=intake.state_dir(), prefix=".drive-request-")
        try:
            with os.fdopen(fd, "w") as f:
                f.write(f"at={time.strftime('%Y-%m-%dT%H:%M:%S%z')}\nsource={source}\n")
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise
    except OSError as e:
        raise Failed(f"write drive request {path}", e)


def served(project):
    """The bot-serves rule: bot.alive is fresh and lists the resolved project dir."""
    try:
        path = intake.alive_path()
        if time.time() - os.stat(path).st_mtime >= intake.ALIVE_STALE:
            return False
        with open(path) as f:
            return project in f.read().splitlines()
    except (OSError, ValueError):
        return False


def waiting(project, head, text):
    """The exit-4 reply's tail: how to get the waiting request started.

    The commands stay whole while the reply fits CAP with text cut to its minimum; past that the tail
    drops the project path, which fit cannot cut."""
    loop = shlex.join(plugin.script_cmd("drive-loop", project))
    board = os.path.join(project, "QUESTIONS.md")
    has_board = os.path.exists(board)
    if not has_board:
        tail = ("\nThe drive request waits: no question bot serves this project, and it has no "
                f"QUESTIONS.md for one. Run the drive from a normal shell:\n{loop}")
    else:
        bot = shlex.join(plugin.script_cmd("question-bot", "start", board))
        tail = ("\nThe drive request waits for the question bot, which is not serving this project. "
                f"Start it:\n{bot}\nor run the drive from a normal shell:\n{loop}")
    if len(head) + len("…" if text else "") + len(tail) + len("\n") <= CAP:
        return tail
    start = "Start the question bot with question-bot.sh start on the project's QUESTIONS.md, or run" if has_board else "Run"
    return f"\nThe drive request waits. {start} the drive with drive-loop.sh from a normal shell on the project dir. " \
           "The project path is too long to print."


def file_item(project, kind, summary, source):
    slug = os.path.basename(project)
    try:
        line = intake.add(project, kind, summary, source=source)
    except OSError as e:
        raise Failed("append to BACKLOG.md", e)
    if line is None:
        item = intake.bullet(kind, summary, source=source).partition(intake.OWNER_VIA)[0]
        return 5, fit(f"Already filed for {slug}: ", item)
    head, text = f"Filed for {slug}: ", line.rstrip("\n")
    try:
        opted_in = intake.drive_on_answer(project)
    except OSError as e:
        raise Failed("read PROJECT.md", e)
    if not opted_in:
        return 0, fit(head, text, "\nThe next manager run picks it up.")
    write_request(project, source)
    if served(project):
        return 0, fit(head, text, "\nA drive starts in about a minute.")
    return 4, fit(head, text, waiting(project, head, text))


def drive(project, source):
    slug = os.path.basename(project)
    holder = lock_holder(project)
    if holder is not None and holder.get("kind") == "interactive":
        return 3, fit("", holder_summary(holder))
    write_request(project, source)
    if not served(project):
        head = f"Drive requested for {slug}."
        return 4, fit(head, "", waiting(project, head, ""))
    if holder is not None and holder.get("kind") == "drive":
        return 0, fit(f"A drive loop already runs for {slug}; it takes one more pass. Holder: ",
                      holder_summary(holder))
    return 0, fit(f"A drive for {slug} starts in about a minute.", "")


def first_line(error):
    return (str(error).splitlines() or [""])[0]


def unavailable(section, error):
    return f"{section}: unavailable ({first_line(error)})"


def manager_lines(project):
    try:
        holder = lock_holder(project)
    except Failed as e:
        return [unavailable("Manager", e)]
    return ["Manager: none running" if holder is None else f"Manager: {holder_summary(holder)}"]


def graph_rows(project):
    try:
        cmd = plugin.script_cmd("graph", os.path.join(project, "TASK-GRAPH.md"), "list", "status")
    except FileNotFoundError as e:
        raise Failed("graph.sh", f"no script named {e}")
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed("graph.sh", done.stderr.strip() or f"exit {done.returncode}")
    return [line.split("\t") for line in done.stdout.splitlines() if line.strip()]


def tasks_line(rows):
    counts = collections.Counter(status for _, status in rows)
    known = [s for s in TASK_ORDER if s in counts]
    order = known + sorted(s for s in counts if s not in TASK_ORDER)
    return "Tasks: " + (", ".join(f"{s} {counts[s]}" for s in order) or "none")


def ready_ids(rows):
    return [task for task, status in rows if status == "ready"]


def ready_line(ids, shown):
    if shown >= len(ids):
        return "Ready: " + (", ".join(ids) or "none")
    return "Ready: " + "".join(i + ", " for i in ids[:shown]) + f"…, and {len(ids) - shown} more"


def board_section(project):
    """The Board summary line and one line per open item, or (an unavailable line, [])."""
    path = os.path.join(project, "QUESTIONS.md")
    try:
        with open(path) as f:
            items = board.parse(f.read()).items
    except FileNotFoundError:
        return "Board: none", []
    except (OSError, ValueError) as e:
        return unavailable("Board", e), []
    count = {"open": 0, "queued": 0, "answered": 0}
    lines = []
    for i in items:
        state = "answered" if i.answer else "queued" if i.fields.get("queued") else "open"
        count[state] += 1
        if state == "open":
            question = i.question
            if len(question) > QUESTION_MAX:
                question = question[:QUESTION_MAX - 1] + "…"
            blocks = i.fields.get("blocks", "")
            kind = i.fields.get("kind", "") + (f"; blocks {blocks}" if blocks else "")
            lines.append(f"{i.id} ({kind}): {question}")
    return f"Board: {count['open']} open, {count['queued']} queued, {count['answered']} answered", lines


def last_drive_lines(project):
    reports = os.path.join(project, "reports")
    try:
        names = sorted(n for n in os.listdir(reports) if DRIVE_LOG.match(n))
    except FileNotFoundError:
        names = []
    except OSError as e:
        return [unavailable("Last drive", e)]
    if not names:
        return ["Last drive: none"]
    y, mo, d, h, mi = DRIVE_LOG.match(names[-1]).groups()
    try:
        with open(os.path.join(reports, names[-1])) as f:
            log = f.read().splitlines()
    except (OSError, ValueError) as e:
        return [unavailable("Last drive", e)]
    passes = sum(1 for line in log if re.match(r"\d\d:\d\d pass \d+: ", line))
    when = f"{y}-{mo}-{d} {h}:{mi}"
    if not any(re.fullmatch(r"\d\d:\d\d ended", line) for line in log):
        return [f"Last drive: {when}, running or interrupted ({passes} passes so far)"]
    stops = [line for line in log if re.match(r"\d\d:\d\d stopped", line)]
    outcome = stops[-1][len("HH:MM stopped"):].removeprefix(":").strip() if stops else "drained"
    costs = [line for line in log if re.match(r"\d\d:\d\d total cost: ", line)]
    cost = costs[-1][len("HH:MM total cost: "):].strip() if costs else "-"
    return [f"Last drive: {when}, {passes} passes, {outcome}, cost ${cost}"]


def trimmed(head, tasks, ids, ready_error, board_head, open_lines, tail):
    """The status text within CAP: open item lines drop first, then Ready ids, then a last-resort cut."""
    def text(items_shown, ids_shown):
        more = [f"… and {len(open_lines) - items_shown} more"] if items_shown < len(open_lines) else []
        ready = [ready_error] if ids is None else [ready_line(ids, ids_shown)]
        return "\n".join(head + tasks + ready + [board_head] + open_lines[:items_shown] + more + tail)

    items_shown = min(len(open_lines), OPEN_LINES_MAX)
    ids_shown = len(ids or [])
    while len(text(items_shown, ids_shown)) > CAP - 1 and items_shown > 0:
        items_shown -= 1
    while len(text(items_shown, ids_shown)) > CAP - 1 and ids_shown > 0:
        ids_shown -= 1
    out = text(items_shown, ids_shown)
    return out if len(out) <= CAP - 1 else out[:CAP - 2] + "…"


def status(project):
    head = [os.path.basename(project)] + manager_lines(project)
    try:
        rows = graph_rows(project)
        tasks, ids, ready_error = [tasks_line(rows)], ready_ids(rows), None
    except Failed as e:
        tasks, ids, ready_error = [unavailable("Tasks", e)], None, unavailable("Ready", e)
    board_head, open_lines = board_section(project)
    return trimmed(head, tasks, ids, ready_error, board_head, open_lines, last_drive_lines(project))


def parser():
    p = argparse.ArgumentParser(prog="control.py")
    p.add_argument("project", metavar="PROJECT_DIR")
    sub = p.add_subparsers(dest="action", required=True)
    f = sub.add_parser("file")
    f.add_argument("kind", choices=sorted(intake.KINDS))
    f.add_argument("summary", nargs="*")
    d = sub.add_parser("drive")
    sub.add_parser("status")
    for s in (f, d):
        s.add_argument("--source", choices=intake.SOURCES, default="session")
    return p


def main(argv):
    p = parser()
    args = p.parse_args(argv)
    summary = " ".join(getattr(args, "summary", []))
    if args.action == "file" and not summary.split():
        p.error("the summary is empty")
    project = os.path.realpath(args.project)
    if not os.path.isfile(os.path.join(project, "TASK-GRAPH.md")):
        p.error(f"not a project dir: {args.project}")
    if args.action == "status":
        print(status(project))
        return 0
    try:
        if args.action == "file":
            code, reply = file_item(project, args.kind, summary, args.source)
        else:
            code, reply = drive(project, args.source)
    except Failed as e:
        print(f"control.py: {e}", file=sys.stderr)
        return 1
    print(reply)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

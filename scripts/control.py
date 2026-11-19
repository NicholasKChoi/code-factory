#!/usr/bin/env python3
"""The owner's remote actions on one project, shared by the Discord bot and session commands.

Usage:
  control.py <PROJECT_DIR> file <bug|chore|docs> <summary words...> [--source Discord|session]
  control.py <PROJECT_DIR> drive [--source Discord|session]

file appends a tagged bullet to the repo's BACKLOG.md and, when PROJECT.md sets
`driveOnAnswer: true`, also leaves a drive request. drive checks the manager lock, then leaves a
drive request. A request is a file in the per-user state dir, left for the question bot to start
drive-loop.sh --from-answer from. A bot serves a project when its bot.alive heartbeat there is
fresh and lists the resolved project dir. Neither action commits.

stdout is one reply of at most 1900 characters; stderr carries the reason for exits 1 and 2.
Exit codes:
  0  done: the item was filed, or the request was written and a running bot serves the project
  1  unexpected failure (lock.sh status failed, or a write raised OSError)
  2  usage or input error, or PROJECT_DIR has no TASK-GRAPH.md
  3  drive refused: an interactive manager holds the project; stdout is its holder summary
  4  the request was written but no running bot serves the project (for file, the item was filed)
  5  file duplicate: the same tag and text is already in BACKLOG.md; nothing written
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "bot"))
import intake  # noqa: E402

CAP = 1900


class Failed(Exception):
    def __init__(self, step, error):
        super().__init__(f"{step}: {error}")


def fit(head, text, tail=""):
    """The reply head + text + tail, with text cut to end in … so the reply fits CAP."""
    over = len(head) + len(text) + len(tail) + len("\n") - CAP  # print adds the newline
    if over > 0:
        text = text[:max(len(text) - over - 1, 0)] + "…"
    return head + text + tail


def holder_summary(lock):
    """A lock.sh status line in the format lock.sh prints after HELD."""
    return "%s manager (owner %s), mode %s, phase %r, updated %s" % (
        lock.get("kind"), lock.get("owner"), lock.get("mode"), lock.get("phase"), lock.get("updated"))


def lock_holder(project):
    done = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "lock.sh"), "status", project],
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed("lock.sh status", done.stderr.strip() or f"exit {done.returncode}")
    try:
        locks = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    except ValueError as e:
        raise Failed("lock.sh status", e)
    return locks[0] if locks else None


def write_request(project, source):
    path = intake.drive_request_path(project)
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


def waiting(project):
    """The exit-4 reply's fixed tail: how to get the waiting request started."""
    loop = f"bash {shlex.quote(os.path.join(PLUGIN, 'scripts', 'drive-loop.sh'))} {shlex.quote(project)}"
    board = os.path.join(project, "QUESTIONS.md")
    if not os.path.exists(board):
        return ("\nThe drive request waits: no question bot serves this project, and it has no "
                f"QUESTIONS.md for one. Run the drive from a normal shell:\n{loop}")
    bot = f"bash {shlex.quote(os.path.join(PLUGIN, 'scripts', 'question-bot.sh'))} start {shlex.quote(board)}"
    return ("\nThe drive request waits for the question bot, which is not serving this project. "
            f"Start it:\n{bot}\nor run the drive from a normal shell:\n{loop}")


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
    return 4, fit(head, text, waiting(project))


def drive(project, source):
    slug = os.path.basename(project)
    holder = lock_holder(project)
    if holder is not None and holder.get("kind") == "interactive":
        return 3, fit("", holder_summary(holder))
    write_request(project, source)
    if not served(project):
        return 4, fit(f"Drive requested for {slug}.", "", waiting(project))
    if holder is not None and holder.get("kind") == "drive":
        return 0, fit(f"A drive loop already runs for {slug}; it takes one more pass. Holder: ",
                      holder_summary(holder))
    return 0, fit(f"A drive for {slug} starts in about a minute.", "")


def parser():
    p = argparse.ArgumentParser(prog="control.py")
    p.add_argument("project", metavar="PROJECT_DIR")
    sub = p.add_subparsers(dest="action", required=True)
    f = sub.add_parser("file")
    f.add_argument("kind", choices=sorted(intake.KINDS))
    f.add_argument("summary", nargs="*")
    d = sub.add_parser("drive")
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

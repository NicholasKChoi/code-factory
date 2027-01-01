#!/usr/bin/env python3
"""Bookkeeping for a design session (/code-factory:design; pipelines/milestone.md, Design ahead): designing
the next milestone, beside the manager when one is in delivery, under the design-lane lock (lock.py --lane
design). Its record is <PROJECT_DIR>/design-ahead.json, {"id": "<milestone>", "step": "<stage>"}, the
design lane's counterpart of checkpoint.json `milestone`; only this script writes or deletes it.
Stdlib only. Callers run it as `python3 scripts/design-ahead.py`.

Milestone sections are the `## M<n>: <title>` headings of MILESTONES.md; a section's criteria are the
rows with a non-empty `id` cell of its first table whose header holds `id` and `status` (cells split
on unescaped `|`, scripts/mdtable.py). A milestone has tickets when a row of TASK-GRAPH.md or ARCHIVE.md
names it in its `milestone` cell.

  design-ahead.py start <PROJECT_DIR> [<id>]
    Which milestone to design, and from which step.
    The last planned milestone is checkpoint.json `milestone.id` when that record's step is `3 tickets`
    or `4 questions`; any other record with an id refuses (`<id> is at step <step>`: the manager runs
    it). With no record, it is the last section that has tickets or whose criteria are all done; an
    earlier one with a criterion still open (often one a human closes) does not count. The target is
    the section right after it, else M<n+1> for M<n>; with none planned, the first section.
    Refuses when MILESTONES.md has no section, when <id> is given and is not the target, when
    design-ahead.json names another milestone, or when the target has tickets. A record at `3 tickets`
    is the target whatever tickets it has: some are still to be written or answered.
    Prints `milestone: <target>` then `step: <step>`, exit 0: the step design-ahead.json records for
    the target, else `0 criteria`. A refusal prints `refused: <reason>`, exit 3.
  design-ahead.py record <PROJECT_DIR> <id> <step>
    Writes design-ahead.json for <id> at <step>: `0 criteria`, `1 design`, `1b design approval`, or
    `2 plan` (the design is approved and its tickets can be planned), or `3 tickets` (the plan is
    approved: run-pass.py --milestone writes its tickets). Prints nothing, exit 0.
    Refuses (exit 3, `refused: ...`) when the file names another milestone; for a step up to the first
    `2 plan`, when a backlog item has no decision for <id>: brief.py check's `undecided:` lines come
    first (an item filed after the design was approved waits for the next milestone); for `3 tickets`, when planfile.py
    finds a problem or an open question in the plan: its lines come first.
  design-ahead.py adopt <PROJECT_DIR> <id>
    Run by the manager when it starts milestone <id> with no checkpoint.json `milestone` record.
    With no design-ahead.json, or one naming another milestone: prints `step: 0 criteria` and changes
    nothing. While a design-lane lock on the project is live (`lock.py status --lane design`): prints
    `held <its mode> phase <its phase>`, exit 3, and changes nothing. Otherwise sets checkpoint.json
    `milestone` to {"id": <id>, "step": <recorded step>, "waiting": []}, keeping every other key,
    deletes design-ahead.json, and prints `step: <recorded step>`.
  design-ahead.py finish <PROJECT_DIR> <id>
    Deletes design-ahead.json once every ticket of <id> is written (run-pass.py). Prints nothing, exit 0;
    refuses when it names another milestone.
  design-ahead.py commit <PROJECT_DIR> <message>
    Commits in the state repo only the design lane's files, so a commit never takes the manager's
    other files: design-ahead.json (its removal too), design/<id>.md, design/<id>-backlog.md,
    design/<id>-answers.md, plans/<id>-*.md, and MILESTONES.md, <id> from design-ahead.json.
    Another session's git call holding the index lock is waited out: each git step is retried while it
    fails naming `index.lock`, up to 20 tries 0.5 s apart. Prints
    `committed <sha>`, or `nothing to commit` when those files have no change. Pushes nothing.
Exit 1: a state file that cannot be read (checkpoint.json or design-ahead.json that is not a JSON
object, a malformed table row, a failed lock.py status or git call), the reason on stderr; for
commit, also no design-ahead.json. Exit 2: usage (an unknown subcommand, a wrong argument count, a
<PROJECT_DIR> that is not a directory, an unknown step).
"""
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import brief  # noqa: E402
import mdtable  # noqa: E402
import planfile  # noqa: E402
import plugin  # noqa: E402
USAGE = ("usage: design-ahead.py start <PROJECT_DIR> [<id>] | record <PROJECT_DIR> <id> <step> | "
         "adopt <PROJECT_DIR> <id> | finish <PROJECT_DIR> <id> | commit <PROJECT_DIR> <message>")
LANE_STEPS = ("0 criteria", "1 design", "1b design approval", "2 plan", "3 tickets")
DELIVERY_STEPS = ("3 tickets", "4 questions")
RECORD = "design-ahead.json"


class Failure(Exception):
    """Exit 1, the message on stderr."""


class Refused(Exception):
    """Exit 3, `refused: <message>` on stdout."""


def read(project, name):
    try:
        with open(os.path.join(project, name)) as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except OSError as e:
        raise Failure("cannot read %s: %s" % (name, e))


def load_json(project, name):
    text = read(project, name)
    if not text.strip():
        return {}
    try:
        data = json.loads(text)
    except ValueError as e:
        raise Failure("%s is not JSON: %s" % (name, e))
    if not isinstance(data, dict):
        raise Failure("%s is not a JSON object" % name)
    return data


def write_json(project, name, data):
    path = os.path.join(project, name)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def sections(project):
    """[(id, every criterion done)] of MILESTONES.md, in file order."""
    try:
        return [(m.id, bool(m.rows) and all(r.get("status") == "done" for r in m.rows))
                for m in brief.milestones(project)]
    except (ValueError, OSError) as e:
        raise Failure(str(e))


def with_tickets(project):
    try:
        return {r["milestone"] for name in ("TASK-GRAPH.md", "ARCHIVE.md")
                for r in mdtable.rows(read(project, name), {"milestone"}, where=name)}
    except mdtable.TableError as e:
        raise Failure(str(e))


def lane_record(project):
    rec = load_json(project, RECORD)
    return (rec.get("id"), rec.get("step")) if rec.get("id") else (None, None)


def start(project, wanted):
    record = load_json(project, "checkpoint.json").get("milestone")
    ids = sections(project)
    if not ids:
        raise Refused("the project has no milestone yet: the manager sets up the first one (manage next)")
    planned = with_tickets(project)
    rid, rstep = lane_record(project)
    if rstep == LANE_STEPS[-1] and wanted in (None, rid):
        print("milestone: %s\nstep: %s" % (rid, rstep))
        return
    if isinstance(record, dict) and record.get("id"):
        if record.get("step") not in DELIVERY_STEPS:
            raise Refused("%s is at step %s: the manager runs it (manage milestone %s)"
                          % (record["id"], record.get("step"), record["id"]))
        last = record["id"]
    else:
        last = next((sid for sid, done in reversed(ids) if done or sid in planned), None)
    order = [None] + [sid for sid, _ in ids]
    if last in order[:-1]:
        target = order[order.index(last) + 1]
    elif last[1:].isdigit():
        target = "M%d" % (int(last[1:]) + 1)
    else:
        raise Refused("cannot name the milestone after %s" % last)
    if wanted and wanted != target:
        raise Refused("the next milestone to design is %s, not %s" % (target, wanted))
    if rid and rid != target:
        raise Refused("%s records design ahead of %s, not %s" % (RECORD, rid, target))
    if target in planned:
        raise Refused("%s already has tickets" % target)
    print("milestone: %s\nstep: %s" % (target, rstep if rid == target and rstep in LANE_STEPS
                                       else LANE_STEPS[0]))


def record(project, mid, step):
    if step not in LANE_STEPS:
        print("design-ahead.py: unknown step %r (one of: %s)" % (step, ", ".join(LANE_STEPS)),
              file=sys.stderr)
        sys.exit(2)
    rid, at = lane_record(project)
    if rid and rid != mid:
        raise Refused("%s records design ahead of %s, not %s" % (RECORD, rid, mid))
    if step == LANE_STEPS[-1]:
        try:
            left = planfile.problems(project, mid) + planfile.questions(project, mid)
        except (ValueError, OSError) as e:
            raise Failure(str(e))
        if left:
            print("\n".join("plan: " + line for line in left))
            raise Refused("the plan is not ready to become tickets")
    elif step != LANE_STEPS[0] and at not in LANE_STEPS[-2:]:
        try:
            undecided = brief.problems(project, mid)
        except (ValueError, OSError) as e:
            raise Failure(str(e))
        if undecided:
            print("\n".join("undecided: " + line for line in undecided))
            raise Refused("%d backlog items need a decision in design/%s-backlog.md" % (len(undecided), mid))
    write_json(project, RECORD, {"id": mid, "step": step})


def lane_holder(project):
    try:
        cmd = plugin.script_cmd("lock", "status", "--lane", "design", project)
    except FileNotFoundError as e:
        raise Failure("lock.py status failed: no script named %s" % e)
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure("lock.py status failed: %s" % (done.stderr.strip() or done.returncode))
    try:
        locks = [json.loads(line) for line in done.stdout.splitlines() if line.strip()]
    except ValueError as e:
        raise Failure("lock.py status printed unreadable output: %s" % e)
    return locks[0] if locks else None


def adopt(project, mid):
    rid, rstep = lane_record(project)
    if rid != mid or rstep not in LANE_STEPS:
        print("step: %s" % LANE_STEPS[0])
        return
    holder = lane_holder(project)
    if holder:
        print("held %s phase %s" % (holder.get("mode"), holder.get("phase")))
        sys.exit(3)
    checkpoint = load_json(project, "checkpoint.json")
    checkpoint["milestone"] = {"id": mid, "step": rstep, "waiting": []}
    write_json(project, "checkpoint.json", checkpoint)
    os.remove(os.path.join(project, RECORD))
    print("step: %s" % rstep)


def finish(project, mid):
    rid, _ = lane_record(project)
    if rid != mid:
        raise Refused("%s records %s, not %s" % (RECORD, rid, mid))
    os.remove(os.path.join(project, RECORD))


def git(project, *args):
    """stdout of git in the state repo; retries while another git call holds the index lock."""
    for attempt in range(20):
        done = subprocess.run(["git", "-C", project, *args], capture_output=True, text=True)
        if done.returncode == 0:
            return done.stdout
        if "index.lock" not in done.stderr or attempt == 19:
            raise Failure("git %s failed: %s" % (args[0], (done.stderr or done.stdout).strip()))
        time.sleep(0.5)


def commit(project, message):
    rid, _ = lane_record(project)
    if not rid:
        raise Failure("no %s: nothing of the design lane to commit" % RECORD)
    names = [RECORD, os.path.join("design", "%s.md" % rid),
             os.path.join("design", "%s-backlog.md" % rid), os.path.join("design", "%s-answers.md" % rid), "MILESTONES.md"]
    names += [os.path.relpath(p, project) for p in glob.glob(os.path.join(project, "plans", "%s-*.md" % rid))]
    tracked = set(git(project, "ls-files", "--", *names).splitlines())
    present = [n for n in names if os.path.exists(os.path.join(project, n))]
    gone = [n for n in names if n in tracked and n not in present]
    if present:
        git(project, "add", "--", *present)
    if gone:
        git(project, "rm", "-q", "--cached", "--", *gone)
    paths = present + gone
    if not paths or not git(project, "diff", "--cached", "--name-only", "HEAD", "--", *paths).strip():
        print("nothing to commit")
        return
    git(project, "commit", "-q", "-m", message, "--only", "--", *paths)
    print("committed %s" % git(project, "rev-parse", "HEAD").strip())


def main(argv):
    counts = {"start": (2, 3), "record": (4,), "adopt": (3,), "finish": (3,), "commit": (3,)}
    if not argv or argv[0] not in counts or len(argv) not in counts[argv[0]]:
        print(USAGE, file=sys.stderr)
        return 2
    sub, project, rest = argv[0], argv[1], argv[2:]
    if not os.path.isdir(project):
        print("design-ahead.py: no project dir: %s" % project, file=sys.stderr)
        return 2
    try:
        if sub == "start":
            start(project, rest[0] if rest else None)
        elif sub == "record":
            record(project, rest[0], rest[1])
        elif sub == "adopt":
            adopt(project, rest[0])
        elif sub == "finish":
            finish(project, rest[0])
        else:
            commit(project, rest[0])
    except Refused as e:
        print("refused: %s" % e)
        return 3
    except Failure as e:
        print("design-ahead.py: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

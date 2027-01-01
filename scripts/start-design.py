#!/usr/bin/env python3
"""Starts and saves a milestone design session: the bookkeeping of /code-factory:design. Stdlib only.

Usage: start-design.py start [<slug>] [<milestone>]          run inside the code repo
       start-design.py save <PROJECT_DIR> <milestone> <step>

start, stopping at the first that fails:
  1. As start-pass.py steps 1 to 3: finds or fetches the state, checks its version, picks the project.
  2. Pulls the state another machine pushed. Not when a manager or another design session runs here:
     they share this state dir.
  3. `design-ahead.py start` names the milestone and the step to resume at.
  4. Takes the design-lane lock (lock.py --lane design), so one design session runs per project; a manager
     or a pass on another machine can go on beside it.
  5. Adds a row to design/<milestone>-backlog.md for each backlog item that has none (brief.py).
  Prints `project: <PROJECT_DIR>`, `milestone: <id>`, `step: <step>`, `decisions: <file>`, then the brief for
  that step (brief.py show). From `2 plan` on the design is approved: no lock, no row, no brief, but `plan: <file>`
  once there is one.
save: records the step (design-ahead.py record, which refuses to leave `0 criteria` while a backlog item has
  no decision), commits the session's own files (design-ahead.py commit), and pushes the state branch when
  REPO.md pushState is true. A push refused because origin moved is retried once after a rebase, unless a
  manager runs here or other files are changed. From `2 plan` on it also gives up the lock, `3 tickets` even when refused.
  Prints `saved: <step>`, then `pushed`, `not shared: pushState is off`, or `not pushed: <why>` (still exit 0: the commit is
  here, and the next save pushes it too).

Exits: 0; 2 usage; 3 with one `stopped: <why>` line, after any `undecided:` or `plan:` lines.
"""
import importlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import brief  # noqa: E402
import link  # noqa: E402
import planfile  # noqa: E402
import plugin  # noqa: E402
import statesync  # noqa: E402

start_pass = importlib.import_module("start-pass")
Stopped, call = start_pass.Stopped, start_pass.call
USAGE = "usage: start-design.py start [<slug>] [<milestone>] | save <PROJECT_DIR> <milestone> <step>"
DONE = (planfile.PLAN, planfile.TICKETS)


def locked_here(project):
    """Whether any session on this machine holds the project's manager or design-lane lock."""
    held = [json.loads(line) for line in call("lock", "status").splitlines()]
    return any(os.path.realpath(h["project"]) == os.path.realpath(project) for h in held)


def manager_here(project):
    return bool(call("lock", "status", project).strip())


def refusable(name, *args):
    """stdout of a script whose exit 3 is an answer for the user."""
    p = subprocess.run(plugin.script_cmd(name, *args), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode == 3:
        *lines, last = p.stdout.strip().splitlines() or ["%s refused" % name]
        for line in lines:
            print(line)
        raise Stopped(last)
    if p.returncode:
        raise Stopped("%s: %s" % (name, p.stderr.strip() or "exit %d" % p.returncode))
    return p.stdout


def take_lane(project, mid):
    refusable("lock", "acquire", "--lane", "design", project, "design-ahead %s" % mid)


def start(slug, wanted):
    factory = start_pass.factory_dir()
    start_pass.check_version(factory)
    project = start_pass.project_dir(factory, slug)
    print("state: %s" % ("in use here, not pulled" if locked_here(project) else statesync.pull(factory)))
    said = refusable("design-ahead", "start", project, *([wanted] if wanted else []))
    mid, step = (line.split(": ", 1)[1] for line in said.splitlines())
    if step not in DONE:
        take_lane(project, mid)
        brief.sync(project, mid)
    print("project: %s\nmilestone: %s\nstep: %s" % (project, mid, step))
    if step in DONE and planfile.find(project, mid):
        print("plan: %s" % planfile.find(project, mid))
    if step not in DONE:
        print("decisions: %s\n\n%s" % (brief.decisions_path(project, mid), brief.show(project, mid, step)))


def push(factory, project):
    if link.read_repo_md(factory, ("pushState",)).get("pushState") != "true":
        return "not shared: pushState is off"
    branch = statesync.git(factory, "symbolic-ref", "--short", "HEAD")[1]
    for attempt in (1, 2):
        p = subprocess.run(plugin.script_cmd("push", factory, "-q", "HEAD"), capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
        if p.returncode == 0:
            return "pushed"
        why = (p.stderr.strip().splitlines() or ["exit %d" % p.returncode])[0]
        if attempt == 2 or p.returncode != 1:
            break
        if manager_here(project) or statesync.git(factory, "status", "--porcelain", "--untracked-files=no")[1]:
            return "not pushed: origin has newer state, and other work here is in progress"
        statesync.git(factory, "fetch", "-q", "origin", "refs/heads/" + branch, network=True)
        if statesync.git(factory, "rebase", "-q", "FETCH_HEAD", ok=(0, 1, 128))[0]:
            statesync.git(factory, "rebase", "--abort", ok=(0, 1, 128))
            return "not pushed: another machine changed the same lines"
    return "not pushed: %s" % why


def save(project, mid, step):
    take_lane(project, mid)
    try:
        refusable("design-ahead", "record", project, mid, step)
    except Stopped:
        if step == planfile.TICKETS:
            call("lock", "release", "--lane", "design", project)
        raise
    refusable("design-ahead", "commit", project, "code-factory: design %s: %s" % (mid, step))
    print("saved: %s" % step)
    try:
        print(push(brief.factory_of(project), project))
    except (statesync.Stop, link.Exit) as e:
        print("not pushed: %s" % e)
    if step in DONE:
        call("lock", "release", "--lane", "design", project)


def main(argv):
    if argv[:1] == ["start"] and len(argv) <= 3 and all(argv):
        run, args = start, (argv[1:] + [None, None])[:2]
    elif argv[:1] == ["save"] and len(argv) == 4 and os.path.isdir(argv[1]):
        run, args = save, argv[1:]
    else:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        run(*args)
    except (Stopped, statesync.Stop, link.Exit, ValueError, OSError) as e:
        print("stopped: %s" % e)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

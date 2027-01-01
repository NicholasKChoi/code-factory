#!/usr/bin/env python3
"""Gets a project's state ready, then runs one run-pass.py pass on it: the whole of /code-factory:pass,
with a new item the whole of /code-factory:plan, and with a milestone the planning steps of
/code-factory:design. Stdlib only.

Usage: start-pass.py [<slug>] [--dry-run]     run inside the code repo; <slug> optional with one project
       start-pass.py [<slug>] --new <bug|chore|docs> (--issue <n> | --item <text>)
       start-pass.py [<slug>] --milestone <id>

In order, stopping at the first that fails:
  1. FACTORY_DIR is what locate.py prints. With no REPO.md there, `statesync.py clone` fetches it.
  2. state-version.py: a pending `required` migration stops; `optional` ones print
     `note: run /code-factory:upgrade (<n> optional)`.
  3. The project: <slug>, or the only directory under projects/.
  4. A live lock of the project (lock.py status) stops: state is not pulled under a running manager.
  5. statesync.pull: the state another machine pushed. It does nothing when pushState is not true.
     --dry-run skips it.
  6. --new: adds the tagged item to BACKLOG.md, from the text or as `GitHub issue #<n>: <title>`, and
     runs only the ticket steps (run-pass.py --tickets), which write and check the tickets of every
     tagged item and build nothing. An item already there under a bug, chore, or docs tag is not added
     again. An issue stops when it is closed or a pull request, when an open ticket, a board question, or
     any other backlog item covers it (backlog.py match), or when its author has no write access to the
     repo: its text would reach an agent that runs commands.
     --milestone: planfile.step says whether the plan or the tickets are next, or why neither; that
     step is all that runs (run-pass.py --milestone).
  7. run-pass.py <PROJECT_DIR>, with this script's stdout and stderr. In a Claude Code cloud session
     (CLAUDE_CODE_REMOTE=true) it gets `--permission-mode auto`: nobody can approve an agent's calls
     there, and no allow rules are set up. Anywhere else the owner's allow rules decide (allow.py).
  8. --milestone: prints `plan: <file>`, then a `question: <text>` line for each open question of the plan, or,
     once it is approved, `ticket: <outline> <id> <status> <title>` or `unwritten: <outline> <title>` for each outline and
     `question: <id> <text>` for each open question of its tickets.

Exits: run-pass.py's own (0 ok, 10 needs-manager, 1 error); 2 usage; 3 stopped in steps 1 to 6, with
one `stopped: <why>` line on stdout and no pass run.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for path in (HERE, os.path.join(os.path.dirname(HERE), "bot")):
    if path not in sys.path:
        sys.path.insert(0, path)
import backlog  # noqa: E402
import ghapi  # noqa: E402
import intake  # noqa: E402
import link  # noqa: E402
import newticket  # noqa: E402
import planfile  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402
import statesync  # noqa: E402

WRITERS = ("OWNER", "MEMBER", "COLLABORATOR")


class Stopped(Exception):
    pass


def call(name, *args, ok=(0,)):
    p = subprocess.run(plugin.script_cmd(name, *args), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode not in ok:
        said = (p.stderr.strip() or p.stdout.strip() or "exit %d" % p.returncode).splitlines()[-1]
        raise Stopped("%s: %s" % (name, said))
    return p.stdout


def factory_dir():
    factory = call("locate").strip()
    if not os.path.isfile(os.path.join(factory, "REPO.md")):
        print(call("statesync", "clone", factory).strip())
    return factory


def check_version(factory):
    kinds = [line.rsplit(" ", 1)[1] for line in call("state-version", factory, ok=(0, 1)).splitlines()[1:]]
    if "required" in kinds:
        raise Stopped("the saved state is older than the plugin; run /code-factory:upgrade")
    if kinds:
        print("note: run /code-factory:upgrade (%d optional)" % len(kinds))


def project_dir(factory, slug):
    root = os.path.join(factory, "projects")
    slugs = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))) if os.path.isdir(root) else []
    if slug is None and len(slugs) == 1:
        slug = slugs[0]
    if slug not in slugs:
        raise Stopped("%s; projects: %s" % ("name a project" if slug is None else "no project %s" % slug,
                                            ", ".join(slugs) or "none"))
    return os.path.join(root, slug)


def check_free(project):
    for line in call("lock", "status").splitlines():
        held = json.loads(line)
        if os.path.realpath(held["project"]) == os.path.realpath(project):
            raise Stopped("a manager is running this project (mode %s, %s)" % (held.get("mode"), held.get("phase")))


def issue_text(factory, project, n):
    """The backlog text for issue n, or None when a tagged item for it is waiting already."""
    found = backlog.match(project, "#%d" % n).split()
    if found[:2] == ["match", "backlog"]:
        with open(os.path.join(factory, "BACKLOG.md"), encoding="utf-8") as f:
            line = f.read().splitlines()[int(found[2]) - 1]
        if backlog.tag(line) in newticket.TYPES:
            return None
        raise Stopped("the backlog already holds #%d as: %s" % (n, line[:200]))
    if found != ["file"]:
        raise Stopped("#%d is already covered by %s" % (n, " ".join(found[1:])))
    repo = link.read_repo_md(factory, ("host", "repo"))
    issue = ghapi.get("%s/%s" % (repo.get("host"), repo.get("repo")), "issues/%d" % n)
    if "pull_request" in issue or issue.get("state") != "open":
        raise Stopped("#%d is not an open issue" % n)
    if issue.get("author_association") not in WRITERS:
        raise Stopped("#%d was opened by someone without write access; read it and describe the work yourself" % n)
    return "GitHub issue #%d: %s" % (n, issue["title"])


def add_item(factory, project, args):
    text = args.item if args.issue is None else issue_text(factory, project, args.issue)
    line = text and intake.add(project, args.new, text, source="session")
    print("item: %s" % (line.rstrip("\n") if line else "already in the backlog"))


def report_plan(project, mid, step):
    print("plan: %s" % (planfile.find(project, mid) or "none"))
    if step == planfile.PLAN:
        for q in planfile.questions(project, mid):
            print("question: %s" % q)
        return
    rows, ids, asked = {r["id"]: r for r in state.graph(project)[1]}, planfile.tickets(project, mid), []
    for o in planfile.outlines(project, mid):
        row = rows.get(ids.get(o["key"]))
        if not row:
            print("unwritten: %s %s" % (o["key"], o["title"]))
            continue
        print("ticket: %s %s %s %s" % (o["key"], row["id"], row["status"], row["title"]))
        with open(os.path.join(project, row["ticket"]), encoding="utf-8") as f:
            asked += ["question: %s %s" % (row["id"], q) for q in newticket.questions(f.read())]
    print("\n".join(asked), end="\n" if asked else "")


def parse(argv):
    p = argparse.ArgumentParser(prog="start-pass.py", allow_abbrev=False)
    p.add_argument("slug", nargs="?")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--new", choices=("bug", "chore", "docs"))
    p.add_argument("--milestone")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--issue", type=int)
    source.add_argument("--item")
    args = p.parse_args(argv)
    if bool(args.new) != (args.issue is not None or bool((args.item or "").strip())):
        p.error("--new goes with --issue or --item")
    if args.new and args.dry_run:
        p.error("--dry-run adds no item")
    if args.milestone and (args.new or args.dry_run):
        p.error("--milestone goes alone")
    return args


def main(argv):
    args = parse(argv)
    dry = args.dry_run
    try:
        factory = factory_dir()
        check_version(factory)
        project = project_dir(factory, args.slug)
        check_free(project)
        if not dry:
            print("state: %s" % statesync.pull(factory))
        if args.new:
            add_item(factory, project, args)
        step = planfile.step(project, args.milestone) if args.milestone else None
    except (Stopped, statesync.Stop, ghapi.GhError, link.Exit, ValueError, OSError) as e:
        print("stopped: %s" % e)
        return 3
    print("project: %s" % project, flush=True)
    auto = ["--permission-mode", "auto"] if os.environ.get("CLAUDE_CODE_REMOTE") == "true" else []
    flags = (["--dry-run"] if dry else []) + (["--tickets"] if args.new else [])
    flags += ["--milestone", args.milestone] if args.milestone else []
    code = subprocess.run(plugin.script_cmd("run-pass", project, *auto, *flags)).returncode
    if args.milestone:
        report_plan(project, args.milestone, step)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

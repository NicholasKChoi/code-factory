#!/usr/bin/env python3
"""Plans a manager pass's auto-upgrade: which pending migrations may run with no owner present, and
whether another project's manager on the same code repo holds a live lock. Runs no migration.
Usage: upgrade-plan.py <FACTORY_DIR> <PROJECT_DIR>
Pending migrations, their order, and their kinds come from state-version.py on <FACTORY_DIR>.
Prints one line per migration that may run, in order, as state-version.py does
(`<file> required|optional`), up to the first whose first five lines contain `unattended: no`; that
one is printed as `stop <file>` and nothing after it is. A missing `unattended:` line counts as yes.
The `current`/`target` line is not printed.
Repo guard, checked before any migration is listed: a live lock (lock.py status) whose `repo` equals
<PROJECT_DIR>'s code repo (code-repo.py, as lock.py acquire resolves it) and whose `project` is not
<PROJECT_DIR>'s realpath, or that is a design-lane lock (`"lane"` set; lock.py --lane) of any
project, <PROJECT_DIR>'s included, since a design-ahead session writes state too. Each such holder is printed as `held <project> mode <mode> phase <phase>`.
Exit 0: the plan (nothing printed when nothing is pending; the guard is then not checked).
Exit 2: usage error, no REPO.md in <FACTORY_DIR>, a failed state-version.py, code-repo.py, or
        lock.py status, a lock.py status line that is not a JSON object, or a listed migration that
        cannot be read (a check guarding a destructive step fails closed); a message on stderr and
        no migration listed.
Exit 4: the repo guard tripped; the holders are printed and no migration is listed.
"""
import json
import os
import subprocess
import sys

from plugin import script_cmd

NAME = "upgrade-plan.py"


def run(name, *args):
    """The callee's exit code and its stdout without trailing newlines; its stderr stays attached.
    A callee file that cannot be found gives 2, the code `python3 <missing file>` gives."""
    try:
        done = subprocess.run(script_cmd(name, *args), stdout=subprocess.PIPE, text=True,
                              errors="surrogateescape")
    except FileNotFoundError:
        return 2, ""
    code = 128 - done.returncode if done.returncode < 0 else done.returncode
    return code, done.stdout.rstrip("\n")


def fail(message):
    print(f"{NAME}: {message}", file=sys.stderr)
    sys.exit(2)


def guard(repo, project, locks):
    """Prints each holder that blocks an upgrade; True when there is one."""
    held = False
    for line in locks.splitlines():
        try:
            lock = json.loads(line)
        except ValueError:
            lock = None
        if not isinstance(lock, dict):
            fail(f"unreadable lock.py status line: {line}")
        if lock.get("repo") == repo and (lock.get("project") != project or lock.get("lane")):
            print("held %s mode %s phase %s" % (lock.get("project"), lock.get("mode"), lock.get("phase")))
            held = True
    return held


def unattended_no(path):
    try:
        with open(path, "rb") as f:
            head = f.read().split(b"\n")[:5]
    except OSError as e:
        fail(f"cannot read migration {path}: {e.strerror}")
    return "unattended: no" in b"\n".join(head).decode("utf-8", "replace")


def main(argv):
    if len(argv) != 3:
        print(f"usage: {NAME} <FACTORY_DIR> <PROJECT_DIR>", file=sys.stderr)
        return 2
    factory, project = argv[1], argv[2]
    code, versions = run("state-version", factory)
    if code == 0:
        return 0
    if code != 1:
        fail(f"state-version.py exited {code}: {versions}")
    code, repo = run("code-repo", project)
    if code != 0:
        fail(f"cannot resolve the code repo of {project}")
    code, locks = run("lock", "status")
    if code != 0:
        fail("lock.py status failed; the repo guard cannot be checked")
    if guard(repo, os.path.realpath(project), locks):
        return 4
    plan = []
    for line in versions.split("\n"):
        if line.startswith("current "):
            continue
        path = line.rsplit(" ", 1)[0]
        if unattended_no(path):
            plan.append(f"stop {path}")
            break
        plan.append(line)
    for line in plan:
        print(line)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="surrogateescape")
    sys.exit(main(sys.argv))

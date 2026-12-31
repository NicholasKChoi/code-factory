#!/usr/bin/env python3
"""Gets a project's state ready, then runs one run-pass.py pass on it: the whole of /code-factory:pass.
Stdlib only.

Usage: start-pass.py [<slug>] [--dry-run]     run inside the code repo; <slug> optional with one project

In order, stopping at the first that fails:
  1. FACTORY_DIR is what locate.py prints. With no REPO.md there, `statesync.py clone` fetches it.
  2. state-version.py: a pending `required` migration stops; `optional` ones print
     `note: run /code-factory:upgrade (<n> optional)`.
  3. The project: <slug>, or the only directory under projects/.
  4. A live lock of the project (lock.py status) stops: state is not pulled under a running manager.
  5. statesync.pull: the state another machine pushed. It does nothing when pushState is not true.
     --dry-run skips it.
  6. run-pass.py <PROJECT_DIR>, with this script's stdout and stderr. In a Claude Code cloud session
     (CLAUDE_CODE_REMOTE=true) it gets `--permission-mode auto`: nobody can approve an agent's calls
     there, and no allow rules are set up. Anywhere else the owner's allow rules decide (allow.py).

Exits: run-pass.py's own (0 ok, 10 needs-manager, 1 error); 2 usage; 3 stopped in steps 1 to 5, with
one `stopped: <why>` line on stdout and no pass run.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402
import statesync  # noqa: E402

USAGE = "usage: start-pass.py [<slug>] [--dry-run]"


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


def main(argv):
    dry = "--dry-run" in argv
    names = [a for a in argv if a != "--dry-run"]
    if len(names) > 1 or any(a.startswith("-") for a in names):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        factory = factory_dir()
        check_version(factory)
        project = project_dir(factory, names[0] if names else None)
        check_free(project)
        if not dry:
            print("state: %s" % statesync.pull(factory))
    except Stopped as e:
        print("stopped: %s" % e)
        return 3
    except statesync.Stop as e:
        print("stopped: %s" % e)
        return 3
    print("project: %s" % project, flush=True)
    auto = ["--permission-mode", "auto"] if os.environ.get("CLAUDE_CODE_REMOTE") == "true" else []
    return subprocess.run(plugin.script_cmd("run-pass", project, *auto, *(["--dry-run"] if dry else []))).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

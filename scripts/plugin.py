#!/usr/bin/env python3
"""Resolves a plugin script's base name to the argv that runs it, whichever of `.py` or `.sh` exists.

Stdlib only. Python callers import it; the hook runs its command form.

Contract:
  RENAMES = {"run": "run-command"}
    Base names whose `.py` has another name (`run.py` would shadow bot/run.py).
  script_cmd(name, *args) -> [str]
    `name` is a base name without an extension. The scripts dir is this file's directory taken with
    os.path.abspath (never resolved through symlinks, so a path under a symlinked plugin root stays the
    one allow rules name). Checked at each call:
      scripts/<RENAMES.get(name, name)>.py is a file  -> [sys.executable, <abs .py>, *args]
      else scripts/<name>.sh is a file                -> ["bash", <abs .sh>, *args]
      neither                                         -> raises FileNotFoundError(name)
    A symlink to a file counts as a file; a directory does not.
  printed(name) -> str
    `bash <abs .sh>` or `python3 <abs .py>`, the shell-quoted path of script_cmd(name) with no
    arguments, for a command line a prompt prints.
  lock_lost(project) -> str
    Runs `lock.py recheck <project>`: "" when it exits 0, else one line saying why the caller must not
    merge or push (`the manager lock is lost: ...` or lock.py's error).

Command form:
  python3 plugin.py exec <name> [args...]
    Resolves script_cmd(name, *args) at that run and replaces this process with it (os.execvp: the
    callee keeps the pid, and its stdout, stderr, and exit code are the caller's).
    Exit: the callee's own; 127 with one stderr line naming <name> when neither file exists; 2 with a
    usage line on stderr when the subcommand is not `exec` or <name> is missing.
"""
import os
import shlex
import subprocess
import sys

RENAMES = {"run": "run-command"}

_USAGE = "usage: plugin.py exec <name> [args...]"


def _scripts_dir():
    return os.path.dirname(os.path.abspath(__file__))


def script_cmd(name, *args):
    here = _scripts_dir()
    py = os.path.join(here, RENAMES.get(name, name) + ".py")
    if os.path.isfile(py):
        return [sys.executable, py, *args]
    sh = os.path.join(here, name + ".sh")
    if os.path.isfile(sh):
        return ["bash", sh, *args]
    raise FileNotFoundError(name)


def printed(name):
    cmd = script_cmd(name)
    return "%s %s" % ("bash" if cmd[0] == "bash" else "python3", shlex.quote(cmd[1]))


def lock_lost(project):
    try:
        done = subprocess.run(script_cmd("lock", "recheck", project), capture_output=True, text=True,
                              stdin=subprocess.DEVNULL)
    except OSError as e:
        return "lock.py recheck did not run: %s" % e
    if done.returncode == 0:
        return ""
    if done.returncode == 3:
        return "the manager lock is lost: " + done.stdout.strip()
    return (done.stderr.strip().splitlines() or ["lock.py recheck exited %d" % done.returncode])[-1]


def _main(argv):
    if len(argv) < 2 or argv[0] != "exec" or not argv[1]:
        print(_USAGE, file=sys.stderr)
        return 2
    try:
        cmd = script_cmd(argv[1], *argv[2:])
    except FileNotFoundError:
        print("plugin.py: no script named %s" % argv[1], file=sys.stderr)
        return 127
    os.execvp(cmd[0], cmd)


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))

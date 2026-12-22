#!/usr/bin/env python3
# required: yes
# unattended: yes
# Adds the `python3 <scripts>/<name>.py` allow rules beside the `bash <scripts>/<name>.sh` ones, so a
# script ported to Python is not denied in a repo set up before the port.
# Usage: python3 020-python-allow-rules.py <state-dir>
# <scripts> is this plugin's scripts dir: this file's parent's parent plus /scripts, taken with
# os.path.abspath (symlinks kept), as allow.py names it in its rules.
# Settings files: each of <code repo>/.claude/settings.local.json and $HOME/.claude/settings.json that
# is present and holds a permissions.allow rule starting `Bash(bash <scripts>/` or
# `Bash(python3 <scripts>/`, or that cannot be read as settings (not valid JSON, or a top level or
# `permissions` that is not an object, or a `permissions.allow` that is not an array; an empty file
# is `{}`); the repo file when neither is selected. Flags per file, from that file's own rules only:
# --with-run for run (run.sh or run-command.py) or serve start, --with-prs for pr, push, rebase or
# rebases, --with-merge for merge, in either interpreter form; --user for the user file. A file that
# cannot be read as settings gets no group flag.
# Steps, in order:
#   1. resolve the code repo with code-repo <state-dir>;
#   2. plan: run allow <flags> --print <code repo> per selected file; a file is pending when it cannot
#      be read as settings or lacks a printed rule; no pending file: exit 0;
#   3. check, before any write, that each pending file is writable: no path component above it is a
#      non-directory, the file (when present) and its nearest existing directory pass os.access W_OK;
#   4. run allow <flags> <code repo> on each pending file: those that cannot be read as settings
#      first, then the rest, the repo file before the user file.
# Stdout: nothing, except one `normal-shell: python3 '<scripts>/allow.py' <flags> '<code repo>'`
# line (a shell command, paths shell-quoted) per file left for the owner to run from a normal shell.
# Exit 0: every selected file holds every rule. Exit 2: usage. Exit 1: code-repo or allow is missing
# (one stderr line naming it). Exit 3: a pending file is not writable (nothing written; one line per
# such file), or an allow write on a readable file failed (its stderr passed through; one line for
# that file and each later one; earlier files stay written). Any other failure of code-repo, of a
# --print run, or of an allow run on a file that cannot be read as settings: its stderr and exit code,
# and no later file is run.
import json
import os
import shlex
import subprocess
import sys

ME = "020-python-allow-rules.py"
TIMEOUT = 60
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
import plugin  # noqa: E402

GROUPS = (
    ("--with-run", {"run", "serve start"}),
    ("--with-prs", {"pr", "push", "rebase", "rebases"}),
    ("--with-merge", {"merge"}),
)
UNREADABLE = None


class Exit(Exception):
    def __init__(self, code, message=""):
        super().__init__(message)
        self.code = code
        self.message = message


def call(name, *args):
    try:
        cmd = plugin.script_cmd(name, *args)
    except FileNotFoundError:
        raise Exit(1, f"{ME}: no {name} script in {SCRIPTS}")
    return subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)


def passed(done):
    if done.returncode != 0:
        raise Exit(done.returncode, done.stderr.rstrip("\n"))
    return done.stdout


def read_rules(path):
    """The file's string rules, [] when absent, or UNREADABLE when it cannot be read as settings."""
    if not os.path.isfile(path):
        return []
    try:
        with open(path) as f:
            text = f.read()
        data = json.loads(text) if text else {}
    except (OSError, ValueError):
        return UNREADABLE
    if not isinstance(data, dict):
        return UNREADABLE
    perms = data.get("permissions", {})
    if not isinstance(perms, dict) or not isinstance(perms.get("allow", []), list):
        return UNREADABLE
    return [r for r in perms.get("allow", []) if isinstance(r, str)]


def script_keys(rules):
    """`<name>` and `<name> <first argument>` of each rule under this plugin's scripts dir."""
    py_names = {v: k for k, v in plugin.RENAMES.items()}
    keys = set()
    for rule in rules:
        for word in ("bash", "python3"):
            prefix = f"Bash({word} {SCRIPTS}/"
            if not rule.startswith(prefix) or not rule.endswith(")"):
                continue
            parts = rule[len(prefix):-1].split(" ")
            base, ext = os.path.splitext(parts[0])
            if ext == ".py":
                base = py_names.get(base, base)
            keys.add(base)
            if len(parts) > 1:
                keys.add(f"{base} {parts[1]}")
    return keys


def ours(rules):
    return any(r.startswith((f"Bash(bash {SCRIPTS}/", f"Bash(python3 {SCRIPTS}/")) for r in rules)


def not_writable(path):
    node = os.path.dirname(path)
    while not os.path.lexists(node):
        node = os.path.dirname(node)
    if not os.path.isdir(node):
        return True
    if os.path.lexists(path) and not os.access(path, os.W_OK):
        return True
    return not os.access(node, os.W_OK)


def normal_shell(code, flags):
    return " ".join(["normal-shell:", plugin.printed("allow"), *flags, shlex.quote(code)])


def main(argv):
    if len(argv) != 1:
        raise Exit(2, f"usage: {ME} <state-dir>")
    code = passed(call("code-repo", argv[0])).rstrip("\n")
    files = [(os.path.join(code, ".claude", "settings.local.json"), [])]
    if os.environ.get("HOME"):
        files.append((os.path.join(os.environ["HOME"], ".claude", "settings.json"), ["--user"]))
    read = [(path, extra, read_rules(path)) for path, extra in files]
    selected = [f for f in read if f[2] is UNREADABLE or ours(f[2])] or [read[0]]

    pending = []
    for path, extra, rules in selected:
        keys = script_keys(rules or [])
        flags = [flag for flag, names in GROUPS if keys & names] + extra
        wanted = passed(call("allow", *flags, "--print", code)).splitlines()
        if rules is UNREADABLE or any(r not in rules for r in wanted):
            pending.append((path, flags, rules is UNREADABLE))
    pending.sort(key=lambda p: not p[2])

    blocked = [p for p in pending if not_writable(p[0])]
    if blocked:
        for _, flags, _ in blocked:
            print(normal_shell(code, flags))
        raise Exit(3)

    for i, (path, flags, unreadable) in enumerate(pending):
        done = call("allow", *flags, code)
        if done.returncode == 0:
            continue
        if unreadable:
            passed(done)
        sys.stderr.write(done.stderr)
        for _, later_flags, _ in pending[i:]:
            print(normal_shell(code, later_flags))
        raise Exit(3)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exit as e:
        if e.message:
            print(e.message, file=sys.stderr)
        sys.exit(e.code)
    except subprocess.TimeoutExpired as e:
        print(f"{ME}: {shlex.join(e.cmd)} timed out after {TIMEOUT}s", file=sys.stderr)
        sys.exit(1)

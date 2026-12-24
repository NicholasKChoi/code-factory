#!/usr/bin/env python3
# required: no
# unattended: yes
# Removes the `bash <scripts>/<name>.sh` allow rules whose script no longer exists, so a repo set up
# before the ports to Python does not keep rules for deleted files. Every other rule stays.
# Usage: python3 021-prune-sh-rules.py <state-dir>
# <scripts> is this plugin's scripts dir: this file's parent's parent plus /scripts, taken with
# os.path.abspath (symlinks kept), as allow.py names it in its rules.
# Settings files: each of <code repo>/.claude/settings.local.json and $HOME/.claude/settings.json that
# is present and holds a permissions.allow rule starting `Bash(bash <scripts>/` or
# `Bash(python3 <scripts>/`, or that cannot be read as settings (not valid JSON, or a top level or
# `permissions` that is not an object, or a `permissions.allow` that is not an array; an empty file
# is `{}`); the repo file when neither is selected. A rule under another plugin path selects nothing.
# Steps, in order:
#   1. resolve the code repo with code-repo <state-dir>;
#   2. plan: run allow --prune [--user] --print <code repo> per selected file, the repo file first; a
#      file is pending when it lists a rule to remove; no pending file: exit 0;
#   3. check, before any write, that each pending file is writable: no path component above it is a
#      non-directory, the file and its nearest existing directory pass os.access W_OK;
#   4. run allow --prune [--user] <code repo> on each pending file, the repo file before the user file.
# Stdout: nothing, except one `normal-shell: python3 '<scripts>/allow.py' --prune [--user] '<code repo>'`
# line (a shell command, paths shell-quoted) per file left for the owner to run from a normal shell.
# Exit 0: no selected file holds a stale rule. Exit 2: usage. Exit 1: code-repo or allow is missing
# (one stderr line naming it). Exit 3: a pending file is not writable (nothing written; one line per
# such file), or an allow write failed (its stderr passed through; one line for that file and each
# later one; earlier files stay pruned). Any other failure of code-repo or of a --print run (a file
# that cannot be read as settings fails there): its stderr and exit code, and nothing is written.
import json
import os
import shlex
import subprocess
import sys

ME = "021-prune-sh-rules.py"
TIMEOUT = 60
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
import plugin  # noqa: E402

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
    files = [(os.path.join(code, ".claude", "settings.local.json"), ["--prune"])]
    if os.environ.get("HOME"):
        files.append((os.path.join(os.environ["HOME"], ".claude", "settings.json"), ["--prune", "--user"]))
    read = [(path, flags, read_rules(path)) for path, flags in files]
    selected = [f for f in read if f[2] is UNREADABLE or ours(f[2])] or [read[0]]

    pending = [(path, flags) for path, flags, _ in selected
               if passed(call("allow", *flags, "--print", code)).strip()]

    blocked = [flags for path, flags in pending if not_writable(path)]
    if blocked:
        for flags in blocked:
            print(normal_shell(code, flags))
        raise Exit(3)

    for i, (_, flags) in enumerate(pending):
        done = call("allow", *flags, code)
        if done.returncode == 0:
            continue
        sys.stderr.write(done.stderr)
        for _, later_flags in pending[i:]:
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

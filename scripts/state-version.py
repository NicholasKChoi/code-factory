#!/usr/bin/env python3
"""Compares a state dir's REPO.md stateVersion with the plugin's migrations.
Usage: state-version.py <state-dir>
Prints `current <n> target <m>`, then one line per pending migration: `<file> required|optional`.
A REPO.md without stateVersion is version 0. Exit 0 when current, 1 when behind, 2 when REPO.md is missing,
3 when the state is too old: a migration it needs is below the lowest-numbered one kept here. Exit 3 prints
the version line and a line naming LAST_WITH_ALL, the plugin commit that still upgrades it, and lists no
migration, since running only the kept ones would skip the removed ones.
"""
import os
import re
import sys

LAST_WITH_ALL = "80b3a0652046b9f3bd3b9036b68fe908106c8334"   # has migrations 001 to 023
VERSION = re.compile(r"stateVersion:[ \t\v\f\r]*([0-9]+)", re.ASCII)
MIGRATION = re.compile(r"[0-9]{3}-", re.ASCII)


def current_version(repo_md):
    with open(repo_md, "rb") as f:
        text = f.read().decode("utf-8", "replace")
    for line in text.split("\n"):
        match = VERSION.match(line)
        if match:
            return int(match.group(1))
    return 0


def kind(path):
    try:
        with open(path, "rb") as f:
            head = f.read().split(b"\n")[:5]
    except OSError:
        return "optional"
    text = b"\n".join(head).decode("utf-8", "replace")
    return "required" if "required: yes" in text else "optional"


def main(argv):
    if len(argv) < 2:
        print("state-version.py: usage: state-version.py <state-dir>", file=sys.stderr)
        return 1
    state = argv[1]
    # Not os.path.join: an empty argument checks /REPO.md, never one in the working directory.
    repo_md = f"{state}/REPO.md"
    if not os.path.isfile(repo_md):
        print(f"no REPO.md in {state}")
        return 2
    current = current_version(repo_md)
    migrations = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "migrations")
    target = 0
    lowest = None
    pending = []
    names = sorted(os.listdir(migrations)) if os.path.isdir(migrations) else []
    for name in names:
        path = os.path.join(migrations, name)
        if not MIGRATION.match(name) or not os.path.exists(path):
            continue
        number = int(name[:3])
        target = max(target, number)
        lowest = number if lowest is None else min(lowest, number)
        if number > current:
            pending.append(f"{os.path.realpath(path)} {kind(path)}")
    print(f"current {current} target {target}")
    if lowest is not None and current < lowest - 1:
        print(f"state version {current} is too old for this plugin, which upgrades from version {lowest - 1}: "
              f"first run /code-factory:upgrade from a code-factory checkout at commit {LAST_WITH_ALL}")
        return 3
    for line in pending:
        print(line)
    return 0 if current >= target else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

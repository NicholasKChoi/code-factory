#!/usr/bin/env python3
"""Checks the plugin's migration numbering: unique, numbered from 001 (000 is rejected), contiguous, and the highest equal to the
stateVersion in templates/REPO.md. Reads the plugin tree this script lives in; takes no arguments.
A migration's number is the leading three digits (base 10) of a migrations/[0-9][0-9][0-9]-* file,
whatever its extension, as scripts/state-version.py reads it.
A migrations/NNN-*.sh with NNN above 019 is a violation: new migrations are .py or .md.
Prints one line per violation naming the files or numbers. Exit 0 when all rules hold, 1 otherwise.
"""
import os
import re
import sys

MIGRATION = re.compile(r"[0-9]{3}-", re.ASCII)
VERSION = re.compile(r"stateVersion:[ \t\v\f\r]*([0-9]+)", re.ASCII)
LAST_SH = 19


def stateversion(template):
    with open(template, "rb") as f:
        text = f.read().decode("utf-8", "replace")
    for line in text.split("\n"):
        match = VERSION.match(line)
        if match:
            return int(match.group(1))
    return None


def check(root):
    violations = []
    files = {}
    migrations = os.path.join(root, "migrations")
    for name in sorted(os.listdir(migrations) if os.path.isdir(migrations) else []):
        if not MIGRATION.match(name) or not os.path.exists(os.path.join(migrations, name)):
            continue
        n = int(name[:3])
        if n == 0:
            violations.append(f"migration {name} is numbered 000; numbering starts at 001")
        if name.endswith(".sh") and n > LAST_SH:
            violations.append(f"migration {name} is a .sh numbered above {LAST_SH:03d}; new migrations are .py or .md")
        files.setdefault(n, []).append(name)

    highest = max(files, default=0)
    for n in sorted(files):
        if len(files[n]) > 1:
            violations.append(f"duplicate migration number {n:03d}: {' '.join(files[n])}")
    for n in range(1, highest + 1):
        if n not in files:
            violations.append(f"missing migration number {n:03d}")

    template = os.path.join(root, "templates", "REPO.md")
    if not os.path.isfile(template):
        violations.append("templates/REPO.md is missing")
    else:
        version = stateversion(template)
        if version is None:
            violations.append("templates/REPO.md has no stateVersion")
        elif version != highest:
            violations.append(f"stateVersion {version} in templates/REPO.md does not match "
                              f"the highest migration number {highest}")
    return violations


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    violations = check(root)
    for line in violations:
        print(line)
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())

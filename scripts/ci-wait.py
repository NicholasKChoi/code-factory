#!/usr/bin/env python3
"""Blocks until a PR's checks settle, without a model in the loop. Run it as a background command.
Usage: ci-wait.py <host/owner/repo> <pr> [interval-seconds] --factory <factory-dir> [--bound <seconds>]
  [interval-seconds]  poll interval, default 60
  --factory           the state dir whose REPO.md autoMerge.requiredChecks names the checks that must
                      be present (read by required-checks.py); required
  --bound             end the whole run after this many seconds; without it there is no ceiling
The options come after the positionals, in either order; the first argument starting with `--` ends
the positionals.
Every interval it reads the PR's head and that commit's checks over REST (ghapi.py), until they settle:
one failed, or none is pending. With no required names, checks that settle without a failure pass,
whatever they are; a cancelled or skipped one is not a failure, as in `gh pr checks`. With required
names, a name matches each check whose name or workflow equals it whole; it is satisfied when it has at
least one check and every one is `pass`; a matching check that failed, was cancelled, or was skipped
fails the run; a name with no check yet, or a pending one, keeps the wait going.
Exit 0: the checks settled without a failure and every required name is satisfied.
Exit 1: a check failed, a required one was cancelled or skipped, there are no checks and no required
  names, or GitHub could not be read; stderr says which. The manager launches the babysitter to
  classify it.
Exit 2: usage error; no gh call.
Exit 5: required-checks.py could not read autoMerge.requiredChecks (its stderr says why); no gh call.
Exit 124: --bound reached; stderr names each required name still absent or pending.
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ghapi  # noqa: E402
import plugin  # noqa: E402

START = time.monotonic()
CONFIG = 5
BOUND_REACHED = 124
POSITIVE = re.compile(r"[1-9][0-9]*")
USAGE = ("usage: ci-wait.py <host/owner/repo> <pr> [interval-seconds] --factory <factory-dir> "
         "[--bound <seconds>]")


def usage():
    print(USAGE, file=sys.stderr)
    sys.exit(2)


def parse(argv):
    """Returns (repo, pr, interval, factory, bound); bound is None for no ceiling."""
    i = 0
    while i < len(argv) and not argv[i].startswith("--"):
        i += 1
    pos, rest = argv[:i], argv[i:]
    if len(pos) not in (2, 3):
        usage()
    repo, pr = pos[0], pos[1]
    interval = pos[2] if len(pos) == 3 else "60"
    factory = bound = ""
    while rest:
        if len(rest) < 2:
            usage()
        if rest[0] == "--factory" and not factory:
            factory = rest[1]
        elif rest[0] == "--bound" and not bound:
            bound = rest[1]
        else:
            usage()
        rest = rest[2:]
    if not (repo and pr and factory) or not POSITIVE.fullmatch(interval) or (bound and not POSITIVE.fullmatch(bound)):
        usage()
    return repo, pr, int(interval), factory, int(bound) if bound else None


def required_names(factory):
    try:
        done = subprocess.run(plugin.script_cmd("required-checks", factory), stdout=subprocess.PIPE, text=True)
    except OSError as e:
        print(f"ci-wait.py: cannot run required-checks: {e}", file=sys.stderr)
        sys.exit(CONFIG)
    if done.returncode != 0:
        sys.exit(CONFIG)
    listed = done.stdout.rstrip("\n")
    return listed.split("\n") if listed else []


def at_bound(bound, waiting):
    what = "required checks absent or pending: " + ", ".join(waiting) if waiting else "checks still pending"
    print(f"ci-wait.py: bound {bound}s reached; {what}", file=sys.stderr)
    return BOUND_REACHED


def judge(names, checks):
    """(failure text or None, required names absent or pending, in order)."""
    failed, waiting = [], []
    for name in names:
        buckets = [c["bucket"] for c in checks if name in (c["name"], c["workflow"])]
        bad = sorted({b for b in buckets if b in ("fail", "cancel", "skipping")})
        if bad:
            failed.append(f"{name} ({', '.join(bad)})")
        elif not buckets or any(b != "pass" for b in buckets):
            waiting.append(name)
    if failed:
        return "required check failed: " + "; ".join(failed), waiting
    others = [c["name"] for c in checks if c["bucket"] == "fail"]
    return ("check failed: " + "; ".join(others) if others else None), waiting


def main(argv):
    repo, pr, interval, factory, bound = parse(argv)
    names = required_names(factory)
    deadline = None if bound is None else START + bound
    waiting, told = list(names), False
    while True:
        try:
            head = ghapi.view_pr(repo, pr, deadline)["headRefOid"]
            checks = ghapi.list_checks(repo, head, deadline)
        except (ghapi.GhError, ValueError) as e:
            if deadline is not None and time.monotonic() >= deadline:
                return at_bound(bound, waiting)
            print(f"ci-wait.py: {e}", file=sys.stderr)
            return 1
        failure, waiting = judge(names, checks)
        buckets = [c["bucket"] for c in checks]
        if "fail" in buckets or "pending" not in buckets:
            if failure:
                print(f"ci-wait.py: {failure}", file=sys.stderr)
                return 1
            if not checks and not told:
                print(f"ci-wait.py: no checks reported on #{pr}", file=sys.stderr)
                told = True
            if not waiting:
                return 0 if checks else 1
        pause = interval
        if deadline is not None:
            pause = min(pause, deadline - time.monotonic())
            if pause <= 0:
                return at_bound(bound, waiting)
        time.sleep(pause)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

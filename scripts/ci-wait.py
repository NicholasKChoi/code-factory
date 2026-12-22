#!/usr/bin/env python3
"""Blocks until a PR's checks settle, without a model in the loop. Run it as a background command.
Usage: ci-wait.py <host/owner/repo> <pr> [interval-seconds] --factory <factory-dir> [--bound <seconds>]
  [interval-seconds]  poll interval, default 60
  --factory           the state dir whose REPO.md autoMerge.requiredChecks names the checks that must
                      be present (read by required-checks.py); required
  --bound             end the whole run after this many seconds; without it there is no ceiling
The options come after the positionals, in either order; the first argument starting with `--` ends
the positionals.
With no required names, it runs one `gh pr checks --watch --fail-fast`, which passes on whatever
checks exist. With required names, after that watch passes (or reports no checks on the head), it
polls `gh pr checks --json name,workflow,bucket` every interval. A name matches each entry whose
`name` or `workflow` equals it whole; the name is satisfied when it has at least one entry and every
one is `pass`; any `fail`, `cancel`, or `skipping` entry fails the run; no entry or a `pending` one
keeps polling.
Exit 0: the watch passed and every required name is satisfied.
Exit 1: a required check failed, was cancelled or skipped, or its --json read failed (stderr names it);
  the watch's own exit 1 (a check failed) also passes through as 1.
Exit 2: usage error; no gh call.
Exit 5: required-checks.py could not read autoMerge.requiredChecks (its stderr says why); no gh call.
Exit 124: --bound reached; stderr names each required name still absent or pending.
Any other non-zero: the watch's exit (a check failed, there are no checks, or gh errored); the
manager launches the babysitter to classify it.
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

START = time.monotonic()
CONFIG = 5
BOUND_REACHED = 124
NO_CHECKS = b"no checks reported"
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


def seconds():
    return int(time.monotonic() - START)


class Run:
    def __init__(self, bound, names):
        self.bound = bound
        self.names = names
        self.waiting = list(names)

    def at_bound(self):
        if self.names:
            print(f"ci-wait.py: bound {self.bound}s reached; required checks absent or pending: "
                  + ", ".join(self.waiting), file=sys.stderr)
        else:
            print(f"ci-wait.py: bound {self.bound}s reached; checks still pending", file=sys.stderr)
        sys.exit(BOUND_REACHED)

    def gh(self, args, stdout, stderr):
        """Runs gh and returns its exit code; ends the run at the bound, killing gh's process group."""
        cmd = ["gh", *args]
        left = None if self.bound is None else self.bound - seconds()
        if left is not None and left <= 0:
            self.at_bound()
        try:
            proc = subprocess.Popen(cmd, stdout=stdout, stderr=stderr, start_new_session=left is not None)
        except OSError as e:
            print(f"ci-wait.py: gh: {e}", file=sys.stderr)
            return 127
        try:
            code = proc.wait(timeout=left)
        except subprocess.TimeoutExpired:
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(proc.pid, sig)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=5)
                    break
                except subprocess.TimeoutExpired:
                    continue
            self.at_bound()
        if code == BOUND_REACHED:
            self.at_bound()
        return 128 - code if code < 0 else code

    def watch(self, pr, repo, interval):
        """The one `gh pr checks --watch`; returns (exit code, its stderr bytes)."""
        with tempfile.TemporaryFile() as errs:
            code = self.gh(["pr", "checks", pr, "--repo", repo, "--watch", "--fail-fast", "--interval", str(interval)],
                           None, errs)
            errs.seek(0)
            return code, errs.read()

    def read_checks(self, pr, repo):
        """One `--json` read; returns (stdout text, stderr bytes) of gh, whatever its exit code."""
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as errs:
            self.gh(["pr", "checks", pr, "--repo", repo, "--json", "name,workflow,bucket"], out, errs)
            out.seek(0)
            errs.seek(0)
            return out.read().decode("utf-8", "replace"), errs.read()


def write_stderr(data):
    sys.stderr.flush()
    sys.stderr.buffer.write(data)
    sys.stderr.buffer.flush()


def still_waiting(names, text, errs):
    """The names still absent or pending, in order; None (stderr says why) when one failed or gh printed no list."""
    if not text.strip() and NO_CHECKS in errs:
        entries = []
    else:
        try:
            entries = json.loads(text)
        except ValueError:
            entries = None
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        write_stderr(errs)
        print("ci-wait.py: gh pr checks --json printed no list of checks", file=sys.stderr)
        return None
    failed, waiting = [], []
    for name in names:
        buckets = [e.get("bucket") for e in entries if name in (e.get("name"), e.get("workflow"))]
        bad = sorted({b for b in buckets if b in ("fail", "cancel", "skipping")})
        if bad:
            failed.append(f"{name} ({', '.join(bad)})")
        elif not buckets or any(b != "pass" for b in buckets):
            waiting.append(name)
    if failed:
        print("ci-wait.py: required check failed: " + "; ".join(failed), file=sys.stderr)
        return None
    return waiting


def main(argv):
    repo, pr, interval, factory, bound = parse(argv)
    names = required_names(factory)
    run = Run(bound, names)
    code, errs = run.watch(pr, repo, interval)
    write_stderr(errs)
    if code != 0 and (not names or NO_CHECKS not in errs):
        return code
    if not names:
        return 0
    while True:
        text, errs = run.read_checks(pr, repo)
        waiting = still_waiting(names, text, errs)
        if waiting is None:
            return 1
        if not waiting:
            return 0
        run.waiting = waiting
        pause = interval
        if bound is not None:
            if bound - seconds() <= 0:
                run.at_bound()
            pause = min(pause, bound - seconds())
        time.sleep(pause)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

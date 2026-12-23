#!/usr/bin/env python3
"""Decides whether a Rebases run starts or restarts babysitting, and at which PR and head
(manage.md, Rebases). It reads state and writes nothing; the manager makes the start.
Usage: babysit-start.py <project-dir> <caller> [--in-flight <PR>]... <branch>=<sha>...
  <project-dir>  the project's state dir; REPO.md is read from realpath <project-dir>/../.. for
                 babysit
  <caller>       update-push  a tech-lead update push: the walk list is the pushed PRs of the
                              stack at their pushed heads, then the rebased children
                 fixed        a babysitter FIXED push: the FIXED PR at its FIXED SHA, then the
                              rebased children
                 direct       any other Rebases run: the rebased children
  --in-flight <PR>  direct only: a PR of the same stack whose babysitting started in this session
                 and whose walk has not ended; repeatable
  <branch>=<sha> the walk list, bottom-up, each branch once with the last tip recorded for it
                 (sha 7 to 40 lowercase hex digits); the first entry is where the walk starts

Order of checks and reads:
  1. Arguments; a usage error exits 2 before any file is read.
  2. REPO.md and its babysit value, on every call.
  3. Skip rules, from the arguments and babysit alone, before the graph or checkpoint is read:
     babysit false with update-push or direct; direct with any --in-flight PR. fixed is never
     skipped: it continues a walk already running.
  4. Otherwise `graph.py <project-dir>/TASK-GRAPH.md list branch pr` gives each listed branch's PR
     (exactly one row per branch, a bare PR number), and <project-dir>/checkpoint.json gives
     openPRs.<PR>.headSha. Every listed entry's recorded head must equal its sha.

Stdout:
  start #<PR> <branch> <sha>   exit 0, for the first listed entry
  skip: <reason>               exit 0, naming the rule that decided
  head-mismatch #<PR> <branch>: recorded <sha>|none, passed <sha>
                               exit 3, one line per entry whose recorded head is absent or differs
  nothing                      on exit 1 or 2
Exit codes:
  0  a start or skip line was printed
  1  read failure, with a stderr message: no project dir or REPO.md, a babysit value other than
     true or false (absent included); on the start path only, an unreadable graph or checkpoint,
     a listed branch with no graph row, more than one, or a PR cell that is not a number, or an
     openPRs entry that is not an object or whose headSha is not a string
  2  usage error, with a stderr message: unknown caller, no entry, a malformed <branch>=<sha>, a
     bad branch name or sha, a repeated branch, --in-flight after an entry, without a value, with a
     value that is not a PR number, or with a caller other than direct
  3  head mismatch on the start path; no start line
"""
import json
import os
import re
import subprocess
import sys

import plugin

NAME = "babysit-start.py"
CALLERS = ("update-push", "fixed", "direct")
PR = re.compile(r"[1-9][0-9]*")
SHA = re.compile(r"[0-9a-f]{7,40}")
BABYSIT = re.compile(rb'babysit:[ \t\n\v\f\r]*"?([^" \t\n\v\f\r#]*)')


class Exit(Exception):
    def __init__(self, code, message=None, usage=False):
        super().__init__(message)
        self.code, self.message, self.usage = code, message, usage


def usage(message=None):
    raise Exit(2, message, usage=True)


def fail(message):
    raise Exit(1, message)


def parse(argv):
    if len(argv) < 2:
        usage()
    project, caller, rest = argv[0], argv[1], argv[2:]
    if caller not in CALLERS:
        usage("unknown caller: '%s'" % caller)
    in_flight, entries = [], []
    while rest:
        if rest[0] != "--in-flight":
            entries.append(rest.pop(0))
            continue
        if entries:
            usage("--in-flight comes before the entries")
        if len(rest) < 2:
            usage("--in-flight needs a PR number")
        if not PR.fullmatch(rest[1]):
            usage("bad --in-flight PR: '%s'" % rest[1])
        in_flight.append(rest[1])
        rest = rest[2:]
    if in_flight and caller != "direct":
        usage("--in-flight is accepted only with direct")
    if not entries:
        usage("no <branch>=<sha> entry")
    walk = []
    for e in entries:
        branch, eq, sha = e.rpartition("=")
        if not eq:
            usage("malformed entry: '%s'" % e)
        if not branch or branch.startswith("-") or not valid_branch(branch):
            usage("bad branch name in entry: '%s'" % e)
        if not SHA.fullmatch(sha):
            usage("bad sha in entry: '%s'" % e)
        if any(branch == b for b, _ in walk):
            usage("branch repeated: %s" % branch)
        walk.append((branch, sha))
    return project, caller, in_flight, walk


def valid_branch(branch):
    done = subprocess.run(["git", "check-ref-format", "--branch", branch], capture_output=True)
    return done.returncode == 0


def read_babysit(project):
    if not os.path.isdir(project):
        fail("no project dir: %s" % project)
    factory = os.path.realpath(os.path.join(project, "..", ".."))
    path = os.path.join(factory, "REPO.md")
    if not os.path.isfile(path):
        fail("no REPO.md in %s" % factory)
    try:
        with open(path, "rb") as f:
            lines = f.read().split(b"\n")
    except OSError as e:
        fail("cannot read %s: %s" % (path, e))
    value = next((m.group(1) for m in map(BABYSIT.match, lines) if m), b"").decode("utf-8", "replace")
    if value not in ("true", "false"):
        fail("REPO.md babysit is '%s', not true or false" % value)
    return value == "true"


def skip_reason(babysit, caller, in_flight):
    if not babysit and caller != "fixed":
        return "REPO.md babysit is false, so %s starts no babysitting" % caller
    if in_flight:
        return "babysitting in flight on%s, which reaches the rebased PRs" % "".join(" #" + n for n in in_flight)
    return None


def graph_prs(project, branches):
    try:
        cmd = plugin.script_cmd("graph", os.path.join(project, "TASK-GRAPH.md"), "list", "branch", "pr")
    except FileNotFoundError as e:
        fail("graph.py list: no script named %s" % e)
    done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    rows = done.stdout.decode("utf-8", "surrogateescape").rstrip("\n")
    if done.returncode != 0:
        fail("graph.py list: " + rows)
    cells = [line.split("\t") for line in rows.splitlines()]
    prs = {}
    for b in branches:
        mine = [c for c in cells if len(c) == 3 and c[1] == b]
        if len(mine) != 1:
            fail("%d graph rows have branch %s" % (len(mine), b))
        if not PR.fullmatch(mine[0][2]):
            fail("graph row %s for branch %s has PR '%s', not a PR number" % (mine[0][0], b, mine[0][2]))
        prs[b] = mine[0][2]
    return prs


def open_prs(project):
    path = os.path.join(project, "checkpoint.json")
    try:
        with open(path) as f:
            checkpoint = json.load(f)
    except (OSError, ValueError) as e:
        fail("cannot read %s: %s" % (path, e))
    if not isinstance(checkpoint, dict):
        fail("%s is not a JSON object" % path)
    prs = checkpoint.get("openPRs", {})
    if not isinstance(prs, dict):
        fail("%s openPRs is not an object" % path)
    return path, prs


def decide(project, walk):
    prs = graph_prs(project, [b for b, _ in walk])
    path, recorded = open_prs(project)
    stale = []
    for branch, sha in walk:
        entry = recorded.get(prs[branch], {})
        if not isinstance(entry, dict):
            fail("%s openPRs.%s is not an object" % (path, prs[branch]))
        head = entry.get("headSha")
        if head is not None and not isinstance(head, str):
            fail("%s openPRs.%s.headSha is not a string" % (path, prs[branch]))
        if head != sha:
            stale.append("head-mismatch #%s %s: recorded %s, passed %s" % (prs[branch], branch, head or "none", sha))
    if stale:
        print("\n".join(stale))
        return 3
    print("start #%s %s %s" % (prs[walk[0][0]], walk[0][0], walk[0][1]))
    return 0


def main(argv):
    try:
        project, caller, in_flight, walk = parse(argv)
        babysit = read_babysit(project)
        reason = skip_reason(babysit, caller, in_flight)
        if reason:
            print("skip: " + reason)
            return 0
        return decide(project, walk)
    except Exit as e:
        if e.message:
            print("%s: %s" % (NAME, e.message), file=sys.stderr)
        if e.usage:
            print("usage: %s <project-dir> update-push|fixed|direct [--in-flight <PR>]... <branch>=<sha>..." % NAME,
                  file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

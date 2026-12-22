#!/usr/bin/env python3
"""Decides each step of the open-PR pass's Auto-merge walk (references/manage/drive.md, Open-PR
pass, steps 2 and 3; Mode `merge` step 3 runs the same walk): which candidates it skips, the checks
evidence call for each, and the `merge.py qualify` call. The manager does the one action each call
prints and passes its outcome to the call the `then:` line names, until `action: done`. The walk is
stateless: each `then:` line carries the candidates still to consider. Stdlib only.

Usage (every subcommand takes the same three leading arguments):
  open-pr.py start    <PROJECT_DIR> <log> <host/owner/repo> [<n>:babysit | <n>:merge]... [-- <n>...]
  open-pr.py evidence <PROJECT_DIR> <log> <host/owner/repo> <exit> <line> <pr> [<n>...]
  open-pr.py next     <PROJECT_DIR> <log> <host/owner/repo> [<n>...]
  <log>    the current run log; this script appends its own lines to it, each `HH:MM ` prefixed
  <n>:babysit  a candidate whose babysitting started earlier in this session and has not returned
           its verdict (a single-session drive only)
  <n>:merge    a candidate Mode `merge` step 3 already considered this pass
  -- <n>...    Mode `merge` only: consider just these PRs (the ones next.py names on `why:`), in
           candidate order; a PR not among the candidates is dropped
  <exit> <line>  checks-evidence.sh's exit and its last non-empty output line (`''` for none)

start reads the candidates (`next.py candidates`: TASK-GRAPH.md only) once, after the reconcile, so a
PR a merge of this pass frees waits for a later pass; no two candidates stack on each other. With
REPO.md (<PROJECT_DIR>/../..) autoMerge.maxMergeRisk empty or absent, it logs
`open-pr: no Auto-merge (maxMergeRisk empty)` and prints `action: done`: no checks call, no qualify,
no decline line. Otherwise it logs `open-pr: #<n> skipped (babysit in flight)` or
`open-pr: #<n> skipped (merge considered)` for each skip argument that names a candidate, and walks
the rest in graph row order. Per candidate:
  requireChecks true: `action: wait foreground <checks-evidence.sh call>` for the recorded head
    (checkpoint.json openPRs.<n>.headSha, `""` when none), then: evidence.
  requireChecks false: `action: qualify` with <checks> `none`.
evidence: exit 5 (the config exit) logs `issue: #<n> open-pr: autoMerge.requiredChecks in REPO.md is
unreadable (<line>); an owner mistake to fix in REPO.md` and prints a needs-you line; every exit,
5 included, goes to `action: qualify` with <checks> `<exit>:<line>`.
next: the next candidate, or `action: done` when none is left.

Stdout: zero or more `needs-you: <text>` lines (the manager files each as Needs you, or a handoff
item in a drive pass), then exactly one action line, then a `then:` line unless the action is done:
  action: wait foreground <command>   run it in the foreground, Bash tool timeout 360000 ms
  action: qualify <n> <merge.py qualify command, caller open-pr, with the literal <gate>>
  action: done
  then: <the next open-pr.py call, with <exit> and <line> to fill in>
After `qualify`, the manager acts on its exit per Auto-merge (a merge, a decline, an issue), then
makes the `then:` call.
Exit 0 whenever an action line is printed. Exit 2: usage, an unreadable graph, checkpoint, or REPO.md
value; stderr says why and nothing is printed on stdout or logged.
"""
import os
import shlex
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import automerge  # noqa: E402
import mdtable  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402

USAGE = ("usage: open-pr.py start <PROJECT_DIR> <log> <host/owner/repo> [<n>:babysit|<n>:merge]... "
         "[-- <n>...] | evidence ... <exit> <line> <pr> [<n>...] | next ... [<n>...]")
CONFIG = 5
SKIPS = {"babysit": "babysit in flight", "merge": "merge considered"}


class Fail(Exception):
    pass


class Ctx:
    def __init__(self, project, log, repo):
        self.project, self.log, self.repo = os.path.abspath(project), log, repo
        self.factory = os.path.normpath(os.path.join(self.project, os.pardir, os.pardir))
        self.out, self.logs = [], []

    def script(self, name):
        return os.path.join(HERE, name)

    def printed(self, name):
        cmd = plugin.script_cmd(name)
        return "%s %s" % ("bash" if cmd[0] == "bash" else "python3", shlex.quote(cmd[1]))

    def call(self, sub, *rest):
        args = [sub, self.project, self.log, self.repo, *rest]
        return "python3 %s %s" % (shlex.quote(self.script("open-pr.py")),
                                  " ".join(a if a.startswith("<") else shlex.quote(a) for a in args))

    def logline(self, text):
        self.logs.append(text)

    def needs_you(self, text):
        self.out.append("needs-you: " + text)

    def action(self, text, then=None):
        self.out.append("action: " + text)
        if then:
            self.out.append("then: " + then)
        return self


def settings(ctx):
    try:
        maximum = nx.max_merge_risk(ctx.factory)
        required = automerge.require_checks(ctx.factory) if maximum is not None else None
    except (nx.Failure, automerge.Usage, OSError) as e:
        raise Fail(str(e))
    return maximum, required


def head(ctx, pr):
    try:
        return state.recorded_head(state.checkpoint(ctx.project), pr) or ""
    except (state.StateError, OSError) as e:
        raise Fail(str(e))


def qualify(ctx, pr, checks, rest):
    cmd = "%s qualify %s %s %s open-pr %s <gate> %s" % (
        ctx.printed("merge"), shlex.quote(ctx.repo), pr, shlex.quote(ctx.project),
        shlex.quote(ctx.log), shlex.quote(checks))
    return ctx.action("qualify %s %s" % (pr, cmd), ctx.call("next", *rest))


def consider(ctx, prs):
    if not prs:
        return ctx.action("done")
    pr, rest = prs[0], prs[1:]
    _, required = settings(ctx)
    if not required:
        return qualify(ctx, pr, "none", rest)
    cmd = ctx.printed("checks-evidence") + " %s %s %s %s" % tuple(map(shlex.quote, (
        ctx.repo, pr, head(ctx, pr), ctx.project)))
    return ctx.action("wait foreground " + cmd, ctx.call("evidence", "<exit>", "<line>", pr, *rest))


def candidates(ctx):
    try:
        return nx.merge_candidates(*nx.graph_rows(ctx.project))
    except (mdtable.TableError, OSError) as e:
        raise Fail(str(e))


def cmd_start(ctx, args):
    only = None
    if "--" in args:
        i = args.index("--")
        args, only = args[:i], args[i + 1:]
        if not all(pr_ok(n) for n in only):
            raise Fail(USAGE)
    skips = {}
    for arg in args:
        n, _, kind = arg.partition(":")
        if not pr_ok(n) or kind not in SKIPS:
            raise Fail(USAGE)
        skips.setdefault(n, kind)
    maximum, _ = settings(ctx)
    if maximum is None:
        ctx.logline("open-pr: no Auto-merge (maxMergeRisk empty)")
        return ctx.action("done")
    prs = candidates(ctx)
    if only is not None:
        prs = [pr for pr in prs if pr in only]
    walk = []
    for pr in prs:
        if pr in skips:
            ctx.logline("open-pr: #%s skipped (%s)" % (pr, SKIPS[skips[pr]]))
        else:
            walk.append(pr)
    return consider(ctx, walk)


def cmd_evidence(ctx, code, line, pr, rest):
    line = " ".join(line.split())
    if code == CONFIG:
        ctx.logline("issue: #%s open-pr: autoMerge.requiredChecks in REPO.md is unreadable (%s); "
                    "an owner mistake to fix in REPO.md" % (pr, line))
        ctx.needs_you("#%s: fix autoMerge.requiredChecks in %s/REPO.md" % (pr, ctx.factory))
    return qualify(ctx, pr, "%d:%s" % (code, line), rest)


def pr_ok(raw):
    return raw.isdigit() and not raw.startswith("0")


def run(argv):
    if len(argv) < 4:
        raise Fail(USAGE)
    sub, project, log, repo, rest = argv[0], argv[1], argv[2], argv[3], argv[4:]
    if "/" not in repo or not log or not os.path.isdir(project):
        raise Fail(USAGE)
    ctx = Ctx(project, log, repo)
    if sub == "start":
        return cmd_start(ctx, rest)
    if sub == "next" and all(pr_ok(n) for n in rest):
        return consider(ctx, rest)
    if (sub == "evidence" and len(rest) >= 3 and rest[0].lstrip("-").isdigit()
            and all(pr_ok(n) for n in rest[2:])):
        return cmd_evidence(ctx, int(rest[0]), rest[1], rest[2], rest[3:])
    raise Fail(USAGE)


def main(argv):
    try:
        ctx = run(argv)
        if ctx.logs:
            with open(ctx.log, "a", encoding="utf-8") as f:
                for text in ctx.logs:
                    f.write("%s %s\n" % (time.strftime("%H:%M"), text))
    except (Fail, OSError) as e:
        print("open-pr.py: %s" % e, file=sys.stderr)
        return 2
    print("\n".join(ctx.out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

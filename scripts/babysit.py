#!/usr/bin/env python3
"""Decides each step of Mode `babysit` (manage.md) for one PR at a time: which CI wait to run, how to
route its exit and the babysitter's verdict, what GREEN needs before Auto-merge, and which PR the walk
moves to next. The manager does the one action each call prints and passes its outcome to the call the
`then:` line names, until `action: done`. Stdlib only.

Usage (every subcommand takes the same four leading arguments):
  babysit.py start    <PROJECT_DIR> <log> <host/owner/repo> <pr>
  babysit.py waited   <PROJECT_DIR> <log> <host/owner/repo> <pr> <exit> <line>
  babysit.py verdict  <PROJECT_DIR> <log> <host/owner/repo> <pr> <report> [--retry]
  babysit.py evidence <PROJECT_DIR> <log> <host/owner/repo> <pr> <exit> <line>
  babysit.py up       <PROJECT_DIR> <log> <host/owner/repo> <pr>
  <log>   the current run log; this script appends its own lines to it, each `HH:MM ` prefixed
  <exit>  the integer exit of the wait the last action ran; <line> its last non-empty output line
          (`''` for none). A denied wait is not passed here: the manager ends the walk itself.

Reads: <PROJECT_DIR>/TASK-GRAPH.md (the PR's row by its `pr` cell, `#` optional), checkpoint.json,
the factory's REPO.md (<PROJECT_DIR>/../..: autoMerge.maxMergeRisk, requireChecks, and, through
required-checks.py, requiredChecks), and the env
var CODE_FACTORY_DRIVE_PASS. Writes: checkpoint.json openPRs.<pr>.headSha (start's fill, FIXED) and
openPRs.<pr>.rerunTally (RERAN, FIXED with a `tally:` key), and the run log.
GitHub is read over REST (ghapi.py): `start` reads the PR's head only when none is recorded; the
triage below reads the PR and its head's checks; `up` lists the open PRs based on the PR's branch.

Subcommands:
  start     the CI wait for the PR's recorded head (filled from gh when absent).
  waited    the wait's exit: 0 logs `#<pr> babysit: GREEN at <head>` and is checks evidence;
            124 logs `#<pr> babysit: pending at bound` and ends the walk (no babysitter, no GREEN);
            5 is the config exit: an `issue:` and a needs-you line naming REPO.md, and the walk ends;
            any other exit is triaged (below).
  verdict   the babysitter's report (verdict.py babysitter):
              RERAN       store the tally, wait again
              FIXED       store head (and tally), log the new head; when an open PR is based on
                          the PR's branch, `action: rebases fixed` (its babysitting step restarts
                          the wait); otherwise wait again on the new head
              ESCALATE    scope scoped: `action: rework` (the walk ends); unscoped: a needs-you line
                          and the walk ends
              unparsed    first time: an `issue:` and the triage again (a babysitter it launches has
                          then: verdict --retry);
                          with --retry: an `issue:`, a needs-you line, and the walk ends
  evidence  checks-evidence.py's exit after a triage GREEN: 5 as in waited; any other exit is
            passed to qualify as <exit>:<line>.
  up        the next PR up: the one open PR whose base is this PR's branch; none ends the walk.
Triage of a wait that did not pass, by the first that holds:
  the PR is not open, is no longer a draft, or is not at the recorded head: logs
      `#<pr> babysit: STOPPED closed|ready|moved (<why>)` and moves up (no GREEN, headSha unchanged)
  a check failed, or one autoMerge.requiredChecks names was cancelled or skipped (ci-wait.py's rule):
      the babysitter, with a brief line per such check
  a check is pending, or a required one is absent: wait again
  no check at all: read again up to NO_CHECKS_READS times, NO_CHECKS_WAIT seconds apart, since GitHub
      shows none right after a push; still none: a needs-you line, and the walk ends
  otherwise: logs GREEN at the recorded head. This is never checks evidence itself, so with
      requireChecks true the next action is the foreground checks-evidence.py call (then: evidence)
  An unreadable requiredChecks goes as exit 5 of a wait.
GREEN routing (waited 0, triage GREEN, evidence): with maxMergeRisk empty or absent, up. Otherwise
`action: qualify` with <checks> `<exit>:<line>` of the call that judged the head when requireChecks
is true, `none` when false.

Stdout: zero or more `needs-you: <text>` lines (the manager files each as Needs you, or a handoff
item in a drive pass), then exactly one action line, then the `brief:` lines of a babysitter launch,
then a `then:` line unless the action is done:
  action: wait foreground <command>     run it in the foreground, Bash tool timeout 360000 ms
  action: wait background <command>     run it as a background command; take its exit when notified
  action: launch babysitter <pr> <head> <tally json> <report>
      brief: branch: <the PR's branch>
      brief: failed: <check> (<fail|cancel|skipping>) run <run id> job <job id>     a GitHub Actions check
      brief: failed: <check> (<fail|cancel|skipping>) <url or none>                 any other
  action: rebases fixed <branch> <old head>
  action: rework <task id> <report>
  action: qualify <merge.py qualify command, with the literal <gate> for the manager's judgment>
  action: done
  then: <the next babysit.py call, with <exit>, <line>, or <report> to fill in>
After `qualify`, then: names `up` for every qualify exit but 0; on 0 the manager follows Auto-merge.
Exit 0 whenever an action line is printed. Exit 2: usage, an unreadable graph, checkpoint, or REPO.md
value, no row or several rows for the PR, a gh read that failed (nothing else written), more than one
open PR above; stderr says why and nothing is printed on stdout.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import automerge  # noqa: E402
import declines  # noqa: E402
import ghapi  # noqa: E402
import mdtable  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402
import verdict as vd  # noqa: E402

USAGE = ("usage: babysit.py start|waited|verdict|evidence|up <PROJECT_DIR> <log> <host/owner/repo> <pr> "
         "[<exit> <line> | <report> [--retry]]")
CI_BOUND = 3600
CI_INTERVAL = 60
CONFIG = 5
NO_CHECKS_READS = 5
NO_CHECKS_WAIT = 15
JOB = re.compile(r"/actions/runs/([0-9]+)/job/([0-9]+)")


class Fail(Exception):
    pass


class Ctx:
    def __init__(self, project, log, repo, pr):
        self.project, self.log, self.repo, self.pr = os.path.abspath(project), log, repo, pr
        self.factory = os.path.normpath(os.path.join(self.project, os.pardir, os.pardir))
        self.out = []

    def script(self, name):
        return os.path.join(HERE, name)

    def call(self, sub, *rest):
        args = [sub, self.project, self.log, self.repo, str(self.pr), *rest]
        return "python3 %s %s" % (shlex.quote(self.script("babysit.py")),
                                  " ".join(a if a.startswith("<") else shlex.quote(a) for a in args))

    def logline(self, text):
        with open(self.log, "a") as f:
            f.write("%s %s\n" % (time.strftime("%H:%M"), text))

    def needs_you(self, text):
        self.out.append("needs-you: " + text)

    def action(self, text, then=None, brief=()):
        self.out.append("action: " + text)
        self.out.extend("brief: " + b for b in brief)
        if then:
            self.out.append("then: " + then)
        return self.out


def row_for(ctx):
    try:
        rows = state.graph(ctx.project)[1]
    except (mdtable.TableError, OSError) as e:
        raise Fail(str(e))
    hits = [r for r in rows if r.get("pr", "").lstrip("#") == str(ctx.pr)]
    if len(hits) != 1:
        raise Fail("%d graph rows have pr %s" % (len(hits), ctx.pr))
    return hits[0]


def checkpoint(ctx):
    try:
        cp = state.checkpoint(ctx.project)
    except (state.StateError, OSError) as e:
        raise Fail(str(e))
    entry = cp.get("openPRs", {}).get(str(ctx.pr), {})
    if not isinstance(entry, dict):
        raise Fail("checkpoint.json openPRs.%s is not an object" % ctx.pr)
    return cp, entry


def write_entry(ctx, **fields):
    def fn(cp):
        prs = cp.setdefault("openPRs", {})
        entry = prs.setdefault(str(ctx.pr), {})
        if not isinstance(entry, dict):
            raise state.StateError("checkpoint.json openPRs.%s is not an object" % ctx.pr)
        entry.update(fields)
    try:
        state.update_checkpoint(ctx.project, fn)
    except (state.StateError, OSError) as e:
        raise Fail(str(e))


def recorded(ctx):
    cp, _ = checkpoint(ctx)
    return state.recorded_head(cp, str(ctx.pr))


def tally(ctx):
    _, entry = checkpoint(ctx)
    t = entry.get("rerunTally", {})
    return t if isinstance(t, dict) else {}


def settings(ctx):
    try:
        maximum = nx.max_merge_risk(ctx.factory)
        required = automerge.require_checks(ctx.factory) if maximum is not None else None
    except (nx.Failure, automerge.Usage, OSError) as e:
        raise Fail(str(e))
    return maximum, required


def report_path(ctx):
    reports = os.path.join(ctx.project, "reports")
    n = max((n for n, _, _ in nx.numbered(reports, "pr-%s" % ctx.pr)), default=0) + 1
    return os.path.join(reports, "pr-%s-babysitter-%d.md" % (ctx.pr, n))


def wait(ctx):
    head = recorded(ctx)
    if os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1":
        cmd = plugin.printed("checks-evidence") + " %s %s %s %s" % tuple(map(shlex.quote, (
            ctx.repo, str(ctx.pr), head or "", ctx.project)))
        return ctx.action("wait foreground " + cmd, ctx.call("waited", "<exit>", "<line>"))
    cmd = "%s %s %s %d --factory %s --bound %d" % (
        plugin.printed("ci-wait"), shlex.quote(ctx.repo), ctx.pr, CI_INTERVAL,
        shlex.quote(ctx.factory), CI_BOUND)
    return ctx.action("wait background " + cmd, ctx.call("waited", "<exit>", "<line>"))


def required_names(ctx):
    """(autoMerge.requiredChecks, ""), or (None, why) when required-checks.py cannot read it."""
    try:
        done = subprocess.run(plugin.script_cmd("required-checks", ctx.factory), capture_output=True, text=True)
    except OSError as e:
        raise Fail("cannot run required-checks: %s" % e)
    if done.returncode:
        return None, one_line(done.stderr)
    return done.stdout.splitlines(), ""


def stopped(pr, expected):
    """(word, why) when the PR is no longer the one this walk watches, else None."""
    if pr["state"] != "OPEN":
        return "closed", "PR is %s" % pr["state"]
    if not pr["isDraft"]:
        return "ready", "PR is no longer a draft"
    if expected and not pr["headRefOid"].startswith(expected):
        return "moved", "head is %s, expected %s" % (pr["headRefOid"], expected)
    return None


def triage(ctx, retry=False):
    names, why = required_names(ctx)
    if names is None:
        return config_exit(ctx, why)
    expected = recorded(ctx)
    for left in reversed(range(NO_CHECKS_READS)):
        try:
            pr = ghapi.view_pr(ctx.repo, ctx.pr)
            stop = stopped(pr, expected)
            checks = [] if stop else ghapi.list_checks(ctx.repo, pr["headRefOid"])
        except (ghapi.GhError, ValueError) as e:
            raise Fail(str(e))
        if stop:
            ctx.logline("#%s babysit: STOPPED %s (%s)" % (ctx.pr, *stop))
            return up(ctx)
        if checks or names or not left:
            break
        time.sleep(NO_CHECKS_WAIT)
    failed = [c for c in checks if c["bucket"] == "fail"
              or c["bucket"] in ("cancel", "skipping") and {c["name"], c["workflow"]} & set(names)]
    if failed:
        return launch(ctx, pr["headRefName"], failed, retry)
    if any(c["bucket"] == "pending" for c in checks) or set(names) - {n for c in checks for n in (c["name"], c["workflow"])}:
        ctx.logline("#%s babysit: checks still pending" % ctx.pr)
        return wait(ctx)
    if not checks:
        ctx.logline("#%s babysit: no checks at %s" % (ctx.pr, pr["headRefOid"]))
        ctx.needs_you("#%s not babysat: GitHub shows no checks on its head" % ctx.pr)
        return ctx.action("done")
    ctx.logline("#%s babysit: GREEN at %s" % (ctx.pr, expected or pr["headRefOid"]))
    return green(ctx, None)


def failed_line(check):
    job = JOB.search(check["url"])
    where = "run %s job %s" % job.groups() if job else check["url"] or "none"
    return "failed: %s (%s) %s" % (one_line(check["name"]), check["bucket"], one_line(where))


def launch(ctx, branch, failed, retry):
    head = recorded(ctx) or "none"
    then = ctx.call("verdict", "<report>", *(["--retry"] if retry else []))
    return ctx.action("launch babysitter %s %s %s %s" % (
        ctx.pr, head, json.dumps(tally(ctx), separators=(",", ":")), report_path(ctx)), then,
        ["branch: " + branch, *map(failed_line, failed)])


def config_exit(ctx, line):
    ctx.logline("issue: #%s babysit: autoMerge.requiredChecks in REPO.md is unreadable (%s); "
                "an owner mistake to fix in REPO.md" % (ctx.pr, line))
    ctx.needs_you("#%s not babysat: fix autoMerge.requiredChecks in %s/REPO.md" % (ctx.pr, ctx.factory))
    return ctx.action("done")


def green(ctx, checks):
    maximum, required = settings(ctx)
    if maximum is None:
        return up(ctx)
    if required and checks is None:
        cmd = plugin.printed("checks-evidence") + " %s %s %s %s" % tuple(map(shlex.quote, (
            ctx.repo, str(ctx.pr), recorded(ctx) or "", ctx.project)))
        return ctx.action("wait foreground " + cmd, ctx.call("evidence", "<exit>", "<line>"))
    arg = checks if required else "none"
    cmd = "%s qualify %s %s %s babysit %s <gate> %s" % (
        plugin.printed("merge"), shlex.quote(ctx.repo), ctx.pr, shlex.quote(ctx.project),
        shlex.quote(ctx.log), shlex.quote(arg))
    return ctx.action("qualify " + cmd, ctx.call("up"))


def one_line(line):
    return " ".join(line.split())


def checks_arg(code, line):
    return "%d:%s" % (code, one_line(line))


def cmd_start(ctx):
    if recorded(ctx) is None:
        try:
            head = ghapi.view_pr(ctx.repo, ctx.pr)["headRefOid"]
        except (ghapi.GhError, ValueError) as e:
            raise Fail(str(e))
        if not isinstance(head, str) or not declines.HEX.fullmatch(head):
            raise Fail("GitHub returned no head for PR #%s: %r" % (ctx.pr, head))
        write_entry(ctx, headSha=head)
    return wait(ctx)


def cmd_waited(ctx, code, line):
    if code == 0:
        ctx.logline("#%s babysit: GREEN at %s" % (ctx.pr, recorded(ctx)))
        return green(ctx, checks_arg(code, line))
    if code == 124:
        ctx.logline("#%s babysit: pending at bound (%s)" % (ctx.pr, one_line(line) or "no output"))
        return ctx.action("done")
    if code == CONFIG:
        return config_exit(ctx, one_line(line))
    return triage(ctx)


def cmd_verdict(ctx, report, retry):
    try:
        v = vd.parse(report, "babysitter")
    except vd.Unparsed as e:
        ctx.logline("issue: #%s babysitter report unparsed (%s): %s" % (ctx.pr, e, report))
        if not retry:
            return triage(ctx, retry=True)
        ctx.needs_you("#%s babysitter report unparsed twice: %s" % (ctx.pr, report))
        return ctx.action("done")
    word, keys = v.word, v.keys
    if "tally" in keys:
        write_entry(ctx, rerunTally=json.loads(keys["tally"]))
    if word == "RERAN":
        ctx.logline("#%s babysitter: RERAN" % ctx.pr)
        return wait(ctx)
    if word == "FIXED":
        old = recorded(ctx) or "none"
        write_entry(ctx, headSha=keys["head"])
        ctx.logline("#%s babysitter: FIXED %s (was %s)" % (ctx.pr, keys["head"], old))
        branch = row_for(ctx).get("branch", "")
        if above(ctx, branch):
            return ctx.action("rebases fixed %s %s" % (branch, old))
        return wait(ctx)
    ctx.logline("#%s babysitter: ESCALATE %s (%s)" % (ctx.pr, keys["scope"], keys["reason"]))
    if keys["scope"] == "scoped":
        return ctx.action("rework %s %s" % (row_for(ctx)["id"], report))
    ctx.needs_you("#%s CI: %s (%s)" % (ctx.pr, keys["reason"], report))
    return ctx.action("done")


def cmd_evidence(ctx, code, line):
    if code == CONFIG:
        return config_exit(ctx, one_line(line))
    return green(ctx, checks_arg(code, line))


def above(ctx, branch):
    try:
        prs = [p["number"] for p in ghapi.list_prs(ctx.repo, "open", 100, base=branch)]
    except (ghapi.GhError, ValueError) as e:
        raise Fail(str(e))
    if len(prs) > 1:
        raise Fail("more than one open PR is based on %s: %s" % (branch, prs))
    return prs[0] if prs else None


def up(ctx):
    nxt = above(ctx, row_for(ctx).get("branch", ""))
    if nxt is None:
        return ctx.action("done")
    return cmd_start(Ctx(ctx.project, ctx.log, ctx.repo, nxt))


def parse_code(raw):
    if not raw.lstrip("-").isdigit():
        raise Fail("exit is not an integer: %r" % raw)
    return int(raw)


def run(argv):
    if len(argv) < 5:
        raise Fail(USAGE)
    sub, project, log, repo, pr, rest = argv[0], argv[1], argv[2], argv[3], argv[4], argv[5:]
    if not pr.isdigit() or pr.startswith("0") or "/" not in repo or not log:
        raise Fail(USAGE)
    ctx = Ctx(project, log, repo, int(pr))
    if sub in ("start", "up") and not rest:
        return (cmd_start if sub == "start" else up)(ctx)
    if sub in ("waited", "evidence") and len(rest) == 2:
        return (cmd_waited if sub == "waited" else cmd_evidence)(ctx, parse_code(rest[0]), rest[1])
    if sub == "verdict" and len(rest) in (1, 2) and rest[1:] in ([], ["--retry"]):
        return cmd_verdict(ctx, rest[0], bool(rest[1:]))
    raise Fail(USAGE)


def main(argv):
    try:
        out = run(argv)
    except Fail as e:
        print("babysit.py: %s" % e, file=sys.stderr)
        return 2
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

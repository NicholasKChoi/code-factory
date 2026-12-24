#!/usr/bin/env python3
"""Runs manage.md Batch gate as a step machine: step 1 (sync and membership, batch.py and
batch-risk.py), step 2's simplify proof check, step 3's suite routing, step 4's re-check, tech-lead
verdict routing, pushed-head records, and stale-body bookkeeping, and step 5's Auto-merge queue. The
manager launches the agents and runs the waits and merges each call names; everything else runs here.
Stdlib only.

Usage:
  gate.py start      <PROJECT_DIR> <log> <host/owner/repo> <group>
  gate.py simplified <PROJECT_DIR> <group> <report>
  gate.py suited     <PROJECT_DIR> <group> <report>
  gate.py led        <PROJECT_DIR> <group> <report>
  gate.py checked    <PROJECT_DIR> <group> <exit> <line>
  gate.py next       <PROJECT_DIR> <group>
  <group>  `none` or a milestone id, as for batch.py. <log> the current run log; every line this
           script logs is appended there as `HH:MM <line>`.
  <exit> <line>  the checks-evidence.py call's exit and last non-empty output line.

State: <FACTORY_DIR>/<worktreeRoot>/.batch-gate-<slug>-<group>.json, written atomically by every
call and replaced whole by `start`; the other calls read it and exit 2 without it. A gate that a
pass leaves unfinished is begun again by the next `start` (its tasks are still `tested`).

start, in order: `stale-body.py check <repo> <PROJECT_DIR> <log>` (its exit is not routed);
`batch.py order`; for each `sync` line bottom-up, `checkout.py task <PROJECT_DIR> <branch>` unless a
dep id's sync exited non-zero (a non-zero exit is a needs-you line naming the task and the script's
message; nothing is pushed for it); the row's branchTip set to each synced tip; `batch.py members`;
then per line: `skip` sets status=in_review; `leave <id> own-commits` is a needs-you human-stop;
other leaves only log. `batch: none` ends the gate. Then `batch-risk.py` over the members with their
graph risk (a non-zero exit logs an `issue:` and treats every member as high: simplify run, every
member trim, tech-lead on opus). A member that has an update member above it through dependsOn
among the members is a skipped trim whatever batch-risk.py says. Exit 2 from batch.py ends the gate
with an `issue:`; every candidate stays tested.
simplified: records each member's tip as branchTip; a report line `simplify-stop: <branch> <reason>`
stops the gate (needs-you; tasks stay tested; no proof check). Else `simplify-proof.py first` (or
`relaunch` over the stored range): 0 the suite; 3 an `issue:` and the one relaunch; 4 or other a
needs-you stop.
suited (verdict.py suite): PASS goes to the re-check (`environment: mismatch` adds a needs-you line
pointing at the report's Environment, and does not block). FAIL: each stale-test or impl-defect task
gets `rework.py append <id> <report> suite`; each spec-gap task status=needs_spec; when every fail is
environmental, the suite runs once more, and a second environmental FAIL is an `issue:` and needs-you.
Any FAIL ends the gate after its routing. BLOCKER sets every member blocked. An unparsed report
relaunches the suite once, then is a needs-you stop.
Re-check, after the first PASS: for each update member bottom-up, its pre-call record, then
`checkout.py task` again. A move is a tip other than the one the suite ran on. No move: tech-lead.
Only the top member moved and its own-commit check passes: the suite once more on the new top, then
tech-lead with no second re-check. Anything else (a lower move, a failed check, a non-zero exit) is a
needs-you human-stop.
led (verdict.py tech-lead): every `pr:` head is recorded as openPRs.<pr>.headSha (the old value kept
in the state for Rebases); a `new` line sets the row's pr. OPENED sets every member in_review;
NEEDS_HUMAN_REVIEW with `pr:` lines sets only the `update` tasks in_review (a pushed new branch
stays tested) and is a needs-you stop; without `pr:` lines it is a needs-you stop pointing at the
report. NEEDS_SPEC sets needs_spec on each member its Spec gaps name (every member when none is
named); NOT_LINEAR and EMPTY are needs-you stops. Each `body: <pr> rewritten|saved|unsaved <exit>`
runs `stale-body.py resolve ... rewritten|superseded` or `unsaved`, then `stale-body.py check` for
the PRs not rewritten. Each pushed branch is synced with `checkout.py task` (Record origin's tip); a
failure or a tip other than the pushed head is a needs-you line. Then the stack start: an update PR
whose branch has an open PR above it outside the batch gives `rebases update-push` (every pushed
branch as a --pushed flag); else with REPO.md
babysit true, `babysit` at the lowest pushed PR; else, with autoMerge.maxMergeRisk set, the merge
queue (the opened PRs, bottom-up). An unparsed report gets one `continue tech-lead`, then a stop.
next / checked: the merge queue, one PR at a time: with requireChecks true, the foreground
checks-evidence.py call, then (checked) `qualify` with its <exit>:<line>; with false, `qualify` with
none. The queue's end is done.

Stdout: zero or more `needs-you: <text>` lines, then one action line, then a `then:` line unless the
action ends the gate:
  action: launch simplify <model> <report>      with one `brief: <branch> <checkout> trim|skip|rebase`
                                                line per member, bottom-up, plus one trailing
                                                `base=<lower branch>` field when the member depends
                                                on a lower member of the brief (the last such one)
  action: launch suite <model> <sha> <report>
  action: launch tech-lead <model> <report>     with `brief:` lines: the batch name and scratch, one
                                                line per member and base-only branch, bottom-up
  action: continue tech-lead <report> <reason>  resume the agent with the unparsed-report message
  action: wait foreground <command>             Bash tool timeout 360000 ms
  action: qualify <merge.py qualify command, with the literal <gate>>
  action: rebases update-push <branch> <old head> --pushed <branch>... <child branch>...
                                                rebases.py start's caller arguments; ends the gate
  action: babysit <pr>                          Mode babysit's start call; ends the gate
  action: done                                  ends the gate
Exit 0 whenever an action is printed. Exit 2: usage, no state file, an unreadable state, graph, or
REPO.md, a failed graph.py set; stderr says why.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import automerge  # noqa: E402
import batch  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402
import verdict as vd  # noqa: E402

USAGE = ("usage: gate.py start <PROJECT_DIR> <log> <host/owner/repo> <group>\n"
         "       gate.py simplified|suited|led <PROJECT_DIR> <group> <report>\n"
         "       gate.py checked <PROJECT_DIR> <group> <exit> <line>\n"
         "       gate.py next <PROJECT_DIR> <group>")
CMD_TIMEOUT = 600


class Fail(Exception):
    pass


def run(*cmd):
    try:
        done = subprocess.run(list(cmd), capture_output=True, text=True, timeout=CMD_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)
    return done.returncode, done.stdout, done.stderr


def script(name):
    return os.path.join(HERE, name)


def run_script(name, *args):
    try:
        cmd = plugin.script_cmd(name, *args)
    except FileNotFoundError as e:
        return 1, "", "no script named %s" % e
    return run(*cmd)


def last_line(*texts):
    lines = [line.strip() for text in texts for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else ""


class G:
    """One gate's state and output."""

    def __init__(self, project, group, data=None):
        self.project, self.group = project, group
        self.factory = os.path.realpath(os.path.join(project, "..", ".."))
        self.graph_path = os.path.join(project, "TASK-GRAPH.md")
        try:
            self.batch = batch.Gate(project, group)
        except batch.Fail as e:
            raise Fail(str(e))
        self.path = os.path.join(self.factory, self.batch.root, ".batch-gate-%s-%s.json" % (
            os.path.basename(project.rstrip("/")), group))
        self.d = data if data is not None else self.load()
        self.out = []

    def load(self):
        try:
            with open(self.path) as f:
                return json.load(f)
        except FileNotFoundError:
            raise Fail("no gate state at %s: run gate.py start first" % self.path)
        except (OSError, ValueError) as e:
            raise Fail("unreadable gate state %s: %s" % (self.path, e))

    def save(self):
        folder = os.path.dirname(self.path)
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".batch-gate-", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(self.d, f, indent=2, sort_keys=True)
        os.replace(tmp, self.path)

    # output ---------------------------------------------------------------------------------
    def log(self, text):
        with open(self.d["log"], "a") as f:
            f.write("%s %s\n" % (time.strftime("%H:%M"), text))

    def issue(self, text):
        self.log("issue: " + text)

    def needs_you(self, text):
        self.log("needs-you: " + text)
        self.out.append("needs-you: " + text)

    def action(self, text, then=None, brief=()):
        self.save()
        self.out.append("action: " + text)
        self.out.extend("brief: " + b for b in brief)
        if then:
            self.out.append("then: python3 %s %s %s %s%s" % (
                shlex.quote(script("gate.py")), then[0], shlex.quote(self.project), shlex.quote(self.group),
                "".join(" " + t for t in then[1:])))
        return self.out

    def done(self):
        return self.action("done")

    # state helpers --------------------------------------------------------------------------
    @property
    def name(self):
        ids = [m["id"] for m in self.d["members"]]
        return "batch-%s-%s" % (ids[0], ids[-1])

    def fresh(self):
        self.batch = batch.Gate(self.project, self.group)
        return self.batch

    def checkout(self, branch):
        return os.path.join(self.factory, self.batch.root, branch)

    def tip(self, branch):
        out = batch.git(self.checkout(branch), "rev-parse", "--verify", "-q", "refs/heads/" + branch)
        sha = out.decode().strip() if out is not None else ""
        return sha if batch.SHA.fullmatch(sha) else None

    def set_row(self, tid, **cells):
        code, _, err = run_script("graph", self.graph_path, "set", tid,
                           *["%s=%s" % kv for kv in cells.items()])
        if code != 0:
            raise Fail("graph.py set %s failed: %s" % (tid, err.strip()))

    def model(self, agent, risk):
        code, out, err = run(sys.executable, script("model.py"), self.project, agent, risk)
        m = re.match(r"model: (\S+)", out)
        if code != 0 or not m:
            raise Fail("model.py %s %s failed: %s" % (agent, risk, err.strip()))
        return m.group(1)

    def report(self, agent):
        reports = os.path.join(self.project, "reports")
        n = max((n for n, _, _ in nx.numbered(reports, self.name)), default=0) + 1
        return os.path.join(reports, "%s-%s-%d.md" % (self.name, agent, n))

    def sync(self, branch):
        code, out, err = run_script("checkout", "task", self.project, branch)
        return code, last_line(err, out)


# ---------------------------------------------------------------------------------------------
def start(project, log, repo, group):
    g = G(project, group, data={"log": log, "repo": repo})
    run_script("stale-body", "check", repo, project, log)
    try:
        lines = batch.order(g.batch, repo)
    except batch.Fail as e:
        g.issue("batch gate %s: batch.py order: %s" % (group, e))
        return g.done()
    if "none" in lines:
        return g.done()
    synced, stopped = [], []
    for line in lines:
        if not line.startswith("sync "):
            continue
        _, tid, branch, *dep_ids = line.split()
        if any(d in stopped for d in dep_ids):
            continue
        code, msg = g.sync(branch)
        if code == 0:
            synced.append(tid)
        else:
            stopped.append(tid)
            g.needs_you("%s sync of %s stopped (checkout.py exit %d): %s" % (tid, branch, code, msg))
    g.fresh()
    for tid in synced:
        tip = g.batch.tip(tid)
        if tip:
            g.set_row(tid, branchTip=tip)
    try:
        g.fresh()
        records = batch.check_handoff(g.batch, set(synced), set(stopped))
        lines = batch.Walk(g.batch).run(set(synced), set(stopped), records)
    except batch.Fail as e:
        g.issue("batch gate %s: batch.py members: %s" % (group, e))
        return g.done()
    members, base_only = [], []
    for line in lines:
        word, rest = line.split(" ", 1) if " " in line else (line, "")
        f = rest.split()
        if word == "skip":
            g.set_row(f[0], status="in_review")
            g.log("%s batch: skip (%s unchanged)" % (f[0], f[1]))
        elif word in ("new", "update"):
            members.append({"id": f[0], "branch": f[1], "base": f[2], "kind": word,
                            "pr": f[3].lstrip("#") if word == "update" else None})
        elif word == "base-only":
            base_only.append({"id": f[0], "branch": f[1], "pr": f[2].lstrip("#")})
        elif word == "leave":
            g.log("%s batch: leave %s" % (f[0], " ".join(f[1:])))
            if f[1:2] == ["own-commits"]:
                g.needs_you("%s: the sync changed the own commits of %s; it stays tested" % (
                    f[0], g.batch.rows[f[0]]["branch"]))
    if not members:
        return g.done()
    rows = g.batch.rows
    for m in members:
        m["risk"] = rows[m["id"]].get("risk", "") or "high"
    g.d.update(members=members, base_only=base_only, suite_runs=0, suite_rerun_done=False,
               rechecked=False, relaunched=False, queue=[], old_heads={}, retries={})
    code, out, err = run_script("batch-risk", *[x for m in members for x in (m["branch"], m["risk"])])
    if code == 0:
        if err.strip():
            g.issue("batch-risk.py: %s" % last_line(err))
        kv = dict(line.split(": ", 1) for line in out.splitlines() if ": " in line)
        trims = dict(line.split()[1:3] for line in out.splitlines() if line.startswith("member: "))
        g.d["risk"], simplify = kv.get("risk", "high"), kv.get("simplify", "run")
    else:
        g.issue("batch-risk.py exit %d: %s; every member treated as high" % (code, last_line(err, out)))
        trims, g.d["risk"], simplify = {m["branch"]: "trim" for m in members}, "high", "run"
    above_update = skipped_trims(rows, members)
    for m in members:
        m["trim"] = "skip" if m["id"] in above_update else trims.get(m["branch"], "trim")
    g.log("%s: %s, risk %s, simplify %s" % (g.name, " ".join(
        "%s(%s)" % (m["id"], m["kind"]) for m in members), g.d["risk"], simplify))
    if simplify == "none":
        return launch_suite(g)
    return launch_simplify(g, [(m["branch"], m["trim"]) for m in members])


def skipped_trims(rows, members):
    """Ids of members with an update member above them, directly or through other members."""
    ids = {m["id"] for m in members}
    below = {}
    for m in members:
        seen, todo = set(), [d for d in state.deps(rows[m["id"]]) if d in ids]
        while todo:
            d = todo.pop()
            if d not in seen:
                seen.add(d)
                todo.extend(x for x in state.deps(rows[d]) if x in ids)
        below[m["id"]] = seen
    return {d for m in members if m["kind"] == "update" for d in below[m["id"]]}


def launch_simplify(g, marks):
    ids = {m["branch"]: m["id"] for m in g.d["members"]}
    in_brief = [b for b, _ in marks]
    brief = []
    for i, (b, mark) in enumerate(marks):
        deps = set(state.deps(g.batch.rows[ids[b]]))
        base = [lower for lower in in_brief[:i] if ids[lower] in deps]
        brief.append("%s %s %s%s" % (b, g.checkout(b), mark, " base=" + base[-1] if base else ""))
    return g.action("launch simplify %s %s" % (g.model("simplify", g.d["risk"]), g.report("simplify")),
                    ("simplified", "<report>"), brief)


def record_tips(g):
    for m in g.d["members"]:
        tip = g.tip(m["branch"])
        if tip:
            g.set_row(m["id"], branchTip=tip)
            m["tip"] = tip


def simplified(g, report):
    record_tips(g)
    text = nx.read(report)
    stop = re.search(r"(?m)^\s*(?:- )?simplify-stop: (\S+) (.+)$", text)
    if stop:
        g.needs_you("%s simplify stopped at %s: %s; the batch stays tested" % (g.name, stop.group(1),
                                                                            stop.group(2).strip()))
        return g.done()
    kind = "relaunch" if g.d["relaunched"] else "first"
    marks = g.d.get("range") if kind == "relaunch" else [
        (m["branch"], m["trim"]) for m in g.d["members"]]
    args = [x for b, mark in marks for x in (b, g.checkout(b), "trim" if mark == "trim" else "skip")]
    code, out, err = run_script("simplify-proof", kind, report, *args)
    if code == 0:
        g.log("%s simplify: proof pass" % g.name)
        return launch_suite(g)
    if code == 3 and kind == "first":
        rng = [(line.split()[1], "trim" if line.startswith("rerun ") else "rebase")
               for line in out.splitlines() if line.startswith(("rerun ", "rebase "))]
        g.issue("%s simplify: proof missing (%s); relaunching once" % (
            g.name, ", ".join(line.split()[1] for line in out.splitlines() if line.startswith("missing "))))
        g.d.update(relaunched=True, range=rng)
        return launch_simplify(g, rng)
    missing = [line.split()[1] for line in out.splitlines() if line.startswith("missing ")]
    g.needs_you("%s simplify: no proof for %s; the batch stays tested" % (
        g.name, ", ".join(missing) or last_line(err, out)))
    return g.done()


def launch_suite(g):
    record_tips(g)
    top = g.d["members"][-1].get("tip") or g.tip(g.d["members"][-1]["branch"])
    g.d["suite_tips"] = {m["branch"]: m.get("tip") for m in g.d["members"]}
    g.d["suite_runs"] += 1
    return g.action("launch suite %s %s %s" % (g.model("suite", g.d["risk"]), top, g.report("suite")),
                    ("suited", "<report>"))


def suited(g, report):
    try:
        v = vd.parse(report, "suite")
    except vd.Unparsed as e:
        if not g.d["retries"].get("suite"):
            g.d["retries"]["suite"] = 1
            g.issue("%s suite report unparsed (%s); rerunning once" % (g.name, e))
            g.d["suite_runs"] -= 1
            return launch_suite(g)
        g.needs_you("%s suite report unparsed twice: %s" % (g.name, report))
        return g.done()
    g.log("%s suite: %s" % (g.name, v.word))
    if v.keys.get("environment") == "mismatch":
        g.needs_you("%s suite environment mismatch: install per the Environment section of %s" % (
            g.name, report))
    if v.word == "BLOCKER":
        for m in g.d["members"]:
            g.set_row(m["id"], status="blocked")
        g.needs_you("%s suite BLOCKER: %s" % (g.name, report))
        return g.done()
    if v.word == "FAIL":
        fails = [f.split() for f in v.lists["fail"]]
        if all(c == "environmental" for _, c in fails):
            if g.d["suite_runs"] < 2:
                return launch_suite(g)
            g.issue("%s suite failed environmentally twice" % g.name)
            g.needs_you("%s suite: environmental failure on rerun (%s)" % (g.name, report))
            return g.done()
        for tid, cls in fails:
            if cls in ("stale-test", "impl-defect"):
                code, _, err = run(sys.executable, script("rework.py"), "append", g.project, tid, report, "suite")
                if code != 0:
                    g.issue("rework.py append %s failed: %s" % (tid, last_line(err)))
                    g.needs_you("%s: suite %s, but the Rework section could not be written" % (tid, cls))
            elif cls == "spec-gap":
                g.set_row(tid, status="needs_spec")
        return g.done()
    if g.d["rechecked"]:
        return launch_tech_lead(g)
    return recheck(g)


def recheck(g):
    g.d["rechecked"] = True
    members = g.d["members"]
    g.fresh()
    for i, m in enumerate(members):
        if m["kind"] != "update":
            continue
        pre = g.batch.pre_call(m["id"])
        code, msg = g.sync(m["branch"])
        if code != 0:
            g.needs_you("%s re-check: checkout.py task exit %d: %s; the batch stays tested" % (m["id"], code, msg))
            return g.done()
        g.fresh()
        tip = g.batch.tip(m["id"])
        if tip == g.d["suite_tips"].get(m["branch"]):
            continue
        top = i == len(members) - 1
        if top and batch.own_commits_pass(g.batch, m["id"], pre) and not g.d["suite_rerun_done"]:
            g.d["suite_rerun_done"] = True
            g.log("%s re-check: %s moved at the top; suite once more" % (g.name, m["id"]))
            return launch_suite(g)
        g.needs_you("%s re-check: %s moved since the suite ran; the batch stays tested" % (g.name, m["branch"]))
        return g.done()
    return launch_tech_lead(g)


def launch_tech_lead(g):
    brief = ["batch %s (scratch tech-lead-%s)" % (g.name[len("batch-"):], g.name[len("batch-"):])]
    bases = {b["branch"]: b for b in g.d["base_only"]}
    shown = set()
    for m in g.d["members"]:
        b = bases.get(m["base"])
        if b and b["branch"] not in shown:
            shown.add(b["branch"])
            brief.append("%s %s **base** (open PR #%s, not pushed)" % (b["id"], b["branch"], b["pr"]))
        kind = "update #%s" % m["pr"] if m["kind"] == "update" else "new"
        brief.append("%s %s -> %s %s risk %s" % (m["id"], m["branch"], m["base"], kind, m["risk"]))
    return g.action("launch tech-lead %s %s" % (g.model("tech-lead", g.d["risk"]), g.report("tech-lead")),
                    ("led", "<report>"), brief)


def gh_above(g, branch):
    code, out, _ = run("gh", "pr", "list", "--repo", g.d["repo"], "--base", branch, "--state", "open",
                       "--json", "number,headRefName")
    try:
        return [(p["number"], p["headRefName"]) for p in json.loads(out)] if code == 0 else []
    except (ValueError, KeyError, TypeError):
        return []


def led(g, report):
    try:
        v = vd.parse(report, "tech-lead")
    except vd.Unparsed as e:
        if not g.d["retries"].get("tech-lead"):
            g.d["retries"]["tech-lead"] = 1
            return g.action("continue tech-lead %s %s" % (report, str(e).replace("\n", " ")),
                            ("led", "<report>"))
        g.needs_you("%s tech-lead report unparsed twice: %s" % (g.name, report))
        return g.done()
    members = {m["id"]: m for m in g.d["members"]}
    prs = [p.split() for p in v.lists["pr"]]
    g.log("%s tech-lead: %s%s" % (g.name, v.word, "".join(" #%s" % p[1] for p in prs)))
    cp_heads = {}

    def fn(cp):
        for tid, n, sha, _ in prs:
            entry = cp.setdefault("openPRs", {}).setdefault(n, {})
            cp_heads[n] = entry.get("headSha")
            entry["headSha"] = sha
    if prs:
        try:
            state.update_checkpoint(g.project, fn)
        except (state.StateError, OSError) as e:
            raise Fail(str(e))
        g.d["old_heads"].update(cp_heads)
    for tid, n, _, kind in prs:
        if kind == "new":
            g.set_row(tid, pr=n)
    if v.word == "OPENED":
        for tid in members:
            g.set_row(tid, status="in_review")
    elif v.word == "NEEDS_HUMAN_REVIEW":
        for tid, _, _, kind in prs:
            if kind == "update":
                g.set_row(tid, status="in_review")
        g.needs_you("%s tech-lead NEEDS_HUMAN_REVIEW: see %s" % (g.name, report))
    elif v.word == "NEEDS_SPEC":
        named = [tid for tid in members if any(tid in gap.text for gap in v.gaps)] or list(members)
        for tid in named:
            g.set_row(tid, status="needs_spec")
    else:
        g.needs_you("%s tech-lead %s: see %s" % (g.name, v.word, report))
    bodies(g, v)
    pushed = []
    for tid, n, sha, kind in prs:
        branch = members[tid]["branch"] if tid in members else g.batch.rows[tid]["branch"]
        code, msg = g.sync(branch)
        tip = g.tip(branch)
        if code != 0 or tip != sha:
            g.needs_you("%s: origin's tip of %s not synced (exit %d, tip %s, pushed %s): %s" % (
                tid, branch, code, tip, sha, msg))
        pushed.append((tid, n, sha, kind, branch))
    if v.word not in ("OPENED", "NEEDS_HUMAN_REVIEW") or not pushed:
        return g.done()
    batch_branches = {m["branch"] for m in g.d["members"]}
    for tid, n, sha, kind, branch in pushed:
        if kind != "update":
            continue
        chain, cur = [], branch
        while True:
            above = [b for _, b in gh_above(g, cur) if b not in batch_branches]
            if len(above) != 1:
                break
            chain.append(above[0])
            cur = above[0]
        if chain:
            old = g.d["old_heads"].get(n) or "none"
            flags = "".join(" --pushed %s" % b for _, _, _, _, b in pushed)
            return g.action("rebases update-push %s %s%s %s" % (branch, old, flags, " ".join(chain)))
    if read_babysit(g):
        return g.action("babysit %s" % pushed[0][1])
    if v.word == "OPENED" and nx.max_merge_risk(g.factory) is not None:
        g.d["queue"] = [n for _, n, _, _, _ in pushed]
        return next_pr(g)
    return g.done()


def bodies(g, v):
    retry = []
    for value in v.lists["body"]:
        f = value.split()
        n, kind = f[0], f[1]
        if kind == "rewritten":
            run_script("stale-body", "resolve", g.project, g.d["log"], n, "rewritten")
        elif kind == "saved":
            run_script("stale-body", "resolve", g.project, g.d["log"], n, "superseded")
            retry.append(n)
        else:
            run_script("stale-body", "unsaved", g.project, g.d["log"], n, f[2])
            retry.append(n)
    if retry:
        run_script("stale-body", "check", g.d["repo"], g.project, g.d["log"], *retry)


def read_babysit(g):
    text = nx.read(os.path.join(g.factory, "REPO.md"))
    value = nx.frontmatter_value(text, "babysit")
    if value is None:
        m = re.search(r"(?m)^babysit:(.*)$", text)
        value = nx.unquote(m.group(1)) if m else ""
    return value == "true"


def qualify(g, n, checks):
    cmd = "%s qualify %s %s %s batch %s <gate> %s" % (
        plugin.printed("merge"), shlex.quote(g.d["repo"]), n, shlex.quote(g.project),
        shlex.quote(g.d["log"]), shlex.quote(checks))
    return g.action("qualify " + cmd, ("next",))


def next_pr(g):
    if not g.d["queue"]:
        return g.done()
    n = g.d["queue"][0]
    try:
        required = automerge.require_checks(g.factory)
    except automerge.Usage as e:
        raise Fail(str(e))
    if not required:
        g.d["queue"].pop(0)
        return qualify(g, n, "none")
    cp = state.checkpoint(g.project)
    cmd = plugin.printed("checks-evidence") + " %s %s %s %s" % tuple(map(shlex.quote, (
        g.d["repo"], n, state.recorded_head(cp, n) or "", g.project)))
    return g.action("wait foreground " + cmd, ("checked", "<exit>", "<line>"))


def checked(g, code, line):
    n = g.d["queue"].pop(0)
    return qualify(g, n, "%d:%s" % (code, " ".join(line.split())))


def main(argv):
    if not argv:
        raise Fail(USAGE)
    sub, rest = argv[0], argv[1:]
    if sub == "start" and len(rest) == 4:
        project, log, repo, group = rest
        if not os.path.isabs(project) or not batch.REPO.fullmatch(repo) or not batch.TOKEN.fullmatch(group):
            raise Fail(USAGE)
        return start(project, log, repo, group)
    if len(rest) < 2 or not batch.TOKEN.fullmatch(rest[1]):
        raise Fail(USAGE)
    g = G(rest[0], rest[1])
    if sub in ("simplified", "suited", "led") and len(rest) == 3:
        return {"simplified": simplified, "suited": suited, "led": led}[sub](g, rest[2])
    if sub == "checked" and len(rest) == 4 and re.fullmatch(r"-?[0-9]+", rest[2]):
        return checked(g, int(rest[2]), rest[3])
    if sub == "next" and len(rest) == 2:
        return next_pr(g)
    raise Fail(USAGE)


if __name__ == "__main__":
    try:
        lines = main(sys.argv[1:])
    except Fail as e:
        print("gate.py: %s" % e, file=sys.stderr)
        sys.exit(2)
    print("\n".join(lines))

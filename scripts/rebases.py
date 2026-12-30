#!/usr/bin/env python3
"""Runs manage.md Rebases as a step machine: finds the children, the retarget, the base-behind
checkout, own-commit checks and form choice, the `rebase.py --caller` call and its head record, the
route of its `action:` line, the rebase agent's verdict, the `(rebase)` rework, the `behind:` log
line, and the babysitting step (`babysit-start.py`). The manager launches the rebase agent and makes
the babysitting start each call names; everything else runs here. Stdlib only.

Usage:
  rebases.py start <PROJECT_DIR> <log> <host/owner/repo> <caller> <args>... [--lean]
    update-push <branch> <old|none> [--pushed <branch>]... <child>...
                  a tech-lead update push (gate.py `rebases`): <branch> the pushed branch with open
                  PRs above it, <old> its head before this push. --pushed: each branch of the stack
                  tech-lead pushed, bottom-up (default <branch>); the walk list starts with them.
    fixed       <branch> <old|none>
                  a babysitter FIXED push (babysit.py `rebases`); the children are found with gh.
    automerge   <merged branch> <pin> [--walk]
                  Auto-merge exit 0; the children are found as reconcile.py finds them. --walk: end
                  with `babysit` at the lowest child rebased (outside the open-PR pass and Mode merge).
    reconcile   <pr> <merged branch> <old|none> <child>...      a `rebase-above` line of reconcile.py
    behind      <pr> <branch> <base tip>                         a `behind` line; <base tip> from `base`
    direct      <parent> <old|none> [--in-flight <pr>]... <child>...   any other Rebases run
  rebases.py agent <PROJECT_DIR> <key> <report> [--retry]
  <log> the current run log; each line this script logs is appended as `HH:MM <line>`.
  --lean: a lean pass; a one-PR rebase agent launch whose model resolves to opus is deferred.

State: <FACTORY_DIR>/<worktreeRoot>/.rebases-<project slug>-<key>.json, written by every call that
prints a `then:` line. <key> is printed in that line.

start, per caller. update-push, fixed, direct, reconcile with old `none`: no rebase.py call; the
rebase agent for the whole stack. automerge and reconcile first retarget the lowest child
(`pr.py base <repo> <lowest child PR> <baseBranch>`; a failure logs an `issue:` and the run goes on).
behind: the row's pre-call record, `checkout.py task`, and the own-commit check (batch.py); a
non-zero exit or a failed check is an `issue:` and a needs-you line, and no rebase.py call. Then
`git rev-list --merges origin/<baseBranch>..<branch>` in the task checkout: a merge commit is the
merge form (no rebase.py call; the rebase agent in case base-behind-merge with the tip as expected
tip); none is `rebase.py --caller behind <baseBranch> fork --expect <tip> <branch>`. No children (and
for automerge, none found) ends with done. Every other start runs `rebase.py --caller <caller>`,
records each pushed tip, writes openPRs.<pr>.headSha for each `head of <child> not recorded` stderr
line, and routes its `action:` line:
  babysit-start          the babysitting step
  bookkeeping            the bookkeeping, then the babysitting step
  resync <branch>        checkout.py task with the pre-call record and own-commit check again; a
                         failure is an `issue:` and a needs-you line for that task only
  rebase-agent from <c>  the rebase agent, case conflict, from <c>
  rebase-agent whole-stack   the rebase agent, case base-mismatch; for behind, base-behind-mismatch
  rebase-agent one-pr <b>    the rebase agent, case base-behind-conflict
  needs-you              a needs-you line quoting the script's output
A one-PR launch (base-behind-*) in a --lean start whose model (model.py rebase <row risk>) is opus is
not made: `lean: deferred <id> rebase (opus)` is logged and the run ends.

agent (verdict.py rebase): each `pushed: <branch> <sha>` is recorded as that branch's PR headSha. An
unparsed report gets one `continue rebase`, then a needs-you line. behind: DONE with a pushed line for
the branch is the resync; ABORTED writes a `(rebase)` Rework section (Required fixes: merge
origin/<baseBranch> into the branch) and sets the row to rework, reworkCount unchanged, unless the
ticket already has two `(rebase)` Reworks, which is a needs-you human-stop; anything else is a
needs-you line. Other callers: a word other than DONE is a needs-you line; after DONE and ABORTED the
bookkeeping; then the babysitting step.

Bookkeeping: `stack.py <repo> <PROJECT_DIR> <base> <pr>...` repairs the PR bases and stack footers of the
whole stack, read from the open PRs' bases: from the lowest child down to the PR not based on another
open PR's branch, and up from there. <base> is that lowest PR's base, or baseBranch when it is still the
merged branch. A failed read, two PRs on one branch, and each `failed:` line are an `issue:`, and the run
goes on.

behind: every run that made a rebase.py call or used the merge form logs the line
`reconcile.py behind <PROJECT_DIR> <pr> exit <code>|merge <result> <base tip>` prints, once its
outcome is known; <result> is pushed, aborted, deferred, or failed.

Babysitting step: update-push (the --pushed branches, then the children rebased), fixed (the branch,
then the children rebased), direct and reconcile (the children rebased, as caller direct, only when
at least one was): `babysit-start.py <P> <caller> [--in-flight <pr>]... <branch>=<sha>...`, each sha
the last tip recorded. The children rebased are those with a recorded new tip, bottom-up, up to the
first without one. Exit 0 `start #<pr> ...` is `babysit <pr>`; `skip:` is done; any other exit is an
`issue:` and a needs-you line naming the walk list. automerge with --walk: `babysit` at the lowest
child when it was rebased. behind: none.

Stdout: zero or more `needs-you: <text>` lines, then one action line, then a `then:` line unless the
action ends the run:
  action: launch rebase <model> <report>     with `brief: <key>: <value>` lines: case, parent,
                                             old-tip, merged, children, expected-tip, script (one
                                             per rebase.py stdout line)
  action: continue rebase <report> <reason>  resume the agent with the unparsed-report message
  action: babysit <pr>                       Mode babysit's start call; ends the run
  action: done                               ends the run
Exit 0 whenever an action is printed. Exit 2: usage, no state file, an unreadable REPO.md, graph,
or checkpoint, a failed gh read, a failed graph.py set; stderr says why.
"""
import datetime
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
import batch  # noqa: E402
import ghapi  # noqa: E402
import link  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import reconcile  # noqa: E402
import rework  # noqa: E402
import state  # noqa: E402
import verdict as vd  # noqa: E402

USAGE = ("usage: rebases.py start <PROJECT_DIR> <log> <host/owner/repo> <caller> <args>... [--lean]\n"
         "       rebases.py agent <PROJECT_DIR> <key> <report> [--retry]")
SHA = re.compile(r"[0-9a-f]{7,40}")
BRANCH = re.compile(r"[A-Za-z0-9._/-]+")
PR = re.compile(r"[1-9][0-9]*")
REBASE_TIMEOUT = 900
CMD_TIMEOUT = 600
CALLERS = ("update-push", "fixed", "automerge", "reconcile", "behind", "direct")


class Fail(Exception):
    pass


def script(name):
    return os.path.join(HERE, name)


def run_script(name, *args, timeout=CMD_TIMEOUT):
    try:
        cmd = plugin.script_cmd(name, *args)
    except FileNotFoundError as e:
        return 1, "", "no script named %s" % e
    return run(*cmd, timeout=timeout)


def run(*cmd, timeout=CMD_TIMEOUT):
    try:
        done = subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)
    return done.returncode, done.stdout, done.stderr


def lines_of(text):
    return [line for line in text.splitlines() if line.strip()]


class R:
    """One Rebases run's state and output."""

    def __init__(self, project, data):
        self.project = os.path.realpath(project)
        self.factory = os.path.realpath(os.path.join(self.project, "..", ".."))
        try:
            repo = link.read_repo_md(self.factory, ("baseBranch", "worktreeRoot"))
        except link.Exit as e:
            raise Fail(str(e))
        self.base, self.root = repo.get("baseBranch", ""), repo.get("worktreeRoot", "")
        if not self.base or not self.root:
            raise Fail("REPO.md needs baseBranch and worktreeRoot")
        self.d = data
        self.out = []

    @classmethod
    def load(cls, project, key):
        r = cls(project, {})
        try:
            with open(r.state_path(key)) as f:
                r.d = json.load(f)
        except FileNotFoundError:
            raise Fail("no Rebases state for key %s: run rebases.py start first" % key)
        except (OSError, ValueError) as e:
            raise Fail("unreadable Rebases state %s: %s" % (r.state_path(key), e))
        return r

    def state_path(self, key):
        return os.path.join(self.factory, self.root, ".rebases-%s-%s.json" % (
            os.path.basename(self.project), key))

    def save(self):
        path = self.state_path(self.d["key"])
        folder = os.path.dirname(path)
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".rebases-", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(self.d, f, indent=2, sort_keys=True)
        os.replace(tmp, path)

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
        self.out.append("action: " + text)
        self.out.extend("brief: " + b for b in brief)
        if then:
            self.save()
            self.out.append("then: python3 %s %s %s %s%s" % (
                shlex.quote(script("rebases.py")), then[0], shlex.quote(self.project),
                self.d["key"], "".join(" " + t for t in then[1:])))
        return self.out

    def done(self):
        return self.action("done")

    # state helpers --------------------------------------------------------------------------
    def rows(self):
        try:
            return state.graph(self.project)[1]
        except Exception as e:  # mdtable.TableError, OSError
            raise Fail("TASK-GRAPH.md unreadable: %s" % e)

    def row_by_branch(self, branch):
        hits = [r for r in self.rows() if r.get("branch") == branch]
        return hits[0] if len(hits) == 1 else None

    def pr_of(self, branch):
        if branch in self.d.get("prs", {}):
            return self.d["prs"][branch]
        row = self.row_by_branch(branch)
        n = (row or {}).get("pr", "").lstrip("#")
        return n if PR.fullmatch(n) else None

    def recorded(self, branch):
        n = self.pr_of(branch)
        if n is None:
            return None
        try:
            return state.recorded_head(state.checkpoint(self.project), n)
        except (state.StateError, OSError) as e:
            raise Fail(str(e))

    def record(self, branch, sha):
        self.d["tips"][branch] = sha
        n = self.pr_of(branch)
        if n is None:
            self.issue("rebase: no PR known for %s; its head %s is not recorded" % (branch, sha))
            return

        def fn(cp):
            entry = cp.setdefault("openPRs", {}).setdefault(n, {})
            if not isinstance(entry, dict):
                raise state.StateError("checkpoint.json openPRs.%s is not an object" % n)
            entry["headSha"] = sha
        try:
            state.update_checkpoint(self.project, fn)
        except (state.StateError, OSError) as e:
            raise Fail(str(e))

    def open_prs(self):
        try:
            prs = {str(p["number"]): p for p in ghapi.list_prs(self.d["repo"], "open", 200)}
        except (ghapi.GhError, ValueError) as e:
            raise Fail(str(e))
        self.d["prs"] = {p["headRefName"]: n for n, p in prs.items()}
        return prs

    def model(self, risk):
        code, out, err = run(sys.executable, script("model.py"), self.project, "rebase", risk or "standard")
        m = re.match(r"model: (\S+)", out)
        if code != 0 or not m:
            raise Fail("model.py rebase %s failed: %s" % (risk, err.strip()))
        return m.group(1)

    def report(self):
        reports = os.path.join(self.project, "reports")
        n = max((n for n, _, _ in nx.numbered(reports, "rebase-%s" % self.d["key"])), default=0) + 1
        return os.path.join(reports, "rebase-%s-%d.md" % (self.d["key"], n))

    def checkout(self, branch):
        return os.path.join(self.factory, self.root, branch)


def key_for(caller, branch):
    return "%s-%s" % (caller, re.sub(r"[^A-Za-z0-9._-]", "-", branch))


# ---------------------------------------------------------------------------------------------
def parse_start(args):
    if not args or args[0] not in CALLERS:
        raise Fail(USAGE)
    caller, rest = args[0], args[1:]
    flags = {"lean": False, "walk": False, "pushed": [], "in_flight": []}
    pos, i = [], 0
    while i < len(rest):
        a = rest[i]
        if a == "--lean":
            flags["lean"] = True
        elif a == "--walk" and caller == "automerge":
            flags["walk"] = True
        elif a in ("--pushed", "--in-flight") and i + 1 < len(rest):
            ok = caller == "update-push" if a == "--pushed" else caller == "direct"
            value = rest[i + 1]
            if not ok or not (BRANCH.fullmatch(value) if a == "--pushed" else PR.fullmatch(value)):
                raise Fail(USAGE)
            flags["pushed" if a == "--pushed" else "in_flight"].append(value)
            i += 1
        elif a.startswith("--"):
            raise Fail(USAGE)
        else:
            pos.append(a)
        i += 1
    need = {"update-push": 2, "fixed": 2, "automerge": 2, "reconcile": 3, "behind": 3, "direct": 2}[caller]
    exact = caller in ("fixed", "automerge", "behind")
    if len(pos) < need or (exact and len(pos) != need):
        raise Fail(USAGE)
    return caller, pos, flags


def old_ok(value):
    return value == "none" or SHA.fullmatch(value)


def start(project, log, repo, args):
    caller, pos, flags = parse_start(args)
    if caller == "behind":
        n, branch, tip = pos
        if not PR.fullmatch(n) or not BRANCH.fullmatch(branch) or not SHA.fullmatch(tip):
            raise Fail(USAGE)
        key = key_for(caller, branch)
    else:
        if caller == "reconcile":
            pos = pos[1:]
        anchor, old = pos[0], pos[1]
        if not BRANCH.fullmatch(anchor) or not (old_ok(old) or caller == "automerge" and SHA.fullmatch(old)):
            raise Fail(USAGE)
        key = key_for(caller, anchor)
    r = R(project, {"log": log, "repo": repo, "caller": caller, "key": key, "lean": flags["lean"],
                    "walk": flags["walk"], "in_flight": flags["in_flight"], "tips": {}, "prs": {},
                    "retried": False})
    if caller == "behind":
        return start_behind(r, *pos)
    prs = r.open_prs()
    if caller == "update-push":
        parent, old, children = pos[0], pos[1], pos[2:]
        r.d["pushed"] = flags["pushed"] or [parent]
        merged = None
    elif caller == "fixed":
        parent, old = pos
        children, merged = chain_above(r, prs, parent), None
        if children is None:
            r.needs_you("%s FIXED: more than one open PR is stacked on a branch above it; rebase by hand" % parent)
            return r.done()
    elif caller == "automerge":
        merged, old = pos
        parent = r.base
        row = r.row_by_branch(merged)
        children = reconcile.children_of(row["id"], merged, r.base, r.rows(), prs) if row else []
    elif caller == "reconcile":
        merged, old, children = pos[0], pos[1], pos[2:]
        parent = r.base
    else:
        parent, old, children = pos[0], pos[1], pos[2:]
        merged = None
    for c in children:
        if not BRANCH.fullmatch(c):
            raise Fail(USAGE)
    r.d.update(parent=parent, old=old, merged=merged, children=children)
    if not children:
        return r.done()
    if old == "none":
        return launch(r, "whole-stack", [])
    if merged:
        lowest = r.pr_of(children[0])
        code, out, err = run_script("pr", "base", repo, lowest or "", r.base)
        if code != 0 or "failed:" in out:
            r.issue("rebase: retarget of #%s to %s failed: %s" % (
                lowest, r.base, (lines_of(err + out) or ["exit %d" % code])[-1]))
    cmd = [r.project, "--caller", caller, parent, old]
    if merged:
        cmd += ["--merged", merged]
    return rebase_sh(r, cmd + children)


def chain_above(r, prs, branch):
    chain, cur = [], branch
    while True:
        above = [p["headRefName"] for p in prs.values() if p.get("baseRefName") == cur]
        if len(above) > 1:
            return None
        if not above or above[0] in chain:
            return chain
        chain.append(above[0])
        cur = above[0]


def task_sync(r, branch):
    """checkout.py task with the pre-call record and own-commit check; an error text, or None."""
    try:
        gate = batch.Gate(r.project, "none")
    except batch.Fail as e:
        return str(e)
    row = next((i for i, x in gate.rows.items() if x.get("branch") == branch), None)
    if row is None:
        return "no graph row has branch %s" % branch
    pre = gate.pre_call(row)
    code, out, err = run_script("checkout", "task", r.project, branch)
    if code != 0:
        return "checkout.py task exit %d: %s" % (code, (lines_of(err + out) or [""])[-1])
    try:
        gate = batch.Gate(r.project, "none")
    except batch.Fail as e:
        return str(e)
    if not batch.own_commits_pass(gate, row, pre):
        return "the own-commit check failed: the local branch holds commits origin lacks"
    return None


def start_behind(r, n, branch, base_tip):
    r.d.update(pr=n, branch=branch, base_tip=base_tip, parent=r.base, old="fork", merged=None,
               children=[branch], prs={branch: n})
    err = task_sync(r, branch)
    if err:
        r.issue("#%s base-behind: %s" % (n, err))
        r.needs_you("#%s base-behind rebase not run: %s" % (n, err))
        return r.done()
    path = r.checkout(branch)
    tip = batch.git(path, "rev-parse", "--verify", "-q", "refs/heads/" + branch)
    merges = batch.git(path, "rev-list", "--merges", "refs/remotes/origin/%s..refs/heads/%s" % (r.base, branch))
    tip = tip.decode().strip() if tip is not None else ""
    if not SHA.fullmatch(tip) or merges is None:
        r.issue("#%s base-behind: could not read %s's tip or history" % (n, branch))
        r.needs_you("#%s base-behind rebase not run: could not read %s's tip or history" % (n, branch))
        return r.done()
    r.d["expected"] = tip
    if merges.decode().strip():
        r.d["call"] = "merge"
        return launch(r, "base-behind-merge", [])
    r.d["call"] = None
    return rebase_sh(r, [r.project, "--caller", "behind", r.base, "fork", "--expect", tip, branch])


def rebase_sh(r, args):
    code, out, err = run_script("rebase", *args, timeout=REBASE_TIMEOUT)
    r.d["call"] = "exit %d" % code
    stdout = lines_of(out)
    r.d["script"] = [line for line in stdout if not line.startswith("action: ")]
    for line in stdout:
        m = re.match(r"pushed (\S+) ([0-9a-f]{7,40}) from ", line)
        if m:
            r.d["tips"][m.group(1)] = m.group(2)
    for line in lines_of(err):
        m = re.match(r"rebase\.(?:sh|py): head of (\S+) not recorded", line)
        if m and m.group(1) in r.d["tips"]:
            r.record(m.group(1), r.d["tips"][m.group(1)])
    act = next((line[len("action: "):] for line in reversed(stdout) if line.startswith("action: ")), "needs-you")
    word = act.partition(" ")[0]
    if word == "babysit-start":
        return babysit_step(r)
    if word == "bookkeeping":
        bookkeeping(r)
        return babysit_step(r)
    if word == "resync":
        return resync(r)
    if act.startswith("rebase-agent from "):
        return launch(r, "conflict", r.d["script"], start_at=act.split()[-1])
    if act == "rebase-agent whole-stack":
        return launch(r, "base-behind-mismatch" if r.d["caller"] == "behind" else "base-mismatch", r.d["script"])
    if act.startswith("rebase-agent one-pr "):
        return launch(r, "base-behind-conflict", r.d["script"])
    text = "; ".join(r.d["script"]) or (lines_of(err) or ["no output"])[-1]
    r.needs_you("rebase %s %s stopped (%s): %s" % (r.d["caller"], " ".join(r.d["children"]), r.d["call"], text))
    if r.d["caller"] == "behind":
        behind_line(r, "failed")
    return r.done()


def whole_stack(r):
    """(base, PR numbers bottom-up) of the stack the children are in, as GitHub's open PRs have it."""
    by_head = {p["headRefName"]: p for p in r.open_prs().values()}
    bottom, seen = r.d["children"][0], set()
    if bottom not in by_head:
        raise Fail("no open PR for %s" % bottom)
    while by_head[bottom]["baseRefName"] in by_head and bottom not in seen:
        seen.add(bottom)
        bottom = by_head[bottom]["baseRefName"]
    above = chain_above(r, by_head, bottom)
    if above is None or bottom in seen:
        raise Fail("the open PRs around %s are not one line" % bottom)
    base = by_head[bottom]["baseRefName"]
    return r.base if base == r.d.get("merged") else base, [str(by_head[b]["number"]) for b in [bottom] + above]


def bookkeeping(r):
    try:
        base, prs = whole_stack(r)
    except Fail as e:
        r.issue("rebase bookkeeping: %s" % e)
        return
    code, out, err = run_script("stack", r.d["repo"], r.project, base, *prs)
    failed = [line for line in lines_of(out) if line.startswith("failed: ")]
    if code and not failed:
        failed = [(lines_of(err + out) or ["exit %d" % code])[0]]
    for line in failed:
        r.issue("rebase bookkeeping: " + line)


def launch(r, case, script_lines, start_at=None):
    one_pr = case.startswith("base-behind")
    risks = [(r.row_by_branch(c) or {}).get("risk", "") for c in r.d["children"]]
    risk = "high" if "high" in risks else "standard" if "standard" in risks or not risks else "low"
    model = r.model(risk)
    if one_pr and r.d["lean"] and model == "opus":
        rid = (r.row_by_branch(r.d["branch"]) or {}).get("id", "#" + r.d["pr"])
        r.log("lean: deferred %s rebase (%s)" % (rid, model))
        behind_line(r, "deferred")
        return r.done()
    r.d["case"] = case
    children = r.d["children"]
    if start_at and start_at in children:
        children = children[children.index(start_at):]
    brief = ["case: %s" % case, "parent: %s" % r.d["parent"]]
    if not one_pr:
        brief.append("old-tip: %s" % ("unknown" if r.d["old"] == "none" else r.d["old"]))
    if r.d.get("merged"):
        brief.append("merged: %s" % r.d["merged"])
    brief.append("children: %s" % " ".join(children))
    if case == "base-behind-merge":
        brief.append("expected-tip: %s" % r.d["expected"])
    brief += ["script: %s" % line for line in script_lines]
    return r.action("launch rebase %s %s" % (model, r.report()), ("agent", "<report>"), brief)


def resync(r):
    branch = r.d["children"][0]
    err = task_sync(r, branch)
    if err:
        r.issue("#%s resync: %s" % (r.d["pr"], err))
        r.needs_you("#%s resync after the base-behind rebase: %s" % (r.d["pr"], err))
    behind_line(r, "pushed")
    return r.done()


def behind_line(r, result):
    call = r.d.get("call") or "merge"
    parts = call.split() if call.startswith("exit ") else ["merge"]
    code, out, err = run(sys.executable, script("reconcile.py"), "behind", r.project, r.d["pr"], *parts,
                         result, r.d["base_tip"])
    if code == 0 and out.strip():
        r.log(out.strip())
    else:
        r.issue("reconcile.py behind exit %d: %s" % (code, err.strip()))


# ---------------------------------------------------------------------------------------------
def agent(r, report, retry):
    try:
        v = vd.parse(report, "rebase")
    except vd.Unparsed as e:
        if not retry:
            return r.action("continue rebase %s %s" % (report, str(e).replace("\n", " ")),
                            ("agent", "<report>", "--retry"))
        r.issue("rebase agent report %s unparsed: %s" % (report, e))
        r.needs_you("rebase %s: the agent's report %s could not be read" % (" ".join(r.d["children"]), report))
        if r.d["caller"] == "behind":
            behind_line(r, "failed")
        return r.done()
    for value in v.lists["pushed"]:
        branch, sha = value.split()
        r.record(branch, sha)
    if r.d["caller"] == "behind":
        branch = r.d["branch"]
        if v.word == "DONE" and branch in r.d["tips"]:
            return resync(r)
        if v.word == "ABORTED":
            return rebase_rework(r, report)
        r.needs_you("#%s base-behind rebase %s: %s; script: %s; report %s" % (
            r.d["pr"], v.word.lower(), v.keys.get("reason", "no tip reported"),
            "; ".join(r.d.get("script", [])) or "none", report))
        behind_line(r, "failed")
        return r.done()
    if v.word != "DONE":
        r.needs_you("rebase %s %s at %s: %s; report %s" % (
            r.d["caller"], v.word.lower(), v.keys.get("at", "?"), v.keys.get("reason", ""), report))
    if v.word != "FAILED":
        bookkeeping(r)
    return babysit_step(r)


def rebase_rework(r, report):
    row = r.row_by_branch(r.d["branch"])
    if row is None:
        raise Fail("no graph row has branch %s" % r.d["branch"])
    ticket = os.path.join(r.project, row.get("ticket", ""))
    try:
        with open(ticket, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        raise Fail("ticket %s: %s" % (ticket, e))
    secs = rework.rework_sections(text)
    if sum(1 for s in secs if s[2] == "rebase") >= 2:
        r.needs_you("%s #%s: a third (rebase) rework, the cap's human-stop; report %s" % (
            row["id"], r.d["pr"], report))
        behind_line(r, "failed")
        return r.done()
    n = len(secs) + 1
    section = "\n".join([
        "## Rework %d - %s (rebase)" % (n, datetime.date.today().isoformat()),
        "Source: reports/%s; passed tips: none; bounced tip: %s" % (os.path.basename(report), r.d["expected"]),
        "",
        "### Required fixes",
        "- [ ] Merge `origin/%s` into `%s` as a merge commit, resolve the conflicts, fix what the base "
        "change broke, and run the tests. The PR is open: never rebase or force-push the branch."
        % (r.base, r.d["branch"]),
    ])
    with open(ticket, "w", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + "\n\n" + section + "\n")
    code, _, err = run_script("graph", os.path.join(r.project, "TASK-GRAPH.md"), "set",
                       row["id"], "status=rework")
    if code != 0:
        raise Fail("graph.py set %s failed: %s" % (row["id"], err.strip()))
    r.log("%s #%s: (rebase) rework %d set; the base-behind conflict needs a merge" % (row["id"], r.d["pr"], n))
    behind_line(r, "aborted")
    return r.done()


def babysit_step(r):
    caller, children = r.d["caller"], r.d["children"]
    rebased = []
    for c in children:
        if c not in r.d["tips"]:
            break
        rebased.append(c)
    if caller == "automerge":
        n = r.pr_of(rebased[0]) if rebased and r.d["walk"] else None
        return r.action("babysit %s" % n) if n else r.done()
    if caller == "behind":
        return r.done()
    if caller == "update-push":
        walk, as_caller = r.d["pushed"] + rebased, "update-push"
    elif caller == "fixed":
        walk, as_caller = [r.d["parent"]] + rebased, "fixed"
    else:
        if not rebased:
            return r.done()
        walk, as_caller = rebased, "direct"
    entries, seen = [], set()
    for b in walk:
        if b in seen:
            continue
        seen.add(b)
        sha = r.d["tips"].get(b) or r.recorded(b)
        if not sha:
            r.issue("rebase babysitting: no recorded head for %s" % b)
            r.needs_you("babysitting not started for %s: no recorded head for %s" % (" ".join(walk), b))
            return r.done()
        entries.append("%s=%s" % (b, sha))
    flight = [a for n in r.d["in_flight"] for a in ("--in-flight", n)] if as_caller == "direct" else []
    code, out, err = run_script("babysit-start", r.project, as_caller, *flight, *entries)
    m = re.match(r"start #(\d+) ", out)
    if code == 0 and m:
        return r.action("babysit %s" % m.group(1))
    if code == 0 and out.startswith("skip:"):
        r.log("rebase babysitting: %s" % out.strip())
        return r.done()
    text = "; ".join(lines_of(out + err)) or "exit %d" % code
    r.issue("babysit-start.py exit %d: %s" % (code, text))
    prs = " ".join("#%s" % (r.pr_of(b) or b) for b in walk)
    r.needs_you("babysitting not started for %s: babysit-start.py exit %d: %s" % (prs, code, text))
    return r.done()


def main(argv):
    try:
        if len(argv) >= 5 and argv[0] == "start" and "/" in argv[3]:
            out = start(argv[1], argv[2], argv[3], argv[4:])
        elif len(argv) in (4, 5) and argv[0] == "agent" and argv[4:] in ([], ["--retry"]):
            out = agent(R.load(argv[1], argv[2]), argv[3], bool(argv[4:]))
        else:
            raise Fail(USAGE)
    except Fail as e:
        print("rebases.py: %s" % e, file=sys.stderr)
        return 2
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Decides Batch gate step 1 (scripts/gate.py start): which `tested` tasks to sync, the recorded heads to fill, the
own-commit check around each sync, and which tasks join the batch as new or update, are skipped, are
base-only branches, or leave. Stdlib only. The manager calls `order` once per gate, runs
`checkout.sh task` for each `sync` line, then calls `members`.

Usage:
  batch.py order <PROJECT_DIR> <host/owner/repo> <group>
  batch.py members <PROJECT_DIR> <group> [--synced <id>]... [--stopped <id>]...

<PROJECT_DIR> is an absolute path; FACTORY_DIR is realpath <PROJECT_DIR>/../.., whose REPO.md gives
baseBranch and worktreeRoot (top-level scalars, the link.py reader); the project slug is the last
segment of <PROJECT_DIR>. <group> is `none` (rows whose milestone is `none`) or a milestone id.
The graph and checkpoint are read through state.py.

Terms:
  candidate  a TASK-GRAPH.md row of the group with status `tested`.
  open PR    a row whose `pr` cell is non-empty (a positive integer) and whose status is not
             `integrated`.
  bottom-up  an order in which every candidate comes after each candidate it reaches through
             dependsOn (through any row), ties by id (digit runs compared as numbers).
  dep ids    of a candidate: the candidates it depends on directly or through other candidates (a
             non-candidate ends the chain), bottom-up.
  sync ids   the candidates with an open PR; both sub-commands compute them with one function.
  tip        `git -C <FACTORY_DIR>/<worktreeRoot>/<branch> rev-parse --verify refs/heads/<branch>`.
  head       state.recorded_head for the row's PR; compared to a tip as exact text.
  own-commit list  the first fields of `git log -p --reverse origin/<branch>..<branch>` piped to
             `git patch-id --stable`, run in the task checkout.

Sync record: <FACTORY_DIR>/<worktreeRoot>/.batch-sync-<slug>.json, {"sync": {<id>: record}}, one
record per sync id: {"branch": <branch>, "case": "absent"} (no task checkout), "no-origin" (a
checkout without an origin/<branch> ref), or "origin" with "tip" and "commits" (the own-commit list),
or with "error" when taking them failed. `order` writes it atomically (a temp file in the same
directory, then a rename), creating worktreeRoot when absent; `members` only reads it.

order: writes the sync record first (a failed write is exit 2 before any gh call). Then, for each
open-PR row a candidate reaches through dependsOn and each open-PR candidate, in bottom-up order over
those rows, whose checkpoint entry has no `headSha` key, it calls
`gh pr view <pr> --repo <host/owner/repo> --json headRefOid,state`; when `state` is `OPEN` and
`headRefOid` is a 40-hex SHA, the head is written with state.update_checkpoint (one write for all
fills, every other key kept). A present `headSha` is never read from gh or overwritten. A PR not OPEN
or a failed gh call leaves the head absent and writes one stderr line; the exit code stays 0.
stdout:
  filled #<pr> <sha>                one per head written
  sync <id> <branch> [<dep id>...]  one per sync id, bottom-up: run checkout.sh task on it, unless a
                                    dep id names a stopped task (then skip the line and pass the id in
                                    neither flag); pass every other sync id as --synced (exit 0) or
                                    --stopped (non-zero exit)
  none                              the group has no candidate

members: writes nothing and calls no gh. Before anything prints, the hand-off check, each a failure
naming the id or file on stderr: a sync id named by neither flag unless one of its dep ids is
--stopped; an id named by both flags; a flag id that is not a sync id; a --synced id with a --stopped
dep id; a sync record that is missing, unreadable, or whose ids or branches differ from the sync ids
and their branches. Then it walks the candidates bottom-up and prints one line each, each base-only
line before the first update line that needs it, then the batch line:
  skip <id> #<pr>                    set in_review; nothing runs for it
  new <id> <branch> <base>
  update <id> <branch> <base> #<pr>
  base-only <id> <branch> #<pr>      a dependency an update needs as its base; not a member
  leave <id> <reason>                stopped | own-commits | dep-stopped <id> | dep-status <id> <status>
                                     | dep-moved <id> | dep-open <id>
  batch: <first id>-<last id> <id>...   the members (new and update), bottom-up; or `batch: none`
Rules, per candidate, first match:
  1. A --stopped id: `leave stopped`.
  2. A dep id that left `stopped` or `own-commits`: `leave dep-stopped <lowest such id>`.
  3. No tip (no task checkout, or rev-parse fails): `leave stopped` and a stderr line.
  4. A --synced id failing the own-commit check: `leave own-commits` and a stderr line. No check when
     the record's case is absent or no-origin, or the tip equals the record's tip or the head. Else
     the list taken now (against the checkout's current origin/<branch>) must equal the record's;
     an `error` record or a failed command fails.
  5. No open PR: `new` when every dependency is integrated or a member; else, for the first other
     dependency by id, `leave dep-open <dep>` when it is in_review or awaiting_merge, else
     `leave dep-status <dep> <status>`.
  6. Tip differs from the head (no head differs): `update` when every dependency is integrated, a
     member, or base-only: in_review or awaiting_merge with an open PR, its tip equal to its head,
     and no dependency of its own a member. Else, for the first other dependency by id: in_review or
     awaiting_merge with no head or a tip other than it gives `dep-moved`; in_review or
     awaiting_merge with an equal tip (so a member under it) gives `dep-open`; any other `dep-status`.
  7. Tip equals the head: `skip` when every dependency is integrated, a candidate (any outcome), or
     in_review or awaiting_merge with an open PR whose head equals its tip. Else `dep-moved` or
     `dep-status` as in 6.
  A candidate printed `skip` counts as in_review for every candidate above it. A dependency with no
  graph row has status `missing`. <base> is the branch of the dependency that is a member or
  base-only and comes last bottom-up, else baseBranch. A base-only line prints once.

Exits (both): 0 decided (also for `none` and `batch: none`); 2 usage, or a state the script cannot
read (malformed TASK-GRAPH.md, checkpoint.json, or REPO.md; a missing column; a duplicate id; a pr
cell that is not a positive integer or a bad branch on a row it reads; a dependency cycle among the
rows candidates reach, naming the ids; a failed write; a failed hand-off check), with nothing on
stdout and the reason on stderr. The caller treats exit 2 as a stop of the whole gate. git is run
only as rev-parse, log, and patch-id, so no ref moves.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import link  # noqa: E402
import mdtable  # noqa: E402
import state  # noqa: E402

USAGE = ("usage: batch.py order <PROJECT_DIR> <host/owner/repo> <group>\n"
         "       batch.py members <PROJECT_DIR> <group> [--synced <id>]... [--stopped <id>]...")
GIT_TIMEOUT = 120
GH_TIMEOUT = 60
COLUMNS = ("id", "milestone", "status", "branch", "pr", "dependsOn")
WAITING = ("in_review", "awaiting_merge")
MEMBER = ("new", "update")
STOPS = ("stopped", "own-commits")
SHA = re.compile(r"[0-9a-f]{40}")
PR = re.compile(r"[1-9][0-9]*")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
BRANCH = re.compile(r"(?!.*\.\.)(?!.*//)[A-Za-z0-9_][A-Za-z0-9._/-]*(?<![/.])")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]+)?/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


class Fail(Exception):
    """Exit 2 with this message on stderr."""


def natural(text):
    return [int(t) if t.isdigit() else t for t in re.split(r"([0-9]+)", text)]


def warn(message):
    print("batch.py: %s" % message, file=sys.stderr)


def git(path, *args, data=None):
    """stdout bytes of one git call in path, or None when it fails."""
    try:
        done = subprocess.run(["git", "-C", path, *args], input=data, capture_output=True,
                              timeout=GIT_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def own_commits(path, branch):
    log = git(path, "log", "-p", "--no-color", "--reverse",
              "refs/remotes/origin/%s..refs/heads/%s" % (branch, branch))
    if log is None:
        return None
    ids = git(path, "patch-id", "--stable", data=log)
    return None if ids is None else [line.split()[0] for line in ids.decode().splitlines() if line]


class Gate:
    def __init__(self, project, group):
        self.project = project
        self.factory = os.path.realpath(os.path.join(project, "..", ".."))
        try:
            repo = link.read_repo_md(self.factory, ("baseBranch", "worktreeRoot"))
        except link.Exit as e:
            raise Fail(str(e))
        self.base, self.root = repo.get("baseBranch", ""), repo.get("worktreeRoot", "")
        if not self.base or not self.root:
            raise Fail("REPO.md needs baseBranch and worktreeRoot")
        self.record_path = os.path.join(self.factory, self.root,
                                        ".batch-sync-%s.json" % os.path.basename(project))
        self.rows = self._read_rows()
        self.cp = self._read_checkpoint()
        self.candidates = {i for i, r in self.rows.items()
                           if r["milestone"] == group and r["status"] == "tested"}
        self.reach = self._closure()
        for i in self.reach:
            self._check_row(self.rows[i])
        self.order = self._bottom_up(self.candidates)
        self.everything = self._bottom_up(self.reach)
        self.chain = {}
        for c in self.order:
            found = set()
            for d in state.deps(self.rows[c]):
                if d in self.candidates:
                    found |= {d, *self.chain[d]}
            self.chain[c] = [d for d in self.order if d in found]
        self.sync = [c for c in self.order if self.open_pr(c)]
        self._tips = {}

    def _read_rows(self):
        try:
            cols, rows = state.graph(self.project)
        except (mdtable.TableError, OSError) as e:
            raise Fail(str(e))
        if rows and not set(COLUMNS) <= set(cols):
            raise Fail("TASK-GRAPH.md lacks a column of: %s" % " ".join(COLUMNS))
        out = {}
        for r in rows:
            if r["id"] in out:
                raise Fail("TASK-GRAPH.md: duplicate id %s" % r["id"])
            out[r["id"]] = r
        return out

    def _read_checkpoint(self):
        try:
            cp = state.checkpoint(self.project)
        except (state.StateError, OSError) as e:
            raise Fail(str(e))
        prs = cp.get("openPRs", {})
        if not isinstance(prs, dict) or not all(isinstance(v, dict) for v in prs.values()):
            raise Fail("checkpoint.json: openPRs is not an object of objects")
        return cp

    def _check_row(self, row):
        if row["pr"] and not PR.fullmatch(row["pr"]):
            raise Fail("TASK-GRAPH.md %s: pr %r is not a positive integer" % (row["id"], row["pr"]))
        needs_branch = row["id"] in self.candidates or row["status"] in WAITING
        if needs_branch and not BRANCH.fullmatch(row["branch"]):
            raise Fail("TASK-GRAPH.md %s: bad branch %r" % (row["id"], row["branch"]))

    def _closure(self):
        """The candidates and every row they reach through dependsOn; a cycle there fails naming it."""
        done, path = set(), []

        def visit(i):
            if i in path:
                raise Fail("dependency cycle: %s" % " ".join(path[path.index(i):] + [i]))
            if i in done or i not in self.rows:
                return
            path.append(i)
            for d in state.deps(self.rows[i]):
                visit(d)
            path.pop()
            done.add(i)

        for c in sorted(self.candidates, key=natural):
            visit(c)
        return done

    def _below(self, i, seen=None):
        seen = set() if seen is None else seen
        for d in state.deps(self.rows[i]):
            if d in self.rows and d not in seen:
                seen.add(d)
                self._below(d, seen)
        return seen

    def _bottom_up(self, ids):
        below = {i: self._below(i) & ids for i in ids}
        placed, out = set(), []
        while len(out) < len(ids):
            ready = min((i for i in ids if i not in placed and below[i] <= placed), key=natural)
            placed.add(ready)
            out.append(ready)
        return out

    def open_pr(self, i):
        row = self.rows.get(i)
        return bool(row and row["pr"] and row["status"] != "integrated")

    def head(self, i):
        return state.recorded_head(self.cp, self.rows[i]["pr"]) if self.open_pr(i) else None

    def checkout(self, i):
        return os.path.join(self.factory, self.root, self.rows[i]["branch"])

    def tip(self, i):
        if i not in self._tips:
            path, out = self.checkout(i), None
            if os.path.isdir(path):
                out = git(path, "rev-parse", "--verify", "-q", "refs/heads/" + self.rows[i]["branch"])
            sha = out.decode().strip() if out is not None else ""
            self._tips[i] = sha if SHA.fullmatch(sha) else None
        return self._tips[i]

    def pre_call(self, i):
        path, branch = self.checkout(i), self.rows[i]["branch"]
        if not os.path.isdir(path):
            return {"branch": branch, "case": "absent"}
        try:
            probe = subprocess.run(["git", "-C", path, "rev-parse", "--verify", "-q",
                                    "refs/remotes/origin/" + branch],
                                   capture_output=True, timeout=GIT_TIMEOUT).returncode
        except (OSError, subprocess.TimeoutExpired):
            probe = None
        if probe == 1:
            return {"branch": branch, "case": "no-origin"}
        tip, commits = self.tip(i), own_commits(path, branch) if probe == 0 else None
        if probe != 0 or tip is None or commits is None:
            return {"branch": branch, "case": "origin", "error": "could not take tip and own-commit list"}
        return {"branch": branch, "case": "origin", "tip": tip, "commits": commits}


def write_record(gate):
    data = {"sync": {i: gate.pre_call(i) for i in gate.sync}}
    folder = os.path.dirname(gate.record_path)
    try:
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".batch-sync-", suffix=".tmp")
    except OSError as e:
        raise Fail("cannot write %s: %s" % (gate.record_path, e))
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(tmp, gate.record_path)
    except OSError as e:
        os.unlink(tmp)
        raise Fail("cannot write %s: %s" % (gate.record_path, e))


def gh_head(repo, pr):
    try:
        done = subprocess.run(["gh", "pr", "view", pr, "--repo", repo, "--json", "headRefOid,state"],
                              capture_output=True, text=True, timeout=GH_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "gh pr view #%s failed: %s" % (pr, e)
    if done.returncode != 0:
        return None, "gh pr view #%s exited %d" % (pr, done.returncode)
    try:
        data = json.loads(done.stdout)
    except ValueError:
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("headRefOid"), str):
        return None, "gh pr view #%s: unreadable output" % pr
    if data.get("state") != "OPEN":
        return None, "PR #%s is %s, head not filled" % (pr, data.get("state"))
    if not SHA.fullmatch(data["headRefOid"]):
        return None, "gh pr view #%s: headRefOid is not a SHA" % pr
    return data["headRefOid"], None


def order(gate, repo):
    write_record(gate)
    filled = []
    for i in gate.everything:
        pr = gate.rows[i]["pr"]
        if gate.open_pr(i) and "headSha" not in gate.cp.get("openPRs", {}).get(pr, {}):
            sha, problem = gh_head(repo, pr)
            if problem:
                warn(problem)
            else:
                filled.append((pr, sha))

    def fill(cp):
        prs = cp.setdefault("openPRs", {})
        for pr, sha in filled:
            prs.setdefault(pr, {})["headSha"] = sha

    if filled:
        try:
            state.update_checkpoint(gate.project, fill)
        except (state.StateError, OSError) as e:
            raise Fail("cannot write checkpoint.json: %s" % e)
    lines = ["filled #%s %s" % f for f in filled]
    lines += [" ".join(["sync", c, gate.rows[c]["branch"], *gate.chain[c]]) for c in gate.sync]
    return lines if gate.candidates else lines + ["none"]


def read_record(gate):
    try:
        with open(gate.record_path) as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise Fail("sync record %s unreadable: %s" % (gate.record_path, e))
    records = data.get("sync") if isinstance(data, dict) else None
    if not isinstance(records, dict) or not all(isinstance(r, dict) for r in records.values()):
        raise Fail("sync record %s unreadable" % gate.record_path)
    want = {i: gate.rows[i]["branch"] for i in gate.sync}
    if {i: r.get("branch") for i, r in records.items()} != want:
        raise Fail("sync record %s does not match the sync ids; run order first" % gate.record_path)
    return records


def check_handoff(gate, synced, stopped):
    both = sorted(synced & stopped, key=natural)
    if both:
        raise Fail("%s is named by both --synced and --stopped" % both[0])
    strangers = sorted((synced | stopped) - set(gate.sync), key=natural)
    if strangers:
        raise Fail("%s is not a sync id" % strangers[0])
    for i in gate.sync:
        cut = [d for d in gate.chain[i] if d in stopped]
        if i in synced and cut:
            raise Fail("%s was synced but its dependency %s is stopped" % (i, cut[0]))
        if i not in synced | stopped and not cut:
            raise Fail("sync id %s is named by neither --synced nor --stopped" % i)
    return read_record(gate)


def own_commits_pass(gate, i, rec):
    tip = gate.tip(i)
    if rec.get("case") in ("absent", "no-origin") or tip in (rec.get("tip"), gate.head(i)):
        return True
    if rec.get("case") != "origin" or "error" in rec:
        return False
    return own_commits(gate.checkout(i), gate.rows[i]["branch"]) == rec.get("commits")


class Walk:
    def __init__(self, gate):
        self.gate = gate
        self.outcome = {}
        self.based = set()
        self.lines = []

    def status(self, d):
        if self.outcome.get(d) == "skip":
            return "in_review"
        return self.gate.rows[d]["status"] if d in self.gate.rows else "missing"

    def unchanged(self, d):
        head = self.gate.head(d)
        return head is not None and self.gate.tip(d) == head

    def base_only(self, d):
        return (self.status(d) in WAITING and self.unchanged(d)
                and not any(self.outcome.get(x) in MEMBER for x in state.deps(self.gate.rows[d])))

    def reason(self, d, moved_first):
        st = self.status(d)
        if st not in WAITING:
            return "dep-status %s %s" % (d, st)
        if moved_first and not self.unchanged(d):
            return "dep-moved %s" % d
        return "dep-open %s" % d

    def first_unmet(self, c, ok, moved_first):
        for d in sorted(state.deps(self.gate.rows[c]), key=natural):
            if not (self.status(d) == "integrated" or ok(d)):
                return self.reason(d, moved_first)
        return None

    def base(self, deps):
        last = [d for d in self.gate.everything if d in deps]
        return self.gate.rows[last[-1]]["branch"] if last else self.gate.base

    def decide(self, c, synced, stopped, records):
        g = self.gate
        row = g.rows[c]
        blockers = sorted((d for d in g.chain[c] if self.outcome[d] in STOPS), key=natural)
        if c in stopped:
            return "stopped", None
        if blockers:
            return "dep-stopped", "dep-stopped %s" % blockers[0]
        if g.tip(c) is None:
            warn("%s: no tip in %s; treated as stopped" % (c, g.checkout(c)))
            return "stopped", None
        if c in synced and not own_commits_pass(g, c, records[c]):
            warn("%s: the sync of %s changed its own commits" % (c, row["branch"]))
            return "own-commits", None
        deps = state.deps(row)
        if not g.open_pr(c):
            unmet = self.first_unmet(c, lambda d: self.outcome.get(d) in MEMBER, False)
            if unmet:
                return "left", unmet
            members = [d for d in deps if self.outcome.get(d) in MEMBER]
            return "new", "new %s %s %s" % (c, row["branch"], self.base(members))
        if g.tip(c) != g.head(c):
            unmet = self.first_unmet(c, lambda d: self.outcome.get(d) in MEMBER or self.base_only(d), True)
            if unmet:
                return "left", unmet
            below = [d for d in deps if self.outcome.get(d) in MEMBER or self.base_only(d)]
            for d in g.everything:
                if d in below and self.outcome.get(d) not in MEMBER and d not in self.based:
                    self.based.add(d)
                    self.lines.append("base-only %s %s #%s" % (d, g.rows[d]["branch"], g.rows[d]["pr"]))
            return "update", "update %s %s %s #%s" % (c, row["branch"], self.base(below), row["pr"])
        unmet = self.first_unmet(
            c, lambda d: d in g.candidates or (self.status(d) in WAITING and self.unchanged(d)), True)
        if unmet:
            return "left", unmet
        return "skip", "skip %s #%s" % (c, row["pr"])

    def run(self, synced, stopped, records):
        for c in self.gate.order:
            outcome, line = self.decide(c, synced, stopped, records)
            self.outcome[c] = outcome
            self.lines.append(line if outcome in ("skip", "new", "update")
                              else "leave %s %s" % (c, line or outcome))
        members = [c for c in self.gate.order if self.outcome[c] in MEMBER]
        batch = "%s-%s %s" % (members[0], members[-1], " ".join(members)) if members else "none"
        return self.lines + ["batch: " + batch]


def parse_flags(args):
    synced, stopped = set(), set()
    if len(args) % 2:
        raise Fail(USAGE)
    for flag, value in zip(args[::2], args[1::2]):
        if flag not in ("--synced", "--stopped") or not TOKEN.fullmatch(value):
            raise Fail(USAGE)
        (synced if flag == "--synced" else stopped).add(value)
    return synced, stopped


def main(argv):
    if len(argv) < 3 or argv[0] not in ("order", "members") or (argv[0] == "order" and len(argv) != 4):
        raise Fail(USAGE)
    project = argv[1]
    if not os.path.isabs(project) or not os.path.isdir(project):
        raise Fail("PROJECT_DIR is not an absolute directory: %s" % project)
    if argv[0] == "order":
        repo, group = argv[2], argv[3]
        if not REPO.fullmatch(repo) or not TOKEN.fullmatch(group):
            raise Fail(USAGE)
        return order(Gate(project, group), repo)
    group = argv[2]
    if not TOKEN.fullmatch(group):
        raise Fail(USAGE)
    synced, stopped = parse_flags(argv[3:])
    gate = Gate(project, group)
    records = check_handoff(gate, synced, stopped)
    return Walk(gate).run(synced, stopped, records)


if __name__ == "__main__":
    try:
        out = main(sys.argv[1:])
    except Fail as stop:
        warn(str(stop))
        sys.exit(2)
    sys.stdout.write("".join(line + "\n" for line in out))

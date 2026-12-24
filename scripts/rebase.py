#!/usr/bin/env python3
"""Rebases a stack of open-PR branches onto their parent after the parent moved, or one open PR with
no PR below or above it, standalone or milestone, onto the base it fell behind (manage.md,
Rebases): checks the whole stack, then replays, verifies, and force-pushes each child bottom-up,
stopping at the first failure. It never resolves a conflict, edits a PR, re-points a base, or merges.
Usage: rebase.py <project-dir> [--caller <caller>] <parent> <old-tip> [--merged <merged>] <child>...
       rebase.py <project-dir> [--caller behind] <parent> fork --expect <tip> <child>
  <project-dir>  the project's state dir; REPO.md is read from realpath <project-dir>/../.. for
                 host, repo, prAuthor, and baseBranch
  --caller <caller>  the manage.md Rebases caller: update-push, fixed, automerge, reconcile, behind,
                 or direct. With it the script records each pushed head and ends stdout with one
                 `action:` line (below). `behind` is accepted only with the fork form, and the fork
                 form with --caller only with `behind`. Without it, output and checkpoint.json are
                 what they were before --caller existed.
  <parent>       the branch the lowest child must now sit on; the new parent tip is origin/<parent>
                 as this script's own fetch sees it
  <old-tip>      the commit the lowest child was built on (7 to 40 hex digits), or `fork`: the
                 merge base of origin/<parent> and origin/<child> after step 1's fetch (the fork
                 form, one PR with no PR below or above it; no --merged)
  --expect <tip> required with `fork` and accepted only with it (7 to 40 hex digits): the commit
                 origin/<child> must be at step 1's fetch
  --merged <merged>  <merged> is the branch that was just merged into <parent>, by Auto-merge or by
                 hand on GitHub (a merge the manager's reconcile discovers)
  <child>...     the open-PR branches above, bottom-up

Steps, in order:
  1. `checkout.py scratch <project-dir> rebase-<parent> origin/<parent>` (characters of <parent>
     outside [A-Za-z0-9._-] become `-`), which fetches origin; a fetch that falls back to old refs
     is a failure.
  2. `gh pr list --repo <host>/<repo> --search "is:open is:pr author:<prAuthor>"
     --json number,headRefName,baseRefName --limit 100` (the fork form adds mergeStateStatus).
  3. Stack check, before any push; each rule failing is a base mismatch:
     - every child is the head of exactly one open PR;
     - each child's PR base is the child below it; the lowest child's is <parent>, or with --merged
       <parent> or <merged>;
     - no open PR is based on the top child, and none is based on a lower child unless its head is
       the next child (PRs based on <parent> or <merged> are not checked);
     - each child's old parent tip (<old-tip> for the lowest, origin/<child below> for the rest) is
       an ancestor of origin/<child>, with at least one commit above it;
     - without --merged: <old-tip> is not origin/<parent> and equals the merge base of
       origin/<parent> and origin/<lowest child>;
     - fork form only: the child's PR reads mergeStateStatus DIRTY or BEHIND; `graph.py
       <project-dir>/TASK-GRAPH.md list branch status pr` has exactly one row whose branch is <child>,
       whatever its milestone (a graph that cannot be read is exit 1), and it has status `in_review`,
       or status `awaiting_merge` with a `pr` cell that is a bare PR number whose latest decline
       (declines.py latest) is class `merge-failed`, the decline only Auto-merge's own merge attempt
       logs (no decline, another class, one cleared by a later `resolved:` line, or decline files that
       cannot be read fail it); `fork` resolves to a merge base (none is a mismatch), and
       origin/<child> is the commit <tip> names.
  4. Per child, bottom-up, on a detached HEAD at origin/<child>:
     replay: `git rebase --onto <new parent tip> <old parent tip>`; a commit already on the new
       parent (patch-identical) is dropped by git;
     verify: the new parent tip is an ancestor of HEAD, and the commits above it are the child's own
       commits (old parent tip..origin/<child>), matched by author, author date, and message, in
       order, less only those patch-identical to a commit in origin/<child>..<new parent tip>;
     push: `push.py <scratch> --force-with-lease=<child>:<origin/<child> from step 1>
       HEAD:refs/heads/<child>`, so a child that moved on origin after step 1 is rejected.
     The pushed tip is the next child's new parent tip; the child's step-1 origin tip is the next
     child's old parent tip.
  5. On every exit after step 1: `git rebase --abort` when a rebase is stopped, then
     `checkout.py remove <project-dir> rebase-<parent>`.

Stdout:
  pushed <child> <sha> from <old>  right after each push, on every exit; <old> is origin/<child> from
                                  step 1, the next child's old parent tip
  <outcome> <child>: <cause>; unprocessed above: <child>... | none
                                  on exit 1, 3, or 4 (not when a signal ends the run), after the
                                  pushed lines and before any cleanup line; <child> is where it
                                  stopped and <outcome> is `failed`, `conflict`, or `base-mismatch`
  cleanup: <text>                 the scratch could not be removed; the exit code is unchanged
  action: <next>                  with --caller only: exactly one, the last line, on every exit
                                  path after --caller parsed (a signal exit included), from the
                                  exit code:
                                  0 automerge, reconcile    action: bookkeeping
                                  0 behind                  action: resync <child>
                                  0 update-push, fixed, direct  action: babysit-start
                                  3 behind                  action: rebase-agent one-pr <child>
                                  3 other callers           action: rebase-agent from <child stopped at>
                                  4 behind, a refusal       action: needs-you
                                  4 behind, other causes    action: rebase-agent whole-stack
                                  4 other callers           action: rebase-agent whole-stack
                                  1, 2, any other           action: needs-you
                                  A refusal (owner answer Q219: no agent launch) is a fork-form
                                  check on the PR itself: its merge state is not DIRTY or BEHIND,
                                  its graph rows are not exactly one row that passes the status
                                  rule of step 3 (an `awaiting_merge` row whose latest decline is
                                  not `merge-failed` included), or origin/<child> is missing or is
                                  not the --expect tip.
Head record, with --caller only: after each `pushed` line, openPRs.<PR>.headSha in
  <project-dir>/checkpoint.json is set to the pushed SHA, the PR being the `pr` cell of the one graph
  row whose branch is the child (state.py update_checkpoint; other keys kept). No such row, several,
  a `pr` cell that is not a bare PR number, or a graph or checkpoint that cannot be read or written:
  one stderr line naming the child, nothing written, exit code and action line unchanged.
Exit codes:
  0  every child was rebased, verified, and pushed
  1  other failure: the checkout call, the fetch, gh, reading the graph (fork form), a rebase that
     stopped without a conflict, verify, or a push rejected for any reason (lease included); that
     child and those above it are not pushed, those below it were
  2  usage error (a --caller value outside the six or missing: nothing on stdout; --caller behind
     without fork, or fork with another --caller; argument count or form, a bad branch name, old tip, or --expect tip, a child
     repeated or equal to <parent>, <merged>, or baseBranch, a missing project dir or REPO.md, an
     empty host, repo, or prAuthor; `fork` without --expect, with --merged anywhere, or with other
     than one child after `--expect <tip>`; --expect with a hex <old-tip>), with a stderr message,
     before any checkout or gh call
  3  conflict: the rebase of <child> stopped on a conflict and was aborted; it and those above it are
     not pushed, those below it were
  4  base mismatch: the stack check (with the fork form's checks) failed; nothing was pushed
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

CALLERS = ("update-push", "fixed", "automerge", "reconcile", "behind", "direct")
HEX_TIP = re.compile(r"[0-9a-f]{7,40}")
PUSH_ERROR = re.compile(r"( ! |error:|fatal:|remote: error)")


class Stop(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class Interrupted(BaseException):
    """A SIGINT or SIGTERM; a BaseException so no `except Exception` step swallows it."""


def text(data):
    return data.decode(errors="surrogateescape") if isinstance(data, bytes) else data


def emit(line, stream=None):
    stream = stream or sys.stdout
    stream.flush()
    stream.buffer.write(text(line).encode(errors="surrogateescape") + b"\n")
    stream.buffer.flush()


def first_line(s):
    return next((line for line in s.split("\n") if line), "")


def trimmed(data):
    """Output as a shell command substitution holds it: trailing newlines dropped."""
    return text(data).rstrip("\n")


def bash_fields(line, n):
    """What `IFS=$'\\t' read -r` puts in n variables: tab runs split, the last takes the rest."""
    fields = line.strip("\t").split("\t")
    out = []
    while fields and len(out) < n - 1:
        out.append(fields.pop(0))
        while fields and fields[0] == "":
            fields.pop(0)
    out.append("\t".join(fields).rstrip("\t") if fields else "")
    return out + [""] * (n - len(out))


class Rebase:
    def __init__(self):
        self.caller = ""
        self.stopped = ""
        self.refused = False
        self.children = []
        self.at = 0
        self.dir = ""
        self.gh_err = ""
        self.child = None
        self.signalled = False
        self.exiting = False

    # Processes. A SIGINT or SIGTERM while a child runs ends the run once that child exits, as a
    # shell's trap does; at any other time it ends the run at once.

    def on_signal(self, signum, frame):
        if self.exiting:
            sys.stdout.flush()
            os._exit(1)
        self.signalled = True
        if self.child is None:
            raise Interrupted()

    def run(self, argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, data=None):
        """(status, stdout bytes, stderr bytes); 127 when it cannot start, 128+n when killed by signal n."""
        try:
            p = subprocess.Popen(argv, stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                                 stdout=stdout, stderr=stderr)
        except OSError:
            note = ("%s: command not found\n" % argv[0]).encode()
            return 127, b"", note
        self.child = p
        try:
            out, err = p.communicate(data)
        finally:
            self.child = None
        if self.signalled and not self.exiting:
            raise Interrupted()
        rc = p.returncode
        return (128 - rc if rc < 0 else rc), out or b"", err or b""

    def git(self, *args, stderr=subprocess.DEVNULL):
        return self.run(["git", "-C", self.dir, *args], stderr=stderr)

    def script(self, name, *args):
        rc, out, _ = self.run(plugin.script_cmd(name, *args), stderr=subprocess.STDOUT)
        return rc, trimmed(out)

    # Exits.

    def usage(self, message=""):
        if message:
            emit("rebase.py: " + message, sys.stderr)
        emit("usage: rebase.py <project-dir> [--caller <caller>] <parent> <old-tip> [--merged <merged>] "
             "<child>...", sys.stderr)
        emit("       rebase.py <project-dir> [--caller behind] <parent> fork --expect <tip> <child>", sys.stderr)
        raise Stop(2)

    def stop(self, outcome, code, i, cause):
        above = " ".join(self.children[i + 1:])
        self.stopped = self.children[i]
        emit("%s %s: %s; unprocessed above: %s" % (outcome, self.children[i], cause.replace("\n", " "),
                                                    above or "none"))
        raise Stop(code)

    def action(self, code):
        c = self.caller
        if code == 0:
            return ("bookkeeping" if c in ("automerge", "reconcile") else
                    "resync " + self.children[0] if c == "behind" else "babysit-start")
        if code == 3:
            return "rebase-agent one-pr " + self.children[0] if c == "behind" else "rebase-agent from " + self.stopped
        if code == 4:
            return "needs-you" if c == "behind" and self.refused else "rebase-agent whole-stack"
        return "needs-you"

    def in_rebase(self):
        for d in ("rebase-merge", "rebase-apply"):
            _, out, _ = self.git("rev-parse", "--path-format=absolute", "--git-path", d, stderr=None)
            path = trimmed(out)
            if path and os.path.isdir(path):
                return True
        return False

    def cleanup(self):
        if self.gh_err:
            try:
                os.remove(self.gh_err)
            except OSError:
                pass
        if not self.dir:
            return
        if self.in_rebase():
            self.git("rebase", "--abort", stderr=subprocess.DEVNULL)
        rc, out = self.script("checkout", "remove", self.project, self.name)
        if rc != 0:
            emit("cleanup: checkout.py remove %s failed: %s" % (self.name, first_line(out)))

    # Arguments.

    def valid_branch(self, b):
        if b.startswith("-"):
            return False
        rc, _, _ = self.run(["git", "check-ref-format", "--branch", b], stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
        return rc == 0

    def field(self, key):
        pattern = re.compile(rb"%s:[ \t\n\r\f\v]*\"?([^\" \t\n\r\f\v#]*)" % re.escape(key.encode()))
        for line in self.repo_md.split(b"\n"):
            m = pattern.match(line)
            if m:
                return text(m.group(1))
        return ""

    def parse(self, argv):
        if len(argv) < 4:
            self.usage()
        self.project, self.parent, self.old = argv[0], argv[1], argv[2]
        rest = argv[3:]
        self.merged = self.expect = ""
        if self.old == "fork":
            if "--merged" in rest:
                self.usage("fork does not take --merged")
            if rest[0] != "--expect":
                self.usage("fork needs --expect <tip>")
            if len(rest) != 3:
                self.usage("fork takes exactly one child after --expect <tip>")
            self.expect = rest[1]
            rest = rest[2:]
        else:
            if "--expect" in rest:
                self.usage("--expect is accepted only with fork")
            if rest[0] == "--merged":
                if len(rest) < 3:
                    self.usage()
                self.merged = rest[1]
                rest = rest[2:]
        self.children = rest
        if self.caller == "behind" and self.old != "fork":
            self.usage("--caller behind takes only the fork form")
        elif self.caller and self.caller != "behind" and self.old == "fork":
            self.usage("the fork form takes only --caller behind")
        for b in [self.parent] + ([self.merged] if self.merged else []) + self.children:
            if not self.valid_branch(b):
                self.usage("bad branch name: '%s'" % b)
        if self.expect:
            if not HEX_TIP.fullmatch(self.expect):
                self.usage("bad --expect tip: '%s'" % self.expect)
        elif not HEX_TIP.fullmatch(self.old):
            self.usage("bad old tip: '%s'" % self.old)
        if not os.path.isdir(self.project):
            self.usage("no project dir: " + self.project)
        factory = os.path.realpath(os.path.join(self.project, "..", ".."))
        try:
            with open(os.path.join(factory, "REPO.md"), "rb") as f:
                self.repo_md = f.read()
        except OSError:
            self.usage("no REPO.md in " + factory)
        self.host, self.repo, self.author = self.field("host"), self.field("repo"), self.field("prAuthor")
        for key, value in (("host", self.host), ("repo", self.repo), ("prAuthor", self.author)):
            if not value:
                self.usage("REPO.md has no " + key)
        seen = {self.parent, self.merged, self.field("baseBranch")} - {""}
        for c in self.children:
            if c in seen:
                self.usage("child %s is repeated or is the parent, merged, or base branch" % c)
            seen.add(c)
        self.name = "rebase-" + re.sub(r"[^A-Za-z0-9._-]", "-", self.parent)

    # Steps 1 to 3.

    def make_scratch(self):
        rc, out = self.script("checkout", "scratch", self.project, self.name, "origin/" + self.parent)
        if rc != 0:
            self.stop("failed", 1, 0, "checkout.py scratch: " + first_line(out))
        found = [m.group(1) for m in (re.fullmatch(r"created (.*) [0-9a-f]{40}", line) for line in out.split("\n"))
                 if m]
        self.dir = "\n".join(found)
        if not self.dir:
            self.stop("failed", 1, 0, "checkout.py scratch printed no checkout: " + first_line(out))
        if "using the last-fetched refs" in out:
            self.stop("failed", 1, 0, "fetch from origin failed")

    def list_prs(self):
        try:
            fd, self.gh_err = tempfile.mkstemp(prefix="rebase-gh.", dir=os.environ.get("TMPDIR") or "/tmp")
        except OSError:
            self.stop("failed", 1, 0, "mktemp failed")
        fields = "number,headRefName,baseRefName" + (",mergeStateStatus" if self.expect else "")
        with os.fdopen(fd, "wb") as errf:
            rc, out, err = self.run(["gh", "pr", "list", "--repo", "%s/%s" % (self.host, self.repo), "--search",
                                     "is:open is:pr author:" + self.author, "--json", fields, "--limit", "100"],
                                    stderr=errf)
            errf.write(err)
        prs = trimmed(out)
        if rc != 0:
            with open(self.gh_err, "rb") as f:
                said = trimmed(f.read())
            self.stop("failed", 1, 0, "gh pr list: " + first_line(said + (prs or "exited non-zero")))
        return prs

    def check_prs(self, raw):
        """The PR rules of step 3: None, or (child index, cause) of the first rule that fails. A fork-form
        merge state that fails also marks the mismatch a refusal."""
        parent, merged, children = self.parent, self.merged, self.children
        try:
            prs = json.loads(raw)
            rows = [(str(p["number"]), p["headRefName"], p["baseRefName"]) for p in prs]
            states = {p["headRefName"]: p["mergeStateStatus"] for p in prs} if self.expect else {}
        except (ValueError, TypeError, KeyError) as e:
            self.stop("failed", 1, 0, "gh pr list output is not a PR list: %s" % e)
        try:
            lowest = {parent, merged} - {""}
            for i, child in enumerate(children):
                mine = [r for r in rows if r[1] == child]
                if len(mine) != 1:
                    return i, "%d open PRs have head %s" % (len(mine), child)
                want = {children[i - 1]} if i else lowest
                if mine[0][2] not in want:
                    return i, "PR #%s base is %s, not %s" % (mine[0][0], mine[0][2], " or ".join(sorted(want)))
            index = {c: i for i, c in enumerate(children)}
            for number, head, base in rows:
                i = index.get(base)
                if i is not None and (i == len(children) - 1 or head != children[i + 1]):
                    return i, "unlisted PR #%s (%s) is based on %s" % (number, head, base)
            if self.expect and states[children[0]] not in ("DIRTY", "BEHIND"):
                self.refused = True
                return 0, "PR merge state is %s, not DIRTY or BEHIND" % states[children[0]]
        except Exception:
            return 0, ""
        return None

    def merge_failed(self, pr):
        """Whether the PR's latest decline is merge-failed; any doubt (a bad cell, an unreadable log) is no."""
        if not re.fullmatch(r"[1-9][0-9]*", pr):
            return False
        try:
            import declines

            return getattr(declines.latest(self.project, pr), "cls", None) == "merge-failed"
        except Exception:
            return False

    def check_graph(self):
        """The fork form's graph rule: exactly one row for the child, in_review or merge-failed awaiting_merge."""
        c = self.children[0]
        rc, graph = self.script("graph", os.path.join(self.project, "TASK-GRAPH.md"), "list", "branch", "status",
                                "pr")
        if rc != 0:
            self.stop("failed", 1, 0, "graph.py list: " + first_line(graph))
        rows = [line for line in graph.split("\n") if line.split("\t")[1:2] == [c]]
        if len(rows) != 1:
            self.refused = True
            self.stop("base-mismatch", 4, 0, "%d graph rows have branch %s, not one" % (len(rows), c))
        _, _, status, pr = bash_fields(rows[0], 4)
        if status != "in_review" and not (status == "awaiting_merge" and self.merge_failed(pr)):
            self.refused = True
            self.stop("base-mismatch", 4, 0, "graph row status is '%s', not in_review" % status)

    def rev(self, ref):
        rc, out, _ = self.git("rev-parse", "-q", "--verify", ref + "^{commit}")
        return trimmed(out) if rc == 0 else None

    def ancestor(self, a, b, i):
        """0 yes, 1 no; any other merge-base status is a failure, so a broken repo never passes a check."""
        rc, _, _ = self.git("merge-base", "--is-ancestor", a, b)
        if rc > 1:
            self.stop("failed", 1, i, "git merge-base --is-ancestor exited %d" % rc)
        return rc == 0

    def check_commits(self):
        """The commit rules of step 3; returns (new parent tip, old parent tips, origin tips)."""
        children = self.children
        new = self.rev("refs/remotes/origin/" + self.parent)
        if new is None:
            self.stop("failed", 1, 0, "no origin/" + self.parent)
        old = self.old
        if self.expect:
            tip = self.rev("refs/remotes/origin/" + children[0])
            if tip is None:
                self.refused = True
                self.stop("base-mismatch", 4, 0, "no origin/" + children[0])
            if tip != (self.rev(self.expect) or "none"):
                self.refused = True
                self.stop("base-mismatch", 4, 0, "origin/%s is %s, not the expected tip %s"
                          % (children[0], tip, self.expect))
            rc, out, _ = self.git("merge-base", new, tip)
            if rc != 0:
                self.stop("base-mismatch", 4, 0, "origin/%s and origin/%s have no merge base"
                          % (self.parent, children[0]))
            old = trimmed(out)
        prev = self.rev(old)
        if prev is None:
            self.stop("base-mismatch", 4, 0, "old tip %s is not a commit" % old)
        olds, tips = [], []
        for i, c in enumerate(children):
            tip = self.rev("refs/remotes/origin/" + c)
            if tip is None:
                self.stop("base-mismatch", 4, i, "no origin/" + c)
            if not self.ancestor(prev, tip, i):
                self.stop("base-mismatch", 4, i, "old parent tip %s is not an ancestor of origin/%s" % (prev, c))
            rc, out, _ = self.git("rev-list", "--count", "%s..%s" % (prev, tip), stderr=None)
            if rc != 0:
                self.stop("failed", 1, i, "git rev-list failed")
            if not int(trimmed(out) or "0") > 0:
                self.stop("base-mismatch", 4, i, "no own commits above " + prev)
            olds.append(prev)
            tips.append(tip)
            prev = tip
        if not self.merged:
            if olds[0] == new:
                self.stop("base-mismatch", 4, 0, "old tip is the new parent tip " + new)
            rc, out, _ = self.git("merge-base", new, tips[0])
            fork = trimmed(out) if rc == 0 else "none"
            if fork != olds[0]:
                self.stop("base-mismatch", 4, 0, "old tip %s is not the fork point (%s) of origin/%s and origin/%s"
                          % (olds[0], fork, self.parent, children[0]))
        return new, olds, tips

    # Step 4.

    def verify(self, new, base, tip):
        """'' when HEAD holds the child's own commits on `new`; else the text that says why."""
        def git(*args, stdin=None):
            rc, out, err = self.run(["git", "-C", self.dir, *args], data=stdin)
            if rc != 0:
                raise subprocess.CalledProcessError(rc, args)
            return out.decode()

        def commits(spec):
            out = git("log", "--reverse", "-z", "--format=%H%x01%an%x01%ae%x01%at%x01%B", spec)
            return [tuple(r.lstrip("\n").split("\x01")) for r in out.split("\0") if r.strip()]

        def patch_ids(*spec):
            out = git("patch-id", "--stable", stdin=git("log", "-p", "--no-color", *spec).encode())
            return dict(reversed(line.split()) for line in out.splitlines())

        said = ""
        try:
            rc, out, _ = self.run(["git", "-C", self.dir, "merge-base", "--is-ancestor", new, "HEAD"],
                                  stderr=subprocess.STDOUT)
            said = text(out)
            if rc:
                return said + "the new parent tip is not an ancestor of HEAD"
            own, got = commits("%s..%s" % (base, tip)), commits("%s..HEAD" % new)
            j, dropped = 0, []
            for g in got:
                while j < len(own) and own[j][1:] != g[1:]:
                    dropped.append(own[j])
                    j += 1
                if j == len(own):
                    return said + "commit %s is not one of the child's own commits in order" % g[0][:12]
                j += 1
            dropped += own[j:]
            if dropped:
                applied = set(patch_ids("%s..%s" % (tip, new)).values())
                ids = patch_ids("--no-walk", *(c[0] for c in dropped))
                lost = [c[0] for c in dropped if ids.get(c[0]) not in applied]
                if lost:
                    return said + "own commit %s is missing" % lost[0][:12]
        except Exception:
            return said + "Traceback (most recent call last):"
        return ""

    def record_head(self, child, sha):
        """openPRs.<PR>.headSha for a pushed child (header, Head record); a skip is one stderr line."""
        def skip(why):
            emit("rebase.py: head of %s not recorded: %s" % (child, why), sys.stderr)

        try:
            import mdtable  # noqa: F401
            import state

            _, rows = state.graph(self.project)
            mine = [r for r in rows if r.get("branch") == child]
            if len(mine) != 1:
                return skip("%d graph rows have branch %s" % (len(mine), child))
            pr = mine[0].get("pr", "")
            if not re.fullmatch(r"[1-9][0-9]*", pr):
                return skip("pr cell '%s' is not a PR number" % pr)

            def put(cp):
                prs = cp.setdefault("openPRs", {})
                if not isinstance(prs, dict):
                    raise state.StateError("checkpoint.json openPRs is not an object")
                entry = prs.setdefault(pr, {})
                if not isinstance(entry, dict):
                    raise state.StateError("checkpoint.json openPRs.%s is not an object" % pr)
                entry["headSha"] = sha

            state.update_checkpoint(self.project, put)
        except (ImportError, ValueError, OSError) as e:  # mdtable.TableError and StateError are ValueErrors
            skip(e)
        except Exception:
            skip("python3 failed")

    def replay(self, i, new, old, tip):
        c = self.children[i]
        rc, _, _ = self.run(["git", "-C", self.dir, "checkout", "-q", "--detach", tip], stdout=None,
                            stderr=subprocess.DEVNULL)
        if rc != 0:
            self.stop("failed", 1, i, "git checkout of origin/%s failed" % c)
        rc, out, _ = self.run(["git", "-C", self.dir, "-c", "rebase.autoSquash=false", "-c", "rebase.autoStash=false",
                               "-c", "rebase.updateRefs=false", "rebase", "--onto", new, old],
                              stderr=subprocess.STDOUT)
        if rc == 0:
            return
        out = trimmed(out)
        if self.in_rebase():
            rc, unmerged, _ = self.git("diff", "--name-only", "--diff-filter=U", stderr=None)
            unmerged = trimmed(unmerged)
            if rc == 0 and unmerged:
                cause = next((line for line in out.split("\n") if line.startswith("CONFLICT")), None)
                self.stop("conflict", 3, i, cause or "unmerged " + first_line(unmerged))
        self.stop("failed", 1, i, "git rebase: " + first_line(out or "exited non-zero"))

    def push(self, i, tip):
        c = self.children[i]
        rc, out = self.script("push", self.dir, "--force-with-lease=%s:%s" % (c, tip), "HEAD:refs/heads/" + c)
        if rc != 0:
            out = out or "push.py exited non-zero"
            line = next((x for x in out.split("\n") if PUSH_ERROR.match(x)), None)
            self.stop("failed", 1, i, "push: " + (line or first_line(out)))

    def rebase(self, argv):
        self.parse(argv)
        self.make_scratch()
        found = self.check_prs(self.list_prs())
        if found is not None:
            self.stop("base-mismatch", 4, *found)
        if self.expect:
            self.check_graph()
        new, olds, tips = self.check_commits()
        for i, c in enumerate(self.children):
            self.at = i
            self.replay(i, new, olds[i], tips[i])
            why = self.verify(new, olds[i], tips[i])
            if why:
                self.stop("failed", 1, i, "verify: " + first_line(why))
            head = self.rev("HEAD")
            if head is None:
                self.stop("failed", 1, i, "no HEAD after the rebase")
            self.push(i, tips[i])
            emit("pushed %s %s from %s" % (c, head, tips[i]))
            if self.caller:
                self.record_head(c, head)
            new = head
        return 0


def main(argv):
    r = Rebase()
    if argv[1:2] == ["--caller"]:
        if argv[2:3] == [] or argv[2] not in CALLERS:
            try:
                r.usage("--caller takes update-push, fixed, automerge, reconcile, behind, or direct")
            except Stop as e:
                return e.code
        r.caller = argv[2]
        argv = argv[:1] + argv[3:]
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, r.on_signal)
    try:
        code = r.rebase(argv)
    except Stop as e:
        code = e.code
    except Interrupted:
        code = 1
    except Exception as e:
        code = 1
        if r.children:
            try:
                r.stop("failed", 1, r.at, "unexpected error: %s: %s" % (type(e).__name__, e))
            except Stop:
                pass
    r.exiting = True
    try:
        r.cleanup()
    except Exception as e:
        emit("cleanup: checkout.py remove %s failed: %s" % (getattr(r, "name", "rebase"), e))
    if r.caller:
        emit("action: " + r.action(code))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

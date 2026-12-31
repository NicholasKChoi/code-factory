#!/usr/bin/env python3
"""Auto-merge's qualification decision, its one merge call, its decline-line rule, the list of open
declines, and the base merge that gives a checks-failed PR a new head (manage.md, Auto-merge and run
step 0.5). The manager passes its gate judgment and checks result to qualify and acts on the exit, so
every caller decides and merges the same way.
Usage: merge.py qualify <host/owner/repo> <pr> <project-dir> <caller> <log> <gate> <checks>
       merge.py run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <admin> [trailer]
       merge.py decline <project-dir> <pr> <class> [detail] [head]
       merge.py open <project-dir>
       merge.py refresh <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>

qualify: decides whether the PR qualifies (scripts/automerge.py; its docstring states each class).
  <caller>  batch | babysit | open-pr
  <log>     the current run log; stale-body.py check appends to it
  <gate>    pass | fail: every gate passed and no human-stop or other open needs-you: line is on it
  <checks>  none, or <exit>:<line>: the integer exit and the output line of the ci-wait.py or
            checks-evidence.py call that judged the head; <line> holds no line break
  Checks, in order, each before any gh call or file write; the first that fails decides:
  1. the arguments (exit 2);
  2. REPO.md (<project-dir>/../../REPO.md) autoMerge.maxMergeRisk: an unknown value is exit 2;
     empty, absent, or no REPO.md is exit 4, so 3 and 4 are then not checked;
  3. autoMerge.requireChecks (same block, same unquoting): true or false, absent or empty reading
     as true, any other value exit 2; true needs <checks> <exit>:<line>, false needs none (exit 2);
  4. checkpoint.json and TASK-GRAPH.md readable (exit 2).
  Then the classes risk, gate, stale-body, stack, no-head, checks-pending, checks-failed, in that
  order; stale-body.py check runs only once risk and gate hold. Output and exit:
    qualified #<pr> <pin>                     exit 0; the pin is never empty
    what merge.py decline prints for the first unmet class, its detail, and the recorded head
      (nothing when the repeat rule holds the line back)  exit 3
    (nothing)                                 exit 4: maxMergeRisk empty, nothing qualifies
  It writes nothing but what stale-body.py check writes, and never runs gh pr ready or merge.

open: prints `open #<pr> needs-you: #<pr> not auto-merged: ...` per PR whose latest decline is open
  (declines.latest is not None and no task row with that pr is integrated: a row of TASK-GRAPH.md,
  or of ARCHIVE.md beside it, where graph.py archive moves a retired row; a missing ARCHIVE.md has
  no rows), in ascending PR order; automerge.py's docstring states the rule. Reads no gh. Exit 0,
  also when none is open.

run: with REPO.md `globalLock` on, asks `lock.py recheck` whether this machine still has the manager
  lock, before marking a draft ready and again right before the merge call. When it has not, or that
  cannot be read, it prints `stopped #<pr>: <why>`, cleans up, and exits 5: nothing after that ran, and it
  is no decline of the PR.
  It prepares the commit message (merge-message.py prepare), reads the PR over REST (ghapi.py) and
  REPO.md `baseBranch` (<project-dir>/../../REPO.md, its column-0 frontmatter line, quotes and a ` #`
  comment dropped), and goes on only when both base branches are non-empty and equal. Then, in order:
  - marks a draft ready; a PR that is not a draft gets no such call. REST cannot do it, so the
    environment picks the one command to run: with CLAUDE_CODE_REMOTE `true`, which Claude Code sets
    in its cloud sessions, `gh api -X POST .../pulls/<pr>/ccr/ready_for_review`, an endpoint only
    those sessions have; otherwise `gh pr ready`, which they refuse. The other is never tried;
  - when <admin> is false, reads the merge state and stops on one that breaks the base branch's rules,
    as `gh pr merge` does without `--admin`: GitHub would let an admin's merge call through. A state
    GitHub has not computed yet is read up to STATE_READS times, STATE_WAIT seconds apart;
  - `gh api -X PUT .../pulls/<pr>/merge` with merge_method <method> and sha <pin>, which GitHub
    refuses at any other head, and commit_title/commit_message exactly when prepare printed them;
  - always merge-message.py clean.
  Every value reaches gh as one argument, never through a shell string.
  <pin>    the head the qualifying evidence judged: 7 to 40 hex digits
  <admin>  true or false (REPO.md autoMerge.admin)
  [trailer] the co-author trailer line; empty or absent: none
  Prints one result line:
    merged #<pr> at <pin>                                   exit 0
    declined #<pr> merge-failed: <detail>                   exit 3
  <detail> is prepare's output line; or, with no ready or merge run, `PR base read failed`,
  `no baseBranch in REPO.md`, or `PR base <base> is not baseBranch <baseBranch>`; or
  `mark ready: <first stderr line>` (no merge ran, the PR
  keeps its state); or `merge state <state>: <why>` or `merge state read failed: <why>` (no merge ran,
  the PR is ready); or `merge: <first stderr line>`, then `; head moved from <pin> to <head>`
  when one diagnostic read finds another head (that head is never a pin). A clean that
  fails adds a line `issue: <clean's output>` and changes no exit. Nothing is retried.

decline: applies the repeat rule of declines.py to the PR's latest decline line in
  <project-dir>/reports/run-*.md (logs in name order, lines in file order; a later
  `resolved: PR #<pr> <file> (merged)` or `(closed)` line clears it). Prints
  `needs-you: #<pr> not auto-merged: <class>[ <detail>][ head <head>]` for the manager to log (with
  its time prefix), or nothing. The line prints when there is no latest decline, its class differs,
  or its class cannot be read. For the same class, stack, no-head, checks-pending, and merge-failed
  never print; risk, gate, stale-body, and checks-failed print only when <head> is given and the
  latest line carries no head or one that is not the same commit (one a prefix of the other).
  <class>  risk | gate | stale-body | stack | no-head | checks-pending | checks-failed | merge-failed
  [head]   the PR's recorded head, 7 to 40 lowercase hex digits; empty or absent: none
  A detail that ends in ` head <hex>` (or is `head <hex>`) would fake a carried head, so it is
  dropped: the call goes on as with an empty detail, then prints one more line
  `issue: #<pr> decline detail dropped: ...`, printed whether or not the decline line printed.
  Exit 0 in each case.

refresh: brings a PR declined checks-failed up to date with the base, so CI runs on a new
  head (scripts/refresh.py). In order, stopping at the first that applies:
  - skip unless exactly one `graph.py list` row of <project-dir>/TASK-GRAPH.md has pr <pr>, with
    status in_review or awaiting_merge, of any milestone (a failed graph read is `failed`);
  - skip when another row with a pr, whose status is not integrated, superseded, or discarded, lists
    the row's id in dependsOn: that PR has an open PR above it, which update-branch would leave behind;
  - skip unless the PR's latest decline (as decline reads it) is checks-failed carrying a head;
  - read <project-dir>/checkpoint.json (missing: {}); not a JSON object, or an `openPRs` or
    `openPRs.<pr>` present and not an object, is `failed`. No gh call comes before this step;
  - read the PR over REST (ghapi.py): a failed read or no head is `failed`;
    skip a PR not OPEN or whose base is not <base-branch>;
  - head not the same commit as the carried head: write it to `openPRs.<pr>.headSha` and print
    `recorded`, or skip when that field already is the same commit;
  - skip when the PR's latest `refresh: #<pr> ` line in reports/run-*.md (logs in name order, lines
    in file order) is `failed` at the same commit as <base-tip>;
  - `gh api repos/<owner>/<repo>/compare/<base-tip>...<head>`: a failed read or no integer
    `behind_by` is `failed`; skip at `behind_by` 0;
  - skip when `lock.py recheck` says this machine lost the manager lock, or cannot tell;
  - one `gh api -X PUT repos/<owner>/<repo>/pulls/<pr>/update-branch -f expected_head_sha=<head>`,
    never repeated: non-zero is `failed` with gh's first stderr line. Then up to
    CODE_FACTORY_REFRESH_READS (default 12) reads of the PR's head, each after
    CODE_FACTORY_REFRESH_INTERVAL seconds (default 5); the first head not the same commit as <head>
    is written to `openPRs.<pr>.headSha` and printed as `pushed`; none within the bound is `failed`.
  The checkpoint write replaces the file atomically (temp file in <project-dir>, then rename), keeps
  every other key and entry field, and creates `openPRs` or the entry when absent; a failed write is
  `failed`, naming the head (after a push: the pushed head, not recorded).
  Two heads are the same commit when one is a prefix of the other. Output:
    (skip: nothing on stdout, one reason line on stderr)            exit 0
    refresh: #<pr> recorded at <base-tip> head <head>               exit 0
    refresh: #<pr> pushed at <base-tip> head <new head>             exit 0
    refresh: #<pr> failed at <base-tip>: <reason>                   exit 1
  It never merges, readies, opens, closes, or force-pushes a PR, and writes no file but
  checkpoint.json.

Exit 2: usage error (argument count, a non-numeric pr, a bad method, pin, admin, class, or head, a
  missing project dir, a trailer or detail holding a line break; for refresh and qualify, a repo
  that is not host/owner/repo; for refresh, an empty base branch, a base tip that is not 7 to 40
  lowercase hex digits, or a refresh environment variable that is not a number of the kind above;
  for qualify, a bad caller, gate, or <checks>, an empty log, or checks 2 to 4 above; for open, an
  unreadable TASK-GRAPH.md, ARCHIVE.md, or run log), with a stderr message; no gh call and no file
  written.
"""
import os
import re
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import declines  # noqa: E402
import ghapi  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402

CLASSES = ("risk", "gate", "stale-body", "stack", "no-head", "checks-pending", "checks-failed", "merge-failed")
USAGE = (
    "usage: merge.py qualify <host/owner/repo> <pr> <project-dir> <batch|babysit|open-pr> <log> <pass|fail> <none|exit:line>\n"
    "       merge.py run <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> <pin> <true|false> [trailer]\n"
    "       merge.py decline <project-dir> <pr> <class> [detail] [head]\n"
    "       merge.py open <project-dir>\n"
    "       merge.py refresh <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>"
)
# POSIX [[:space:]] in the C locale; \s would also take Unicode spaces.
REPO = re.compile(r"[^/ \t\n\r\f\v]+/[^/ \t\n\r\f\v]+/[^/ \t\n\r\f\v]+")
HEX = re.compile(r"[0-9a-f]{7,40}")
PR = re.compile(r"[1-9][0-9]*")
STATE_READS = 6
STATE_WAIT = 2
# What `gh pr merge` refuses without `--admin`.
STOPS = {"BLOCKED": "the base branch's rules prohibit the merge",
         "BEHIND": "the head branch is not up to date with the base branch",
         "DIRTY": "the branch has merge conflicts",
         "UNKNOWN": "GitHub has not computed it"}


class Usage(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise Usage(reason)


def check_qualify(repo, pr, project, caller, log, gate, checks):
    require(REPO.fullmatch(repo), "repo is not host/owner/repo: %s" % repo)
    require(caller in ("batch", "babysit", "open-pr"), "bad caller: %s" % caller)
    require(log, "empty log path")
    require(gate in ("pass", "fail"), "gate is not pass or fail: %s" % gate)
    require(checks == "none" or re.match(r"[0-9]+:", checks), "checks is not none or <exit>:<line>: %s" % checks)
    require("\n" not in checks and "\r" not in checks, "checks holds a line break")


def check_run(repo, pr, project, method, pin, admin, trailer=""):
    require(method in ("squash", "merge", "rebase"), "bad method: %s" % method)
    require(HEX.fullmatch(pin), "bad pin: '%s'" % pin)
    require(admin in ("true", "false"), "admin is not true or false: %s" % admin)
    require("\n" not in trailer and "\r" not in trailer, "trailer holds a line break")


def check_decline(project, pr, cls, detail="", head=""):
    require(cls in CLASSES, "unknown class: %s" % cls)
    require(not head or HEX.fullmatch(head), "bad head: '%s'" % head)
    require("\n" not in detail and "\r" not in detail, "detail holds a line break")


def check_refresh(repo, pr, project, branch, tip):
    require(REPO.fullmatch(repo), "repo is not host/owner/repo: %s" % repo)
    require(branch, "empty base branch")
    require(HEX.fullmatch(tip), "bad base tip: '%s'" % tip)
    require(re.fullmatch(r"[1-9][0-9]*", os.environ.get("CODE_FACTORY_REFRESH_READS") or "12"),
            "CODE_FACTORY_REFRESH_READS is not a positive integer")
    require(re.fullmatch(r"[0-9]+(\.[0-9]+)?", os.environ.get("CODE_FACTORY_REFRESH_INTERVAL") or "5"),
            "CODE_FACTORY_REFRESH_INTERVAL is not a non-negative number")


# subcommand -> (argument counts after it, checker, index of <pr> or None, index of <project-dir>)
SUBCOMMANDS = {
    "qualify": ((7,), check_qualify, 1, 2),
    "open": ((1,), None, None, 0),
    "run": ((6, 7), check_run, 1, 2),
    "decline": ((3, 4, 5), check_decline, 1, 0),
    "refresh": ((5,), check_refresh, 1, 2),
}


def check_args(argv):
    spec = SUBCOMMANDS.get(argv[0] if argv else "")
    if spec is None or len(argv) - 1 not in spec[0]:
        raise Usage("")
    _, checker, pr_at, project_at = spec
    args = argv[1:]
    if checker:
        checker(*args)
    if pr_at is not None:
        require(PR.fullmatch(args[pr_at]), "pr is not a number: %s" % args[pr_at])
    require(os.path.isdir(args[project_at]), "no project dir: %s" % args[project_at])


def first_line(text):
    """The first line holding any character, as `sed -n '/./{p;q}'` prints it."""
    return next((line for line in text.split("\n") if line), "")


def output(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE):
    """(exit code, captured text) of one call with every value its own argument; the text is stdout, or
    stderr when stdout is discarded, with trailing line breaks dropped as `$(...)` drops them."""
    try:
        done = subprocess.run(cmd, stdout=stdout, stderr=stderr)
    except OSError as e:
        return 127, str(e)
    raw = done.stdout if stdout == subprocess.PIPE else done.stderr
    return done.returncode, (raw or b"").decode(errors="replace").rstrip("\n")


def gh_error(*args):
    """(exit code, stderr) of a gh call whose stdout is discarded."""
    return output(["gh", *args], stdout=subprocess.DEVNULL)


def base_branch(project):
    try:
        return nx.frontmatter_value(nx.read(os.path.join(project, "..", "..", "REPO.md")), "baseBranch") or ""
    except Exception:
        traceback.print_exc()
        return ""


def message_field(prep, key):
    return "\n".join(line[len(key):] for line in prep.split("\n") if line.startswith(key)).rstrip("\n")


class Run:
    def __init__(self, repo, pr, project, method, pin, admin, trailer=""):
        self.repo, self.pr, self.project = repo, pr, project
        self.method, self.pin, self.admin, self.trailer = method, pin, admin, trailer

    def clean(self):
        code, out = output(plugin.script_cmd("merge-message", "clean", self.project, self.pr),
                           stderr=subprocess.STDOUT)
        if code != 0:
            print("issue: %s" % (out or "merge-message.py clean failed"))

    def declined(self, detail):
        print("declined #%s merge-failed: %s" % (self.pr, detail))
        self.clean()
        return 3

    def stopped(self):
        """Whether the manager lock is gone, after saying so."""
        why = plugin.lock_lost(self.project)
        if why:
            print("stopped #%s: %s" % (self.pr, why))
            self.clean()
        return bool(why)

    def view(self):
        """The PR, or a GhError."""
        try:
            return ghapi.view_pr(self.repo, self.pr)
        except ValueError as e:
            raise ghapi.GhError(str(e))

    def api(self, method, path, *fields):
        """(exit code, stderr) of one write to the PR over REST."""
        host, slug = self.repo.split("/", 1)
        return gh_error("api", "--hostname", host, "-X", method, "repos/%s/pulls/%s/%s" % (slug, self.pr, path),
                        *fields)

    def mark_ready(self):
        if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
            return self.api("POST", "ccr/ready_for_review")
        return gh_error("pr", "ready", self.pr, "--repo", self.repo)

    def stop(self):
        """Why the base branch's rules forbid the merge, or ""."""
        for left in reversed(range(STATE_READS)):
            try:
                state = self.view()["mergeStateStatus"]
            except ghapi.GhError as e:
                return "merge state read failed: %s" % e
            if state != "UNKNOWN" or not left:
                break
            time.sleep(STATE_WAIT)
        return "merge state %s: %s" % (state, STOPS[state]) if state in STOPS else ""

    def main(self):
        code, prep = output(plugin.script_cmd("merge-message", "prepare", self.repo, self.pr, self.project,
                                              self.method, self.trailer), stderr=subprocess.STDOUT)
        if code != 0:
            print("declined #%s merge-failed: %s"
                  % (self.pr, first_line(prep or "merge-message.py prepare exited %d" % code)))
            return 3
        subject, body = message_field(prep, "subject: "), message_field(prep, "body-file: ")

        # A stacked child still based on its parent's branch would merge into that branch, which a revert
        # on the base branch does not undo.
        try:
            pr = self.view()
        except ghapi.GhError as e:
            return self.declined("PR base read failed: %s" % e)
        base = pr["baseRefName"]
        want = base_branch(self.project)
        if not want:
            return self.declined("no baseBranch in REPO.md")
        if base != want:
            return self.declined("PR base %s is not baseBranch %s" % (base, want))

        if pr["isDraft"]:
            if self.stopped():
                return 5
            code, err = self.mark_ready()
            if code != 0:
                return self.declined("mark ready: %s" % first_line(err or "exited non-zero"))
        why = "" if self.admin == "true" else self.stop()
        if why:
            return self.declined(why)

        fields = ["-f", "merge_method=" + self.method, "-f", "sha=" + self.pin]
        if subject and body:
            fields += ["-f", "commit_title=" + subject, "-F", "commit_message=@" + body]
        if self.stopped():
            return 5
        code, err = self.api("PUT", "merge", *fields)
        if code != 0:
            why = "merge: %s" % first_line(err or "exited non-zero")
            try:
                head = self.view()["headRefOid"]
            except ghapi.GhError:
                head = ""
            if head and not head.startswith(self.pin):
                why += "; head moved from %s to %s" % (self.pin, head)
            return self.declined(why)
        print("merged #%s at %s" % (self.pr, self.pin))
        self.clean()
        return 0


def decline(project, pr, cls, detail="", head=""):
    # Exit 0 even when the run logs cannot be read: the header promises 0 in each case.
    try:
        lines = declines.decline_lines(project, pr, cls, detail, head or None)
    except Exception:
        traceback.print_exc()
        return 0
    sys.stdout.writelines(line + "\n" for line in lines)
    return 0


def hand_off(name, *args):
    cmd = plugin.script_cmd(name, *args)
    os.execv(cmd[0], cmd)


def main(argv):
    try:
        check_args(argv)
    except Usage as e:
        if str(e):
            print("merge.py: %s" % e, file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd in ("qualify", "open"):
        hand_off("automerge", cmd, *args)
    if cmd == "refresh":
        hand_off("refresh", *args)
    if cmd == "decline":
        return decline(*args)
    return Run(*args).main()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

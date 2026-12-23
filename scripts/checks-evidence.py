#!/usr/bin/env python3
"""Decides whether an open PR meets Auto-merge's checks condition at its current head, for a PR
opened in an earlier pass. Reads only: it never readies, merges, or edits a PR.
Usage: checks-evidence.py <host/owner/repo> <pr> <recorded-head> <project-dir> [bound-seconds]
  <recorded-head>  checkpoint.json openPRs.<pr>.headSha; "" when none is recorded
  <project-dir>    holds the run logs, reports/run-*.md; its grandparent is the factory dir whose
                   REPO.md autoMerge.requiredChecks required-checks.py reads, before any gh call
  [bound-seconds]  how long the CI watch may run, default 300; ci-wait.py polls every 30 seconds
The current head is the PR's headRefOid from GitHub, never the recorded head. With requiredChecks
empty, a run-log line `#<pr> babysit: GREEN at <current head>` counts only when the current head
equals the recorded head; with it non-empty no logged GREEN counts, since one predates the
required-name check. Otherwise ci-wait.py runs with --factory and --bound.
Prints one line on stdout: the outcome and the head it judged (ci-wait.py's output goes to stderr).
Exit 0: qualified, by a logged GREEN at the current head or a ci-wait.py pass in this call.
Exit 1: gh pr view failed or returned no head (nothing else ran), or ci-wait.py exited 1.
Exit 2: usage error; no gh call.
Exit 5: autoMerge.requiredChecks could not be read (required-checks.py's stderr says why); no gh
  call, and the line does not read as qualified.
Exit 124: checks still pending at the bound, or a required check still absent or pending (the
  line names each).
Any other non-zero: ci-wait.py's exit (a check failed, no checks, or gh errored).
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

CONFIG = 5
BOUND_REACHED = 124
POSITIVE = re.compile(r"[1-9][0-9]*")
HEAD = re.compile(r"[0-9a-f]{7,40}")
BOUND_LINE = re.compile(r"ci-wait\.(?:sh|py): bound [0-9]*s reached; required checks absent or pending: (.*)")
USAGE = "usage: checks-evidence.py <host/owner/repo> <pr> <recorded-head> <project-dir> [bound-seconds]"


def usage():
    print(USAGE, file=sys.stderr)
    sys.exit(2)


def dirname(path):
    """dirname(1): trailing slashes are ignored, so `a/b/` has the parent `a`."""
    stripped = path.rstrip("/")
    if not stripped:
        return "/" if path else "."
    return os.path.dirname(stripped) or "."


def required_names(pr, factory):
    """The stdout of required-checks, trailing newlines stripped; exits 5 when it fails."""
    try:
        done = subprocess.run(plugin.script_cmd("required-checks", factory), stdout=subprocess.PIPE,
                              text=True, errors="replace")
        failed = done.returncode != 0
    except OSError as e:
        print(f"checks-evidence.py: cannot run required-checks: {e}", file=sys.stderr)
        failed = True
    if failed:
        print(f"#{pr}: checks not judged (autoMerge.requiredChecks in {factory}/REPO.md is unreadable)")
        sys.exit(CONFIG)
    return done.stdout.rstrip("\n")


def current_head(pr, repo):
    """The head gh reports; exits 1 with the `no current head` line when there is none."""
    try:
        done = subprocess.run(["gh", "pr", "view", pr, "--repo", repo, "--json", "headRefOid",
                               "--jq", ".headRefOid"], stdout=subprocess.PIPE, text=True, errors="replace")
        failed = done.returncode != 0
    except OSError:
        failed = True
    if failed:
        print(f"#{pr}: no current head (gh pr view failed)")
        sys.exit(1)
    head = done.stdout.rstrip("\n")
    if not HEAD.fullmatch(head):
        print(f"#{pr}: no current head (gh pr view returned '{head}')")
        sys.exit(1)
    return head


def logged_green(project, pr, head):
    """Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character
    other than 0-9 and a-f, or by the end of the line."""
    green = re.compile(re.escape(f"#{pr} babysit: GREEN at {head}") + r"(?:[^0-9a-f]|$)")
    for path in sorted(glob.glob(os.path.join(glob.escape(project), "reports", "run-*.md"))):
        try:
            with open(path, errors="replace", newline="") as f:
                text = f.read()
        except OSError:
            continue
        if any(green.search(line) for line in text.split("\n")):
            return True
    return False


def run_ci_wait(repo, pr, factory, bound):
    """Runs ci-wait with its stdout on our stderr; returns (exit code as bash reports it, its stderr text)."""
    sys.stderr.flush()
    with tempfile.TemporaryFile() as errs:
        try:
            cmd = plugin.script_cmd("ci-wait", repo, pr, "30", "--factory", factory, "--bound", bound)
            code = subprocess.run(cmd, stdout=2, stderr=errs).returncode
        except OSError as e:
            print(f"checks-evidence.py: cannot run ci-wait: {e}", file=sys.stderr)
            code = 127
        errs.seek(0)
        data = errs.read()
    sys.stderr.buffer.write(data)
    sys.stderr.buffer.flush()
    return 128 - code if code < 0 else code, data.decode("utf-8", "replace")


def main(argv):
    if len(argv) not in (4, 5):
        usage()
    repo, pr, recorded, project = argv[:4]
    bound = argv[4] if len(argv) == 5 else "300"
    if not (repo and project and POSITIVE.fullmatch(pr) and POSITIVE.fullmatch(bound)):
        usage()
    factory = dirname(dirname(project))
    required = required_names(pr, factory)
    head = current_head(pr, repo)
    if not required and head == recorded and logged_green(project, pr, head):
        print(f"#{pr}: qualified at {head} (logged babysit GREEN)")
        return 0
    code, errs = run_ci_wait(repo, pr, factory, bound)
    if code == 0:
        print(f"#{pr}: qualified at {head} (checks passed)")
    elif code == BOUND_REACHED:
        missing = "\n".join(m.group(1) for m in map(BOUND_LINE.fullmatch, errs.split("\n")) if m)
        if missing:
            print(f"#{pr}: not qualified at {head} (required checks absent or pending after {bound}s: {missing})")
        else:
            print(f"#{pr}: not qualified at {head} (checks still pending after {bound}s)")
    else:
        print(f"#{pr}: not qualified at {head} (ci-wait.py exited {code})")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

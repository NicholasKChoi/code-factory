#!/usr/bin/env python3
"""The manager's stale PR body bookkeeping (manage.md, Batch gate, Stale PR body): the saved-body
files tech-lead's pr.py writes, and the `needs-you:` / `resolved:` lines in the project's run logs.
Usage: stale-body.py check <host/owner/repo> <project-dir> <log> [<pr>...]
       stale-body.py sweep <project-dir> <log>
       stale-body.py resolve <project-dir> <log> <pr> <rewritten|superseded|replaced>
       stale-body.py unsaved <project-dir> <log> <pr> <next.py exit>
       stale-body.py open <project-dir> [<pr>]
  <log>   the current run log; every line this script logs is appended there as `HH:MM <line>`
          and also printed. Run logs are <project-dir>/reports/run-*.md, read in name order.
  <file>  in a line is the path relative to <project-dir>: reports/pr-<n>-stale-body-<k>.md

Items. A file reports/pr-<n>-stale-body-<k>.md is an open item while it exists. A line
  `needs-you: PR #<n> body retry failed for <file>: ...`, `needs-you: PR #<n> head moved after
  <file> ...`, or `needs-you: PR #<n> body rewrite unsaved ...` (file key `unsaved`) is open until a
  later `resolved: PR #<n> <file|unsaved> (...)` line (further down the same log, or in a later
  log). A needs-you line is logged only when no open line of the same kind exists for that PR and
  file. Closing a file deletes it and logs `resolved: PR #<n> <file> (<reason>)`.

check: for each <pr> (default: every PR with a file or an open unsaved line), reads
  `gh pr view <pr> --json state,headRefOid`.
  merged or closed: closes each file and an open unsaved line (`merged` or `closed`); no PATCH.
  open: of several files keeps the highest <k> and closes the rest (`superseded`). When the kept
    file's first line is `<!-- stale-body head: <SHA> -->` and SHA equals the head, PATCHes the
    body from the file once: success closes it (`retried`); failure logs `needs-you: PR #<n> body
    retry failed for <file>: <command>`. Otherwise sends no PATCH and logs `needs-you: PR #<n> head
    moved after <file> was written; replace the PR body by hand with one written for the current
    head, then delete <file>`.
  a failed read logs `issue: PR #<n> state read failed: <detail>` and changes nothing.
  Then runs sweep, and prints `open #<n> stale-body` for each checked PR that still has a file and
  `open #<n> unsaved` for each with an open unsaved line.
sweep: logs `resolved: PR #<n> <file> (deleted by owner)` for each open retry-failed or head-moved
  line whose file no longer exists. Reads no PR, sends no PATCH, deletes no file.
resolve: after a tech-lead report on <pr>. rewritten: closes every file and an open unsaved line
  (`rewritten`). superseded (a new file was saved): closes every file but the highest <k>, and an
  open unsaved line (`superseded`). replaced (the owner replaced the body): closes an open unsaved
  line (`replaced by owner`).
unsaved: logs `needs-you: PR #<n> body rewrite unsaved (next.py exit <code>): replace the PR body
  by hand with one written for the current head, then tell the manager`.
open: prints every open needs-you line (without its time prefix), for <pr> or every PR. Logs nothing.
Exit 0: done, and for check no checked PR has an open item. 3: check left an open item. 2: usage
  error, with a stderr message and no gh call or change.
"""
import glob, os, re, subprocess, sys, time

USAGE = [line.replace("Usage:", "usage:", 1) for line in __doc__.splitlines()
         if line.startswith(("Usage: ", "       stale-body.py "))]


def usage(message=""):
    if message:
        print("stale-body.py: " + message, file=sys.stderr)
    print("\n".join(USAGE), file=sys.stderr)
    sys.exit(2)


def num(value):
    if not re.fullmatch(r"[1-9][0-9]*", value):
        usage("pr is not a number: " + value)


argv = sys.argv[1:]
cmd, n = (argv[0] if argv else ""), len(argv)
if cmd == "check" and 4 <= n <= 99:
    if "/" not in argv[1]:
        usage("repo is not host/owner/repo: " + argv[1])
    for p in argv[4:]:
        num(p)
elif cmd == "sweep" and n == 3:
    pass
elif cmd == "resolve" and n == 5:
    num(argv[3])
    if argv[4] not in ("rewritten", "superseded", "replaced"):
        usage("bad reason: " + argv[4])
elif cmd == "unsaved" and n == 5:
    num(argv[3])
    if not re.fullmatch(r"[0-9]+", argv[4]):
        usage("bad exit: " + argv[4])
elif cmd == "open" and n in (2, 3):
    if n == 3:
        num(argv[2])
else:
    usage()
first = 2 if cmd == "check" else 1
if not os.path.isdir(argv[first]):
    usage("no project dir: " + argv[first])
if cmd != "open" and not argv[first + 1]:
    usage("no log path")

cmd, args = sys.argv[1], sys.argv[2:]
if cmd == "check":
    repo, project, log, prs = args[0], args[1], args[2], args[3:]
elif cmd == "open":
    project, log, prs = args[0], None, args[1:]
else:
    project, log = args[0], args[1]
reports = os.path.join(project, "reports")
NEEDS = re.compile(r"needs-you: PR #(\d+) (?:body retry failed for (\S+):|head moved after (\S+) was"
                   r"|body rewrite unsaved)")
RESOLVED = re.compile(r"resolved: PR #(\d+) (\S+) \(")


def scan():
    """Open needs-you lines: {(pr, file, kind): text}, in log order."""
    open_ = {}
    for path in sorted(glob.glob(os.path.join(reports, "run-*.md"))):
        with open(path, errors="replace") as f:
            for line in f:
                if m := RESOLVED.search(line):
                    for key in [k for k in open_ if k[0] == m.group(1) and k[1] == m.group(2)]:
                        del open_[key]
                elif m := NEEDS.search(line):
                    file = m.group(2) or m.group(3) or "unsaved"
                    kind = "retry" if m.group(2) else "moved" if m.group(3) else "unsaved"
                    open_[(m.group(1), file, kind)] = line[line.index("needs-you:"):].rstrip("\n")
    return open_


def emit(line):
    with open(log, "a") as f:
        f.write("%s %s\n" % (time.strftime("%H:%M"), line))
    print(line)


def files(pr):
    """[(k, relpath)] of the PR's saved bodies, lowest k first."""
    out = []
    for path in glob.glob(os.path.join(reports, "pr-%s-stale-body-*.md" % pr)):
        m = re.fullmatch(r"pr-%s-stale-body-(\d+)\.md" % pr, os.path.basename(path))
        if m:
            out.append((int(m.group(1)), os.path.relpath(path, project)))
    return sorted(out)


def close(pr, rel, reason):
    try:
        os.remove(os.path.join(project, rel))
    except FileNotFoundError:
        pass
    emit("resolved: PR #%s %s (%s)" % (pr, rel, reason))


def close_unsaved(pr, reason):
    if any(k[0] == pr and k[2] == "unsaved" for k in scan()):
        emit("resolved: PR #%s unsaved (%s)" % (pr, reason))


def once(pr, rel, kind, line):
    if (pr, rel, kind) not in scan():
        emit(line)


def sweep():
    for (pr, rel, kind) in list(scan()):
        if kind != "unsaved" and not os.path.exists(os.path.join(project, rel)):
            emit("resolved: PR #%s %s (deleted by owner)" % (pr, rel))


if cmd == "open":
    for (pr, _, _), text in scan().items():
        if not prs or pr == prs[0]:
            print(text)
    sys.exit(0)

if cmd == "sweep":
    sweep()
    sys.exit(0)

if cmd == "unsaved":
    pr, code = args[2], args[3]
    once(pr, "unsaved", "unsaved",
         "needs-you: PR #%s body rewrite unsaved (next.py exit %s): replace the PR body by hand with "
         "one written for the current head, then tell the manager" % (pr, code))
    sys.exit(0)

if cmd == "resolve":
    pr, reason = args[2], args[3]
    have = files(pr)
    if reason == "rewritten":
        for _, rel in have:
            close(pr, rel, "rewritten")
        close_unsaved(pr, "rewritten")
    elif reason == "superseded":
        for _, rel in have[:-1]:
            close(pr, rel, "superseded")
        close_unsaved(pr, "superseded")
    else:
        close_unsaved(pr, "replaced by owner")
    sys.exit(0)

# check
if not prs:
    found = {os.path.basename(p).split("-")[1] for p in glob.glob(os.path.join(reports, "pr-*-stale-body-*.md"))}
    found |= {k[0] for k in scan() if k[2] == "unsaved"}
    prs = sorted(found, key=int)
host, slug = repo.split("/", 1)
for pr in prs:
    view = subprocess.run(["gh", "pr", "view", pr, "--repo", repo, "--json", "state,headRefOid",
                           "-q", ".state + \" \" + .headRefOid"], capture_output=True, text=True)
    if view.returncode != 0 or len(view.stdout.split()) != 2:
        detail = (view.stderr.strip().splitlines() or ["no state"])[0]
        emit("issue: PR #%s state read failed: %s" % (pr, detail))
        continue
    state, head = view.stdout.split()
    if state in ("MERGED", "CLOSED"):
        reason = state.lower()
        for _, rel in files(pr):
            close(pr, rel, reason)
        close_unsaved(pr, reason)
        continue
    have = files(pr)
    for _, rel in have[:-1]:
        close(pr, rel, "superseded")
    if not have:
        continue
    rel = have[-1][1]
    path = os.path.join(project, rel)
    with open(path, errors="replace") as f:
        first = f.readline()
    m = re.fullmatch(r"<!-- stale-body head: ([0-9a-f]{40}) -->\s*", first)
    if m and m.group(1) == head:
        command = ["gh", "api", "--hostname", host, "-X", "PATCH", "repos/%s/pulls/%s" % (slug, pr),
                   "-F", "body=@%s" % path]
        if subprocess.run(command, capture_output=True).returncode == 0:
            close(pr, rel, "retried")
        else:
            once(pr, rel, "retry", "needs-you: PR #%s body retry failed for %s: %s"
                 % (pr, rel, " ".join(command)))
    else:
        once(pr, rel, "moved", "needs-you: PR #%s head moved after %s was written; replace the PR body "
             "by hand with one written for the current head, then delete %s" % (pr, rel, rel))
sweep()
left = 0
opened = scan()
for pr in prs:
    if files(pr):
        print("open #%s stale-body" % pr); left = 1
    if any(k[0] == pr and k[2] == "unsaved" for k in opened):
        print("open #%s unsaved" % pr); left = 1
sys.exit(3 if left else 0)

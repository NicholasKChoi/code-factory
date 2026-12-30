#!/usr/bin/env python3
"""Opens a task's draft PR and writes PR bodies for the tech-lead gate (agents/tech-lead.md), so the
title rule and every gh call live here, with each value passed to gh as one argument.
Usage: pr.py title <project-dir> <id>...
       pr.py create <host/owner/repo> <project-dir> <base> <branch> <id>...
       pr.py body <host/owner/repo> <project-dir> <pr> <body-file> <head-sha> [<id>...]
       pr.py footer <host/owner/repo> <pr> <marker> <footer-file>
       pr.py base <host/owner/repo> <pr> <base>
  <project-dir>  holds TASK-GRAPH.md and the ticket files its `ticket` cells name
  <id>...        the PR's tickets (graph ids)

title: prints `<badge> <text>`. The badge comes from each ticket's `Type`: Feature `feat:`, Bug
  `fix:`, Chore `chore:`, Docs `docs:`; tickets of mixed type take the highest, in the order
  feat > fix > chore > docs. The text is the title of the highest-type ticket (the first in graph
  order on a tie): its `# <id>: <title>` heading with the id and colon removed. The title carries
  no ticket id, milestone id, or `#<n>` beyond what the ticket title itself says.
create: opens a draft PR with an empty body: `gh api -X POST repos/<owner>/<repo>/pulls -F draft=true`
  with title, head, base, and body as raw string fields (REST: ghapi.py says why). Prints
  `created #<n> <url>`. A standalone PR (any given id has milestone `none`) bases on the base branch:
  when <base> equals the `branch` cell of any graph row, it prints a stderr message naming <base>
  and exits 2 with no gh call. A milestone id with any base is not checked.
body: `gh api -X PATCH repos/<owner>/<repo>/pulls/<pr> -F body=@<body-file>`, plus
  `-f title=<title>` (a raw string field) when ids are given (an update, so a change in ticket
  types reaches the title). Prints `body #<pr> rewritten`. When the PATCH fails, saves the body to
  the path `next.py <project-dir> report pr-<pr> stale-body` prints, its first line
  `<!-- stale-body head: <head-sha> -->` and the rest the body file, and prints
  `body #<pr> failed: <first stderr line>; saved <path>`; when next.py exits non-zero or prints no
  path, saves nothing and prints `body #<pr> failed: <first stderr line>; unsaved (next.py exit <c>)`.
  The title is never saved; a later rewrite sets it.
footer: reads the PR body over REST (ghapi.py), keeps every character before the first
  `<!-- <marker> -->` (the marker is matched as plain text), replaces from that comment to the end
  with the contents of <footer-file> (appended when the body has no marker; an empty body gives the
  footer alone), checks the file it will send still begins with the old text above the marker, and PATCHes it as `-F body=@<file>`. Prints
  `footer #<pr> rewritten`. A failed read, a failed check, or a failed PATCH prints one line
  `failed: <why>`, and the first two send no PATCH, so a failed read never sends the footer as the
  whole body.
  <footer-file> must contain `<!-- <marker> -->`, which an empty file does not.
base: reads the PR's current base over REST (ghapi.py). When it already equals <base>, sends no
  PATCH and prints `base #<pr> unchanged`. Otherwise PATCHes
  `-f base=<base>` (a raw string field) and prints `base #<pr> set to <base>`. A failed read or
  PATCH prints one line `failed: <why>` and exits 1; a failed read sends no PATCH.
  <base> must be a branch name `git check-ref-format --branch` accepts and not start with `-`.
Exit 0: done. 1: the gh call failed (create, or footer's or base's read or PATCH), a ticket could not be read
  (title/create/body), or footer's check failed (one stdout line `failed: <why>`; for a read or
  check failure no PATCH). 3: PATCH failed, body saved. 4: PATCH failed, nothing saved. 2: usage
  error (argument count, a non-numeric pr, a bad sha, a missing project dir or body file, an empty
  marker, a missing, empty, or marker-less footer file, an invalid base branch name) or create's
  refusal of a standalone PR stacked on a graph row's branch, with a stderr message and no gh call.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ghapi  # noqa: E402
import mdtable  # noqa: E402
import plugin  # noqa: E402

USAGE = [line.replace("Usage:", "usage:", 1) for line in __doc__.splitlines()
         if line.startswith(("Usage: ", "       pr.py "))]
BADGE = {"Feature": "feat:", "Bug": "fix:", "Chore": "chore:", "Docs": "docs:"}
RANK = ["feat:", "fix:", "chore:", "docs:"]
NUMBER = re.compile(r"[1-9][0-9]*")
FULL_SHA = re.compile(r"[0-9a-f]{40}")


class Failed(Exception):
    """A one-line `failed: ...` outcome that exits 1."""


def usage(message=""):
    if message:
        print("pr.py: " + message, file=sys.stderr)
    print("\n".join(USAGE), file=sys.stderr)
    sys.exit(2)


def first_line(text):
    return next((line for line in text.split("\n") if line), "")


def run_gh(args):
    """(exit code, stdout, stderr)."""
    try:
        done = subprocess.run(["gh", *args], capture_output=True)
    except OSError as e:
        return 127, "", "gh: %s" % e.strerror
    return done.returncode, done.stdout.decode(errors="replace"), done.stderr.decode(errors="replace").rstrip("\n")


def view(repo, pr):
    try:
        return ghapi.view_pr(repo, pr)
    except (ghapi.GhError, ValueError) as e:
        raise Failed("failed: %s" % e)


def read_graph(project, need):
    try:
        with open(os.path.join(project, "TASK-GRAPH.md")) as f:
            return mdtable.rows(f.read(), need, where="TASK-GRAPH.md")
    except (mdtable.TableError, OSError) as e:
        raise Failed(str(e))


def pr_title(project, ids):
    graph = read_graph(project, {"id", "ticket"})
    rows = {}
    for order, row in enumerate(graph):
        if row["id"] in ids:
            rows[row["id"]] = (order, row["ticket"])
    best = None
    for tid in ids:
        if tid not in rows:
            raise Failed("failed: no graph row for %s" % tid)
        order, ticket = rows[tid]
        try:
            with open(os.path.join(project, ticket)) as f:
                text = f.read()
        except OSError:
            raise Failed("failed: cannot read ticket %s" % ticket)
        kind = re.search(r"(?m)^\s*-?\s*\**Type\**:?\**:?\s*(\w+)", text)
        head = re.search(r"(?m)^# %s:\s*(.+?)\s*$" % re.escape(tid), text)
        if not kind or kind.group(1) not in BADGE:
            raise Failed("failed: %s has no Feature, Bug, Chore, or Docs Type" % ticket)
        if not head:
            raise Failed("failed: %s has no '# %s: <title>' heading" % (ticket, tid))
        key = (RANK.index(BADGE[kind.group(1)]), order)
        if best is None or key < best[0]:
            best = (key, "%s %s" % (BADGE[kind.group(1)], head.group(1)))
    return best[1]


def title_or_failed(project, ids):
    try:
        return pr_title(project, ids)
    except Failed as e:
        text = str(e)
        raise Failed(text if text.startswith("failed: ") else "failed: " + text)


def stacked_standalone(project, base, ids):
    rows = read_graph(project, {"id", "milestone", "branch"})
    standalone = any(r["id"] in ids and r["milestone"] == "none" for r in rows)
    return bool(standalone and base and any(r["branch"] == base for r in rows))


def reasons(answer):
    """The messages in GitHub's error answer: gh's stderr says only `Validation Failed`, not that, say, a PR
    already exists."""
    try:
        return [e["message"] for e in json.loads(answer)["errors"] if isinstance(e.get("message"), str)]
    except (ValueError, KeyError, TypeError, AttributeError):
        return []


def create(repo, project, base, branch, ids):
    try:
        refused = stacked_standalone(project, base, ids)
    except Failed as e:
        raise Failed("failed: cannot read the task graph: %s" % first_line(str(e)))
    if refused:
        print("pr.py: refused base %s: a standalone PR bases on the base branch, not another task's branch"
              % base, file=sys.stderr)
        sys.exit(2)
    title = title_or_failed(project, ids)
    code, out, err = run_gh(api_args(repo, "POST", "pulls") + [
        "-F", "draft=true", "-f", "title=" + title, "-f", "head=" + branch, "-f", "base=" + base, "-f", "body="])
    if code:
        raise Failed("failed: gh api: %s" % "; ".join([first_line(err or "gh api exited non-zero"), *reasons(out)]))
    try:
        made = json.loads(out)
        print("created #%d %s" % (made["number"], made["html_url"]))
    except (ValueError, KeyError, TypeError):
        raise Failed("failed: gh api: the PR may be open, but the answer names no PR")


def api_args(repo, method, path):
    host, slug = repo.split("/", 1)[0], repo.split("/", 1)[-1]
    return ["api", "--hostname", host, "-X", method, "repos/%s/%s" % (slug, path)]


def patch_args(repo, pr):
    return api_args(repo, "PATCH", "pulls/" + pr)


def base(repo, pr, target):
    if view(repo, pr)["baseRefName"] == target:
        print("base #%s unchanged" % pr)
        return
    code, _, err = run_gh(patch_args(repo, pr) + ["-f", "base=" + target])
    if code:
        raise Failed("failed: gh api: %s" % first_line(err or "gh api exited non-zero"))
    print("base #%s set to %s" % (pr, target))


def footer(repo, pr, marker, file):
    old = view(repo, pr)["body"].encode()
    try:
        with open(file, "rb") as f:
            text = f.read()
    except OSError:
        raise Failed("failed: could not splice the footer")
    at = old.find(os.fsencode("<!-- %s -->" % marker))
    if at < 0:
        at = len(old)
    new = old[:at] + text
    if at > 0 and new[:at] != old[:at]:
        raise Failed("failed: new body does not begin with the old text above the marker")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "new")
        with open(path, "wb") as f:
            f.write(new)
        code, _, err = run_gh(patch_args(repo, pr) + ["-F", "body=@" + path])
    if code:
        raise Failed("failed: gh api: %s" % first_line(err or "gh api exited non-zero"))
    print("footer #%s rewritten" % pr)


def body(repo, project, pr, file, sha, ids):
    args = patch_args(repo, pr) + ["-F", "body=@" + file]
    if ids:
        args += ["-f", "title=" + title_or_failed(project, ids)]
    code, _, err = run_gh(args)
    if not code:
        print("body #%s rewritten" % pr)
        return 0
    why = first_line(err or "gh api exited non-zero")
    path = ""
    try:
        done = subprocess.run(plugin.script_cmd("next", project, "report", "pr-" + pr, "stale-body"),
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        code, path = done.returncode, done.stdout.decode(errors="replace").rstrip("\n")
        code = code if code >= 0 else 128 - code
    except OSError:
        code = 127
    if code or not path:
        print("body #%s failed: %s; unsaved (next.py exit %d)" % (pr, why, code))
        return 4
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(file, "rb") as f, open(path, "wb") as out:
            out.write(("<!-- stale-body head: %s -->\n" % sha).encode() + f.read())
    except OSError as e:
        print("pr.py: %s" % e, file=sys.stderr)
    print("body #%s failed: %s; saved %s" % (pr, why, path))
    return 3


def main(argv):
    cmd, n = (argv[0] if argv else ""), len(argv)
    if cmd == "title":
        n >= 3 or usage()
        project, ids = argv[1], argv[2:]
    elif cmd == "create":
        n >= 6 or usage()
        repo, project, base_branch, branch, ids = argv[1], argv[2], argv[3], argv[4], argv[5:]
    elif cmd == "body":
        n >= 6 or usage()
        repo, project, pr, file, sha, ids = *argv[1:6], argv[6:]
        NUMBER.fullmatch(pr) or usage("pr is not a number: " + pr)
        FULL_SHA.fullmatch(sha) or usage("head-sha is not a full SHA: " + sha)
        os.path.isfile(file) or usage("no body file: " + file)
    elif cmd == "footer":
        n == 5 or usage()
        repo, pr, marker, file = argv[1:]
        NUMBER.fullmatch(pr) or usage("pr is not a number: " + pr)
        marker or usage("empty marker")
        try:
            with open(file, "rb") as f:
                found = os.fsencode("<!-- %s -->" % marker) in f.read()
        except OSError:
            found = False
        found or usage("footer file is missing or lacks <!-- %s -->: %s" % (marker, file))
    elif cmd == "base":
        n == 4 or usage()
        repo, pr, target = argv[1:]
        NUMBER.fullmatch(pr) or usage("pr is not a number: " + pr)
        if target.startswith("-") or subprocess.run(["git", "check-ref-format", "--branch", target],
                                                   capture_output=True).returncode:
            usage("not a usable branch name: " + target)
    else:
        usage()
    if cmd in ("title", "create", "body") and not os.path.isdir(project):
        usage("no project dir: " + project)
    try:
        if cmd == "title":
            print(title_or_failed(project, ids))
        elif cmd == "create":
            create(repo, project, base_branch, branch, ids)
        elif cmd == "base":
            base(repo, pr, target)
        elif cmd == "footer":
            footer(repo, pr, marker, file)
        else:
            return body(repo, project, pr, file, sha, ids)
    except Failed as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

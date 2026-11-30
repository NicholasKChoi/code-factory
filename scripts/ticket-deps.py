#!/usr/bin/env python3
"""Adds to a new ticket's Depends on every open task that touches one of its files.

Usage: ticket-deps.py [--repo-md <REPO.md>] <TASK-GRAPH.md> <ticket file>

Takes the ticket's Scope paths (before `**Out of scope:**`). For every other graph row whose status is
not integrated, superseded, or discarded, it takes that row's ticket-file Scope paths plus, when the row
has a `pr`, the files of that PR from `gh pr view <pr> --repo <host>/<repo> --json files` (read-only;
host and repo from REPO.md). A failed `gh` call prints `unavailable: PR <n> ...` and the row's Scope
paths alone are used.
Paths listed in REPO.md `hubFiles` (empty when absent) are skipped on both sides: their conflicts are
mechanical and left to the rebase agent.
When a path remains shared and the ticket's Depends on does not already reach the row (directly or
through other tickets), and the row does not already reach the ticket, the row's id is added to the
ticket file's `Depends on` field (replacing `none`, else appended after `, `) and one line
`<ticket> depends on <row>: <path> (from the row's ticket|PR <n>)` is printed.
REPO.md is --repo-md, else the one in the state dir above the ticket's projects/<slug>/tickets/.
Exit 0 whether or not anything was added; exit 1 with a message for an unreadable graph or ticket.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GH_TIMEOUT = 60


def load_lint():
    spec = importlib.util.spec_from_file_location("ticket_lint", os.path.join(HERE, "ticket-lint.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lint = load_lint()


def read_scope(path):
    return set(lint.scope_paths(lint.blank_comments(open(path).read()).split("\n")))


def repo_slug(repo_md):
    found = {}
    for line in open(repo_md):
        m = re.match(r"^(host|repo):\s*(\S+)", line)
        if m:
            found.setdefault(m.group(1), m.group(2))
    return "%s/%s" % (found["host"], found["repo"]) if len(found) == 2 else None


def pr_files(pr, slug):
    """(paths, None), or (set(), why) when gh cannot answer."""
    if not slug:
        return set(), "no host and repo in REPO.md"
    try:
        done = subprocess.run(["gh", "pr", "view", pr, "--repo", slug, "--json", "files"],
                              capture_output=True, text=True, timeout=GH_TIMEOUT)
        if done.returncode != 0:
            return set(), done.stderr.strip() or "gh exited %d" % done.returncode
        return {f["path"] for f in json.loads(done.stdout)["files"]}, None
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as e:
        return set(), str(e)


def add_dependency(path, new_ids):
    lines = open(path).read().split("\n")
    for i, line in enumerate(lines):
        m = lint.FIELD_RE.match(line)
        if m and m.group(1) == "Depends on":
            value = m.group(2).strip()
            joined = ", ".join(new_ids)
            lines[i] = "- **Depends on**: " + (joined if value.lower() == "none" or not value
                                                else "%s, %s" % (value, joined))
            break
    else:
        raise ValueError("no Depends on field")
    with open(path, "w") as f:
        f.write("\n".join(lines))


def main(argv):
    repo_md = None
    if argv[:1] == ["--repo-md"] and len(argv) > 1:
        repo_md, argv = argv[1], argv[2:]
    if len(argv) != 2:
        print("usage: ticket-deps.py [--repo-md <REPO.md>] <TASK-GRAPH.md> <ticket file>", file=sys.stderr)
        return 1
    graph_path, ticket = argv
    try:
        graph = lint.read_graph(graph_path)
        mine = lint.ticket_id(ticket)
        scope = read_scope(ticket)
        repo_md = lint.find_state_file(ticket, "REPO.md", repo_md)
        hubs = {p for p, _ in lint.read_critical_paths(repo_md, "hubFiles")} if repo_md else set()
        slug = repo_slug(repo_md) if repo_md else None
    except (OSError, UnicodeDecodeError) as e:
        print("ticket-deps.py: %s" % e, file=sys.stderr)
        return 1
    project = os.path.dirname(os.path.abspath(graph_path))
    files = {i: os.path.join(project, r["ticket"]) for i, r in graph.items() if r.get("ticket")}
    files[mine] = ticket
    deps = {i: lint.depends_on(f) for i, f in files.items() if os.path.isfile(f)}
    scope -= hubs
    added = []
    for rid, row in graph.items():
        if rid == mine or row.get("status") in lint.DONE:
            continue
        if lint.reaches(deps, mine, rid) or lint.reaches(deps, rid, mine):
            continue
        from_ticket = scope & (read_scope(files[rid]) - hubs if os.path.isfile(files.get(rid, "")) else set())
        pr = row.get("pr", "").lstrip("#")
        from_pr = set()
        if pr and scope:
            theirs, why = pr_files(pr, slug)
            if why:
                print("unavailable: PR %s files (%s); using %s Scope paths only" % (pr, why, rid))
            from_pr = scope & (theirs - hubs)
        shared, origin = (from_ticket, "%s ticket" % rid) if from_ticket else (from_pr, "PR %s" % pr)
        if shared:
            print("%s depends on %s: %s (from %s)" % (mine, rid, sorted(shared)[0], origin))
            added.append(rid)
            deps[mine] = deps.get(mine, set()) | {rid}
    if added:
        try:
            add_dependency(ticket, added)
        except (OSError, ValueError) as e:
            print("ticket-deps.py: %s: %s" % (ticket, e), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

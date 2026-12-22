#!/usr/bin/env python3
r"""Prepares the commit message of an Auto-merge `gh pr merge` call, and removes it afterwards.
Reads only: it never creates, readies, merges, or edits a PR.
Usage: merge-message.py prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]
       merge-message.py clean <project-dir> <pr>
  <project-dir>  holds PROJECT.md (idPrefix), TASK-GRAPH.md, the ticket files, and reports/
  [trailer]      the co-author trailer line; empty or absent: none
prepare with rebase: no gh call, no file, no output (each commit keeps its own message).
prepare with squash or merge: reads `gh pr view <pr> --json title,body`, the graph rows whose `pr`
cell is <pr>, and each row's ticket file (the `ticket` cell, relative to <project-dir>); writes the
body to the path `next.py <project-dir> report pr-<pr> merge-body` prints, and prints two lines:
  subject: <the PR title as read, no suffix>
  body-file: <absolute path>
The body file holds, in order: the summary lines, a blank line, `Source: <kinds>` (omitted when
no kind is found), `Merge risk: <tier>`, `Pipeline: <kind>`, then a blank line and the trailer
when one is given. The PR body is read with \r\n or \n line ends; no \r reaches the file.
  Summary: the first two lines of the PR body's `## Summary` section left after dropping empty
    lines and any line holding `#<digits>`, `<idPrefix>-<digits>`, a whole-word `Q<digits>` or
    `M<digits>`, `.claude/code-factory`, or a state file name (REPO.md, CONTEXT.md, INVARIANTS.md,
    LESSONS.md, BACKLOG.md, spec-checklist.md, PROJECT.md, MILESTONES.md, TASK-GRAPH.md,
    checkpoint.json). No section or no line left: no summary lines and no leading blank line.
  Source: the kinds found in any ticket's `Source` field, each once, in this order. Each word
    matches as a whole word, case-insensitively, so `reviewer` is not review:
      GitHub issue      `GitHub issue #<digits>`
      design            design
      RCA               an `-rca.md` path, or RCA
      discovery report  discovery
      retro             retro
      backlog item      backlog
      review follow-up  review, tech-lead, implementer, or spec-gate
      owner answer      owner, or `Q<digits>`
  Merge risk: the bold first token (low, medium, or high) of the PR body's `## Merge risk` section.
  Pipeline: milestone when a row's `milestone` cell is neither empty nor none, else docs when every
    ticket's Type is Docs, else standalone.
clean: removes every reports/pr-<pr>-merge-body-<k>.md and no other file.
Exit 0: prepared (or rebase); clean left no merge-body file of the PR.
Exit 1: prepare failed, with one stdout line `#<pr>: <step> failed: <detail>` and no body file
  left from this call; or clean could not remove a file, with a stdout line naming its path.
Exit 2: usage error (argument count, a non-numeric pr, an unknown subcommand or method, a missing
  project dir, a trailer holding a line break), with a stderr message; no gh call and no file.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plugin  # noqa: E402

USAGE = ("usage: merge-message.py prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]\n"
         "       merge-message.py clean <project-dir> <pr>")
STATE_FILES = ("REPO.md", "CONTEXT.md", "INVARIANTS.md", "LESSONS.md", "BACKLOG.md",
               "spec-checklist.md", "PROJECT.md", "MILESTONES.md", "TASK-GRAPH.md",
               "checkpoint.json")
KINDS = [
    ("GitHub issue", r"\bGitHub issue #\d+\b"),
    ("design", r"\bdesign\b"),
    ("RCA", r"\bRCA\b"),
    ("discovery report", r"\bdiscovery\b"),
    ("retro", r"\bretro\b"),
    ("backlog item", r"\bbacklog\b"),
    ("review follow-up", r"\b(?:review|tech-lead|implementer|spec-gate)\b"),
    ("owner answer", r"\bowner\b|\bQ\d+\b"),
]


class Failure(Exception):
    def __init__(self, step, detail):
        super().__init__(step, detail)
        self.step, self.detail = step, detail


def read(path, step, detail):
    try:
        with open(path, newline="") as f:
            return f.read()
    except OSError:
        raise Failure(step, detail) from None


def section(lines, name):
    """Lines after the `## <name>` heading, up to the next heading."""
    out, inside = [], False
    for line in lines:
        if re.match(r"#{1,6} ", line):
            if inside:
                break
            inside = line.strip() == "## " + name
        elif inside:
            out.append(line)
    return out


def field(text, name):
    m = re.search(r"(?m)^- \*\*%s\*\*:[ \t]*(.*)$" % name, text)
    return m.group(1).strip() if m else ""


def build(view, project, pr, trailer):
    """(title, body text) from the `gh pr view` output `view` (bytes); raises Failure."""
    import mdtable
    try:
        data = json.loads(view.decode("utf-8"))
        title, pr_body = data["title"], data.get("body") or ""
    except (OSError, ValueError, KeyError, TypeError):
        raise Failure("PR read", "gh pr view returned no JSON title") from None
    title = " ".join(str(title or "").splitlines())
    if not title.strip():
        raise Failure("title check", "the PR title is empty")

    profile = read(os.path.join(project, "PROJECT.md"), "project profile read",
                   "the project profile could not be read")
    m = re.search(r"(?m)^idPrefix:[ \t]*\"?([A-Za-z][A-Za-z0-9]*)", profile)
    if not m:
        raise Failure("project profile read", "the project profile names no idPrefix")
    id_prefix = m.group(1)

    graph = read(os.path.join(project, "TASK-GRAPH.md"), "task graph read",
                 "the task graph could not be read")
    try:
        rows = mdtable.rows(graph, {"id", "milestone", "pr", "ticket"}, first=True,
                            where="TASK-GRAPH.md")
    except mdtable.TableError as e:
        raise Failure("task graph read", str(e)) from None
    if not any("id" in h and all(c in h for c in ("milestone", "pr", "ticket"))
               for h, _ in mdtable.tables(graph)):
        raise Failure("task graph read", "the task graph has no milestone, pr, or ticket column")
    rows = [r for r in rows if r["pr"] == pr]
    if not rows:
        raise Failure("graph row lookup", "no task graph row has this PR")

    tickets = []
    for row in rows:
        if not row["ticket"]:
            raise Failure("ticket read", "a graph row of the PR names no ticket file")
        tickets.append(read(os.path.join(project, row["ticket"]), "ticket read",
                            "a ticket file of the PR could not be read"))

    lines = pr_body.splitlines()
    skip = re.compile(r"#\d|\b%s-\d+\b|\b[QM]\d+\b|\.claude/code-factory|%s"
                      % (re.escape(id_prefix), "|".join(re.escape(n) for n in STATE_FILES)))
    summary = [l.rstrip() for l in section(lines, "Summary") if l.strip() and not skip.search(l)][:2]

    risk = next((l for l in section(lines, "Merge risk") if l.strip()), "")
    m = re.match(r"\s*\*\*\s*(low|medium|high)\s*\*\*", risk, re.I)
    if not m:
        raise Failure("merge risk read", "the PR body's Merge risk section has no low, medium, or high tier")

    sources = [field(t, "Source") for t in tickets]
    kinds = [k for k, pattern in KINDS if any(re.search(pattern, s, re.I) for s in sources)]
    if any(r["milestone"] not in ("", "none") for r in rows):
        pipeline = "milestone"
    elif all(field(t, "Type") == "Docs" for t in tickets):
        pipeline = "docs"
    else:
        pipeline = "standalone"

    out = summary + [""] if summary else []
    if kinds:
        out.append("Source: " + ", ".join(kinds))
    out += ["Merge risk: " + m.group(1).lower(), "Pipeline: " + pipeline]
    if trailer:
        out += ["", trailer]
    text = "\n".join(out)
    # Raise here, as a body-build failure, on text the file cannot hold (a trailer that is not UTF-8).
    title.encode("utf-8")
    text.encode("utf-8")
    return title, text


def run_gh(repo, pr):
    try:
        done = subprocess.run(["gh", "pr", "view", pr, "--repo", repo, "--json", "title,body"],
                              stdout=subprocess.PIPE)
    except OSError:
        raise Failure("PR read", "gh pr view exited 127") from None
    if done.returncode != 0:
        raise Failure("PR read", "gh pr view exited %d" % done.returncode)
    return done.stdout


def body_path(project, pr):
    try:
        cmd = plugin.script_cmd("next", project, "report", "pr-" + pr, "merge-body")
    except FileNotFoundError:
        raise Failure("counter call", "next.py exited 2") from None
    done = subprocess.run(cmd, stdout=subprocess.PIPE)
    if done.returncode != 0:
        raise Failure("counter call", "next.py exited %d" % done.returncode)
    path = os.fsdecode(done.stdout).rstrip("\n")
    if not path:
        raise Failure("counter call", "next.py printed no path")
    return path


def prepare(repo, pr, project, trailer):
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        view = run_gh(repo, pr)
        try:
            title, text = build(view, project, pr, trailer)
        except Failure:
            raise
        except Exception:
            raise Failure("body build", "python3 exited 1") from None
        path = body_path(project, pr)
        try:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text + "\n")
        except OSError:
            try:
                os.remove(path)
            except OSError:
                pass
            raise Failure("write", "the body file could not be written") from None
    except Failure as e:
        print("#%s: %s failed: %s" % (pr, e.step, e.detail))
        return 1
    print("subject: %s\nbody-file: %s" % (title, path))
    return 0


def clean(project, pr):
    code = 0
    exact = re.compile(r"pr-%s-merge-body-[0-9]+\.md" % pr)
    pattern = os.path.join(glob.escape(project), "reports", "pr-%s-merge-body-*.md" % pr)
    for file in sorted(glob.glob(pattern)):
        if not exact.fullmatch(os.path.basename(file)):
            continue
        try:
            os.remove(file)
        except OSError:
            pass
        if os.path.exists(file):
            print("#%s: clean failed: could not remove %s" % (pr, file))
            code = 1
    return code


def usage():
    print(USAGE, file=sys.stderr)
    return 2


def main(argv):
    cmd, count = (argv[0] if argv else ""), len(argv)
    if cmd == "prepare" and count in (5, 6):
        repo, pr, project, method = argv[1:5]
        trailer = argv[5] if count == 6 else ""
    elif cmd == "clean" and count == 3:
        project, pr = argv[1:3]
    else:
        return usage()
    if not re.fullmatch(r"[1-9][0-9]*", pr):
        return usage()
    if not os.path.isdir(project):
        print("merge-message.py: no project dir: %s" % project, file=sys.stderr)
        return usage()
    if cmd == "clean":
        return clean(project, pr)
    if not repo or method not in ("squash", "merge", "rebase") or "\n" in trailer or "\r" in trailer:
        return usage()
    if method == "rebase":
        return 0
    return prepare(repo, pr, project, trailer)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

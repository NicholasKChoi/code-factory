#!/usr/bin/env bash
# Collects the retro's evidence for one window into a bundle dir (agents/retro.md), and records the
# window's end in the project checkpoint once the retro is applied (pipelines/retro.md).
#
# Usage: retro-gather.sh gather <FACTORY_DIR> <PROJECT_DIR> <bundle dir> [--since-sha <sha>] [--since-date <YYYY-MM-DD>]
#   Window start: without flags, <PROJECT_DIR>/checkpoint.json `retro` holds it as
#   {"lastRun": "<YYYY-MM-DD>", "sha": "<state-branch SHA, full or abbreviated>"}; lastRun is the
#   since-date and sha the since-sha. `stateSha` is read as an alias of `sha` (an older form);
#   when both are present `sha` wins. A missing checkpoint.json, a missing `retro` key, or an empty
#   `retro` object means the whole history and no since-date. Any other form (lastRun without sha or
#   stateSha, a sha without lastRun, a lastRun that is not a YYYY-MM-DD date, a non-string sha,
#   another key, unreadable JSON) exits 1 naming the field. Each flag overrides its checkpoint value
#   on its own; the checkpoint is not read when both are given. due, trigger, and handoff read
#   `retro` with this same reader.
#   Pin: the state dir's HEAD, resolved to a full SHA before any collector starts, is the window end.
#   Every state-branch read is taken at the pin (`git log <since-sha>..<pin>`, `git show <pin>:<path>`,
#   `git ls-tree <pin>`), so a commit made during the run, and any uncommitted edit, falls in the next
#   window. With no since-sha the git ranges cover the history up to the pin. A since-sha equal to the
#   pin is an empty window.
#   The cost source is the exception: drive-cost.py reads the working-tree drive logs and selects by
#   date (--since <since-date>), so the pin does not bound it. The PR list `gh` reports merged since
#   the since-date is a GitHub query and is not bounded by the pin either.
#   Window tickets: every ticket the window touched, in any project: a row of projects/<slug>/
#   TASK-GRAPH.md or ARCHIVE.md at the pin (rows found by an `id` and `status` header, the two files
#   read as one set) that is absent or differs in any cell at the since-sha (every row with no
#   since-sha), plus each ticket whose projects/<slug>/tickets/<id>-*.md file a commit in the window
#   added or changed. A ticket's id is the leading `<PREFIX>-<n>` of its file name.
#   Sources, run concurrently, one file each in the bundle dir:
#     window-tickets window-tickets.md  one line per window ticket, sorted by slug then id:
#                                       `<slug> <id> status=<s> pr=<pr> reworkCount=<n> rework=<n>
#                                       respec=<n> ticket=<path>`; status, pr, and reworkCount are the
#                                       pin's graph or archive cells (`-` when the cell is empty or
#                                       absent, status `none` when no row has the id), rework and
#                                       respec count the sections the tickets source holds for it,
#                                       ticket is its tickets/ file at the pin or `none`
#     tickets        tickets.md         `## Rework` and `## Re-spec` sections added in the window to any
#                                       projects/*/tickets file, each after a line
#                                       `=== <slug> <path> <commit>`
#     gate-reports   gate-reports.md    for each window ticket, its
#                                       projects/<slug>/reports/<id>-*.md files at the pin, each after
#                                       `=== <path>`
#     pr-comments    pr-comments.jsonl  pr-comments.sh output for the union of the PR numbers in every
#                                       projects/*/TASK-GRAPH.md `pr` column at the pin and the PRs gh
#                                       lists merged on or after the since-date (every merged PR, up to
#                                       1000, without one), each number fetched once; host and repo
#                                       come from REPO.md at the pin
#     evidence       evidence.md        RCAs (projects/*/reports/*-rca.md) and Bug tickets (Type Bug)
#                                       added in the window, each after `=== rca <path>` or
#                                       `=== bug <path>`, then `=== issue <path>: <line>` for each
#                                       `issue:` line added in the window to a projects/*/reports/run-*.md
#     graph-history  graph-history.txt  `git log --format='%h %s' <since-sha>..<pin>`
#     priors         priors.md          every projects/*/retros/* and projects/*/reports/retro-*.md at
#                                       the pin, each after `=== <path>`, then each LESSONS.md entry
#                                       that has a `Retire when:` line, after `=== LESSONS.md`
#     cost           cost.md            stdout of `drive-cost.py <PROJECT_DIR> [--since <since-date>]`
#   A failed source's file holds `failed: exit <n>` and its stderr; the others still complete.
#   Plugin scripts the sources run are found beside this script.
#   The manifest, manifest.txt, is written last and holds the stdout lines below.
#   Stdout on success, in this order:
#     pin <full SHA>
#     since-date <YYYY-MM-DD>|none          the effective since-date, after the flags
#     since-sha <full SHA>|none             the effective since-sha, after the flags
#     source <name> ok <file>               one line per source, in the order listed above
#     source <name> failed <file> exit=<n> stderr=<last stderr line, or none>
#   Exit codes (non-zero ones print the reason on stderr and write no manifest; on any of them the caller writes no retro and reports the exit and the reason):
#     0  pin taken and manifest written, failed sources included; the caller reads the manifest first
#        and treats a failed source as missing evidence
#     1  window-start error (bad checkpoint form, bad --since-date, a since-sha that does not resolve
#        or is not an ancestor of the pin); no collector ran; the caller writes no retro
#     2  usage error (unknown flag, missing argument, a FACTORY_DIR or PROJECT_DIR that is not a
#        directory, a bundle dir that exists and is not empty or cannot be created)
#     3  the pin cannot be taken (the state dir is not the root of a git repo, or has no HEAD)
#     4  interrupted by INT or TERM; every collector was stopped
#   No process it started outlives it: each source runs in its own process group, killed after the
#   source has written its result (before it is reaped) and on an interrupt.
#
# Usage: retro-gather.sh record <PROJECT_DIR> <bundle dir>
#   Sets <PROJECT_DIR>/checkpoint.json retro.lastRun to today's local date and retro.sha to the
#   bundle manifest's pin, removes retro.stateSha, and keeps every other key (a missing
#   checkpoint.json starts as {}).
#   It does not commit. Stdout: `recorded lastRun=<YYYY-MM-DD> sha=<pin>`.
#   Exit codes: 0 written; 1 no manifest in the bundle, a manifest without a valid pin, a checkpoint
#   that is not a JSON object, or a `retro` value that is not an object, with checkpoint.json left
#   unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance.
#
# Usage: retro-gather.sh due <PROJECT_DIR> <milestone id>
#   Whether a retro is due for the milestone, decided by commit order, never by date. The state repo
#   is the git root of <PROJECT_DIR>, and the graph is projects/<slug>/TASK-GRAPH.md in it, <slug>
#   the directory name of <PROJECT_DIR>. Each version of the graph is read by the header row of its
#   table: the `id`, `milestone`, and `status` cells are found by header name (separator rows
#   skipped; a version with no table holding those three has no rows), so reformatting, realigning,
#   or reordering rows changes nothing.
#   A transition is a commit reachable from HEAD that changed the graph, at which a row with that
#   milestone has status `integrated` while at its first parent the row with that id is absent or has
#   another status (a root commit, or a parent without the file, has no rows). A row that leaves
#   `integrated` and returns makes a new one. The working-tree graph counts as one more version after
#   HEAD: a row integrated there and not at HEAD is a transition no retro.sha covers. History is
#   read, so rows archived out of the current file still count.
#   A transition is covered when it equals retro.sha or is an ancestor of it.
#   Stdout, one line, exit 0:
#     due: yes <reason>   retro.sha is set and a transition is not covered; or no retro.sha and the
#                         milestone has a transition (the reason says no retro was recorded)
#     due: no <reason>    every transition is covered, or the milestone has none; the reason says
#                         which ("has no integrated transition" for none), and says no retro was
#                         recorded when retro.sha is unset
#   Exit 1, stderr reason, no `due:` line: a `retro` the reader rejects, a retro.sha that does not
#   resolve to a commit in the state repo, or a state repo that cannot be read. Exit 2: usage (wrong
#   argument count, a PROJECT_DIR that is not a directory). Callers treat any non-zero exit as not
#   decided, never as `no`.
#
# Usage: retro-gather.sh trigger <PROJECT_DIR>
#   Decides the two retro branches of manage.md Mode `next` step 2, and which milestone each checks.
#   Milestone sections are the `## M<n>: <title>` headings of MILESTONES.md; a section's criteria are
#   the rows with a non-empty `id` cell of its first table whose header row holds `id` and `status`;
#   "every criterion done" means at least one such row and every one has status `done`. Cells split
#   on unescaped `|` (scripts/mdtable.py); a row of a table read here whose cell count differs from
#   its header's is a state file that cannot be read (exit 1, the reason names the file and line).
#   Active milestone: checkpoint.json milestone.id when it is a string; otherwise the first section
#   with a criterion not done (a section with no criterion row counts as not done); otherwise the last
#   section. The previous milestone is the section just above it.
#   Cases: `closing` when every criterion of the active milestone is done; it checks the active
#   milestone. `opening` when no row of the working TASK-GRAPH.md (header-named `milestone` cell)
#   names the active milestone and it has a criterion not done; it checks the previous milestone,
#   which must exist and have every criterion done. The checked milestone's answer is `due`'s.
#   A missing MILESTONES.md or TASK-GRAPH.md has no sections or rows, a missing checkpoint.json no
#   milestone record and no retro.
#   Stdout, one line, exit 0:
#     retro: yes <id> <opening|closing> <reason>   a case holds and due for <id> is yes
#     retro: no <reason>                           anything else; the reason names the milestone
#                                                  it checked, when there was one
#   Exit 1, stderr reason, no `retro:` line: due for the checked milestone would exit 1, a state file
#   it reads cannot be read, or milestone.id names no section. Exit 2: usage. Callers treat any
#   non-zero exit as not decided, never as `no`. It writes nothing.
#
# Usage: retro-gather.sh handoff <PROJECT_DIR> [<board item id>]
#   Without an id: one line, as below, for every item of kind `handoff` on the board, in board order
#   (none: no output, exit 0); the first item that exits 1 stops the walk after the lines before it.
#   Keeps or clears the milestone-close retro handoff, read from <PROJECT_DIR>/QUESTIONS.md with the
#   parser in bot/board.py (found beside this script's dir). The retro handoff is marked by the
#   item field `retro: <milestone id>`; `blocks` is never read.
#     handoff: clear <id>: <reason>; deleted   the item is unanswered, kind is `handoff`, `retro` is
#                                              one milestone id (M<n>), and that milestone has at
#                                              least one transition and every one is covered by
#                                              retro.sha (due's rule); the item was then deleted
#                                              through `board.py <QUESTIONS.md> delete <id>
#                                              --unanswered`, and the line is printed only after
#                                              that succeeded
#     handoff: keep <id>: <reason>             anything else. An item answered when read, or
#                                              answered by the time board.py holds the board lock
#                                              for the delete (board.py exit 3), gets the reason
#                                              that it is answered and its answer routes first,
#                                              whatever else holds. Otherwise: another kind, no
#                                              `retro` field (the owner answers it), a `retro`
#                                              value that is not one id, due `yes`, no transition,
#                                              or a due decision that would exit 1 (its reason in
#                                              the line)
#   Exit 0 for both lines. Exit 1, stderr reason, no `handoff:` line: the board or the item cannot be
#   read, or `board.py delete` failed with an exit other than 3. Exit 2: usage. QUESTIONS.md is left
#   unchanged on every `keep` and every non-zero exit; board.py is called only when the item reads
#   as clear, and its exit 3 turns that into `keep`.
set -euo pipefail

scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
exec python3 - "$scripts" "$@" <<'PY'
import datetime, json, os, re, signal, subprocess, sys

sys.path.insert(0, sys.argv[1])
import mdtable  # noqa: E402

USAGE = ("usage: retro-gather.sh gather <FACTORY_DIR> <PROJECT_DIR> <bundle dir> "
         "[--since-sha <sha>] [--since-date <YYYY-MM-DD>]\n"
         "       retro-gather.sh record <PROJECT_DIR> <bundle dir>\n"
         "       retro-gather.sh due <PROJECT_DIR> <milestone id>\n"
         "       retro-gather.sh trigger <PROJECT_DIR>\n"
         "       retro-gather.sh handoff <PROJECT_DIR> [<board item id>]")
SOURCES = (("window-tickets", "window-tickets.md"), ("tickets", "tickets.md"),
           ("gate-reports", "gate-reports.md"),
           ("pr-comments", "pr-comments.jsonl"), ("evidence", "evidence.md"),
           ("graph-history", "graph-history.txt"), ("priors", "priors.md"), ("cost", "cost.md"))
MANIFEST = "manifest.txt"
SHA = re.compile(r"[0-9a-f]{40}")
SECTION = re.compile(r"## (Rework|Re-spec)\b")


def die(code, msg):
    sys.stderr.write("retro-gather.sh: %s\n" % msg)
    sys.exit(code)


class Failed(Exception):
    def __init__(self, code, stderr):
        super().__init__(stderr)
        self.code, self.stderr = code, stderr


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if p.returncode != 0:
        raise Failed(p.returncode, p.stderr)
    return p.stdout


def is_date(v):
    if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return False
    try:
        datetime.date.fromisoformat(v)
    except ValueError:
        return False
    return True


class Undecided(Exception):
    pass


def load_checkpoint(project):
    """The checkpoint as a dict, {} when the file is missing."""
    path = os.path.join(project, "checkpoint.json")
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise Undecided("%s: unreadable JSON: %s" % (path, e))
    if not isinstance(data, dict):
        raise Undecided("%s: not a JSON object" % path)
    return data


def checkpoint_window(project):
    path = os.path.join(project, "checkpoint.json")
    retro = load_checkpoint(project).get("retro", {})
    if not isinstance(retro, dict):
        raise Undecided("%s: retro is not an object" % path)
    extra = sorted(set(retro) - {"lastRun", "sha", "stateSha"})
    if extra:
        raise Undecided("%s: retro.%s is not a known field" % (path, extra[0]))
    if not retro:
        return None, None
    if "lastRun" not in retro:
        raise Undecided("%s: retro.lastRun is missing" % path)
    key = "sha" if "sha" in retro else "stateSha"
    if key not in retro:
        raise Undecided("%s: retro.sha is missing" % path)
    if not is_date(retro["lastRun"]):
        raise Undecided("%s: retro.lastRun is not a YYYY-MM-DD date" % path)
    if not isinstance(retro[key], str):
        raise Undecided("%s: retro.%s is not a string" % (path, key))
    return retro["lastRun"], retro[key]


class Repo:
    def __init__(self, root, pin, since):
        self.root, self.pin, self.since = root, pin, since

    def git(self, *args):
        return run(["git", "-C", self.root, *args])

    def range(self):
        return ["%s..%s" % (self.since, self.pin)] if self.since else [self.pin]

    def log_patch(self, pathspec):
        return self.git("log", "-p", "--reverse", "--no-color", "--no-ext-diff",
                        "--format=commit %H", *self.range(), "--", pathspec)

    def added_files(self, pathspec):
        out = self.git("log", "--diff-filter=A", "--name-only", "--format=", *self.range(),
                       "--", pathspec)
        return sorted(set(filter(None, out.splitlines())))

    def files(self, prefix):
        return self.git("ls-tree", "-r", "--name-only", self.pin, "--", prefix).splitlines()

    def show(self, path):
        return self.git("show", "%s:%s" % (self.pin, path))


def added_runs(log):
    """Yields (commit, path, lines) for each run of consecutive added lines in `git log -p` output."""
    commit = path = None
    in_hunk, lines = False, []
    for line in log.splitlines() + [""]:
        if in_hunk and path and line.startswith("+"):
            lines.append(line[1:])
            continue
        if lines:
            yield commit, path, lines
            lines = []
        if line.startswith("commit ") and SHA.fullmatch(line[7:]):
            commit, path, in_hunk = line[7:], None, False
        elif line.startswith("diff --git "):
            path, in_hunk = None, False
        elif line.startswith("+++ ") and not in_hunk:
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            in_hunk = True


def window_sections(repo):
    found = []
    for commit, path, lines in added_runs(repo.log_patch("projects/*/tickets/*")):
        current = None
        for line in lines:
            if SECTION.match(line):
                current = [line]
                found.append((commit, path, current))
            elif line.startswith("# ") or line.startswith("## "):
                current = None
            elif current is not None:
                current.append(line)
    return found


def block(header, text):
    return "=== %s\n%s%s" % (header, text, "" if text.endswith("\n") or not text else "\n")


def collect_tickets(repo, ctx):
    return "".join(block("%s %s %s" % (path.split("/")[1], path, commit[:12]), "\n".join(lines) + "\n")
                   for commit, path, lines in window_sections(repo))


TICKET_ID = re.compile(r"[A-Za-z][A-Za-z0-9]*-\d+")
TICKET_FILE = re.compile(r"projects/([^/]+)/tickets/([^/]+\.md)")


def ticket_key(path):
    """(slug, id) for a projects/<slug>/tickets/<id>-*.md path, else None."""
    m = TICKET_FILE.fullmatch(path)
    i = m and TICKET_ID.match(m.group(2))
    return (m.group(1), i.group(0)) if i else None


def graph_and_archive_rows(repo, rev, strict):
    """(slug, id) -> row dict for every TASK-GRAPH.md and ARCHIVE.md row at rev."""
    out = {}
    names = repo.git("ls-tree", "-r", "--name-only", rev, "--", "projects/").splitlines()
    for path in sorted(names):
        m = re.fullmatch(r"projects/([^/]+)/(TASK-GRAPH|ARCHIVE)\.md", path)
        if not m:
            continue
        try:
            rows = mdtable.rows(repo.git("show", "%s:%s" % (rev, path)), {"id", "status"},
                                strict=strict, where=path)
        except mdtable.TableError as e:
            raise Failed(1, "%s\n" % e)
        for r in rows:
            if r.get("id"):
                out[(m.group(1), r["id"])] = r
    return out


def window_tickets(repo):
    """(slug, id) -> (pin row or None) for every ticket the window touched."""
    at_pin = graph_and_archive_rows(repo, repo.pin, strict=True)
    # A committed version before the window cannot be corrected, so its malformed rows are skipped.
    before = graph_and_archive_rows(repo, repo.since, strict=False) if repo.since else {}
    keys = {k for k, row in at_pin.items() if before.get(k) != row}
    out = repo.git("log", "--name-only", "--format=", *repo.range(), "--", "projects/*/tickets/*")
    keys |= {k for k in map(ticket_key, filter(None, out.splitlines())) if k}
    return {k: at_pin.get(k) for k in keys}


def ticket_files(repo):
    """(slug, id) -> the ticket file at the pin."""
    out = {}
    for path in repo.files("projects/"):
        k = ticket_key(path)
        if k and k not in out:
            out[k] = path
    return out


def collect_window_tickets(repo, ctx):
    tickets, files = window_tickets(repo), ticket_files(repo)
    counts = {}
    for _, path, lines in window_sections(repo):
        k = ticket_key(path)
        if k:
            c = counts.setdefault(k, {"Rework": 0, "Re-spec": 0})
            c[SECTION.match(lines[0]).group(1)] += 1
    lines = []
    for k in sorted(tickets):
        row, c = tickets[k] or {}, counts.get(k, {"Rework": 0, "Re-spec": 0})
        cell = lambda name: row.get(name) or "-"  # noqa: E731
        lines.append("%s %s status=%s pr=%s reworkCount=%s rework=%d respec=%d ticket=%s\n"
                     % (k[0], k[1], row.get("status") or ("none" if not tickets[k] else "-"),
                        cell("pr"), cell("reworkCount"), c["Rework"], c["Re-spec"],
                        files.get(k, "none")))
    return "".join(lines)


def collect_gate_reports(repo, ctx):
    tickets = set(window_tickets(repo))
    for _, path, _ in window_sections(repo):
        k = ticket_key(path)
        if k:
            tickets.add(k)
    out = []
    for slug, tid in sorted(tickets):
        for path in repo.files("projects/%s/reports/" % slug):
            name = os.path.basename(path)
            if name.startswith(tid + "-") and name.endswith(".md"):
                out.append(block(path, repo.show(path)))
    return "".join(out)


def frontmatter_value(text, key):
    m = re.search(r"(?m)^%s:[ \t]*\"?([^\s\"#]+)" % key, text)
    return m.group(1) if m else None


def graph_prs(repo):
    prs = set()
    for path in repo.files("projects/"):
        if not re.fullmatch(r"projects/[^/]+/TASK-GRAPH\.md", path):
            continue
        try:
            rows = mdtable.rows(repo.show(path), {"pr"}, where=path)
        except mdtable.TableError as e:
            raise Failed(1, "%s\n" % e)
        for r in rows:
            m = re.fullmatch(r"#?(\d+)|\S*/pull/(\d+)", r["pr"])
            if m:
                prs.add(int(m.group(1) or m.group(2)))
    return prs


def collect_pr_comments(repo, ctx):
    repo_md = repo.show("REPO.md")
    host, slug = frontmatter_value(repo_md, "host"), frontmatter_value(repo_md, "repo")
    if not host or not slug:
        raise Failed(1, "REPO.md at the pin has no host or repo\n")
    cmd = ["gh", "pr", "list", "--repo", "%s/%s" % (host, slug), "--state", "merged",
           "--limit", "1000", "--json", "number", "--jq", ".[].number"]
    if ctx["since_date"]:
        cmd += ["--search", "merged:>=%s" % ctx["since_date"]]
    merged = {int(n) for n in run(cmd).split()}
    prs = sorted(graph_prs(repo) | merged)
    if not prs:
        return ""
    return run(["bash", os.path.join(ctx["scripts"], "pr-comments.sh"), "%s/%s" % (host, slug),
                *map(str, prs)])


def collect_evidence(repo, ctx):
    out = []
    for path in repo.added_files("projects/*/reports/*-rca.md"):
        if re.fullmatch(r"projects/[^/]+/reports/[^/]+-rca\.md", path) and repo.files(path):
            out.append(block("rca " + path, repo.show(path)))
    for path in repo.added_files("projects/*/tickets/*"):
        if re.fullmatch(r"projects/[^/]+/tickets/[^/]+\.md", path) and repo.files(path):
            text = repo.show(path)
            if re.search(r"(?m)^- \*\*Type\*\*: Bug\s*$", text):
                out.append(block("bug " + path, text))
    for _, path, lines in added_runs(repo.log_patch("projects/*/reports/run-*.md")):
        if re.fullmatch(r"projects/[^/]+/reports/run-[^/]*\.md", path):
            out += ["=== issue %s: %s\n" % (path, ln.strip()) for ln in lines if "issue:" in ln]
    return "".join(out)


def collect_graph_history(repo, ctx):
    return repo.git("log", "--format=%h %s", *repo.range())


def retire_entries(text):
    entries, current = [], None
    for line in re.sub(r"(?s)<!--.*?-->", "", text).splitlines():
        if line.startswith("- "):
            current = [line]
            entries.append(current)
        elif current is not None and line[:1] in (" ", "\t") and line.strip():
            current.append(line)
        else:
            current = None
    return ["\n".join(e) + "\n" for e in entries if any(re.match(r"\s*Retire when:", ln) for ln in e)]


def collect_priors(repo, ctx):
    out = []
    for path in repo.files("projects/"):
        if re.fullmatch(r"projects/[^/]+/retros/.+|projects/[^/]+/reports/retro-[^/]*\.md", path):
            out.append(block(path, repo.show(path)))
    if repo.files("LESSONS.md"):
        lessons = retire_entries(repo.show("LESSONS.md"))
        if lessons:
            out.append(block("LESSONS.md", "".join(lessons)))
    return "".join(out)


def collect_cost(repo, ctx):
    cmd = [sys.executable, os.path.join(ctx["scripts"], "drive-cost.py"), ctx["project"]]
    if ctx["since_date"]:
        cmd += ["--since", ctx["since_date"]]
    return run(cmd)


COLLECTORS = {"window-tickets": collect_window_tickets, "tickets": collect_tickets,
              "gate-reports": collect_gate_reports,
              "pr-comments": collect_pr_comments, "evidence": collect_evidence,
              "graph-history": collect_graph_history, "priors": collect_priors, "cost": collect_cost}


def collector_child(name, path, repo, ctx, wfd):
    """Runs in a forked child: writes the source file, then its status as JSON to the pipe."""
    status = {"ok": True}
    try:
        text = COLLECTORS[name](repo, ctx)
    except Exception as e:
        code, stderr = (e.code, e.stderr) if isinstance(e, Failed) else (1, "%s: %s\n" % (type(e).__name__, e))
        status = {"ok": False, "exit": code, "stderr": stderr}
        text = "failed: exit %d\n%s" % (code, stderr)
    with open(path, "w") as f:
        f.write(text)
    os.write(wfd, json.dumps(status).encode())
    os.close(wfd)


class Interrupted(Exception):
    pass


def interrupted(signum, frame):
    raise Interrupted()


def kill_group(pid):
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def run_collectors(bundle, repo, ctx):
    children = {}
    results = {}
    reaped = set()
    try:
        for name, fname in SOURCES:
            rfd, wfd = os.pipe()
            old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
            pid = os.fork()
            if pid == 0:
                code = 1
                try:
                    os.setpgid(0, 0)
                    signal.signal(signal.SIGINT, signal.SIG_DFL)
                    signal.signal(signal.SIGTERM, signal.SIG_DFL)
                    signal.pthread_sigmask(signal.SIG_SETMASK, old)
                    os.close(rfd)
                    collector_child(name, os.path.join(bundle, fname), repo, ctx, wfd)
                    code = 0
                finally:
                    os._exit(code)
            try:
                os.setpgid(pid, pid)
            except OSError:
                pass
            children[name] = (pid, rfd)
            os.close(wfd)
            signal.pthread_sigmask(signal.SIG_SETMASK, old)
        for name, (pid, rfd) in children.items():
            chunks = []
            while chunk := os.read(rfd, 65536):
                chunks.append(chunk)
            # A reaped pid can be reused, so its group is killed before the reap, and the reap is
            # recorded with signals blocked so the interrupt path never kills a reaped pid.
            old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
            kill_group(pid)
            _, wstatus = os.waitpid(pid, 0)
            reaped.add(pid)
            signal.pthread_sigmask(signal.SIG_SETMASK, old)
            try:
                results[name] = json.loads(b"".join(chunks).decode())
            except ValueError:
                code = os.waitstatus_to_exitcode(wstatus)
                results[name] = {"ok": False, "exit": code, "stderr": "collector died\n"}
        return results
    except Interrupted:
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        live = [pid for pid, _ in children.values() if pid not in reaped]
        for pid in live:
            kill_group(pid)
        for pid in live:
            try:
                os.waitpid(pid, 0)
            except ChildProcessError:
                pass
        die(4, "interrupted; collectors stopped, no manifest written")


def last_line(text):
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    return lines[-1] if lines else "none"


def take_pin(factory):
    try:
        top = run(["git", "-C", factory, "rev-parse", "--show-toplevel"]).strip()
        if os.path.realpath(top) != os.path.realpath(factory):
            raise Failed(1, "not the root of a git repo")
        return run(["git", "-C", factory, "rev-parse", "--verify", "-q", "HEAD^{commit}"]).strip()
    except Failed as e:
        die(3, "%s: cannot take the pin (no git repo or no HEAD): %s" % (factory, last_line(e.stderr)))


def resolve_since(factory, since, pin):
    try:
        full = run(["git", "-C", factory, "rev-parse", "--verify", "-q", since + "^{commit}"]).strip()
    except Failed:
        die(1, "since-sha %s does not resolve in %s" % (since, factory))
    p = subprocess.run(["git", "-C", factory, "merge-base", "--is-ancestor", full, pin],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if p.returncode != 0:
        die(1, "since-sha %s is not an ancestor of the pin %s" % (since, pin))
    return full


def gather(scripts, args):
    pos, flags = [], {}
    while args:
        a = args.pop(0)
        if a in ("--since-sha", "--since-date"):
            if not args:
                die(2, "%s needs a value\n%s" % (a, USAGE))
            flags[a] = args.pop(0)
        elif a.startswith("-"):
            die(2, "unknown flag %s\n%s" % (a, USAGE))
        else:
            pos.append(a)
    if len(pos) != 3:
        die(2, USAGE)
    factory, project, bundle = pos
    for d in (factory, project):
        if not os.path.isdir(d):
            die(2, "%s is not a directory" % d)
    if os.path.exists(bundle) and (not os.path.isdir(bundle) or os.listdir(bundle)):
        die(2, "bundle dir %s exists and is not empty" % bundle)
    since_date, since_sha = None, None
    if not ("--since-sha" in flags and "--since-date" in flags):
        try:
            since_date, since_sha = checkpoint_window(project)
        except Undecided as e:
            die(1, str(e))
    since_date = flags.get("--since-date", since_date)
    since_sha = flags.get("--since-sha", since_sha)
    if since_date is not None and not is_date(since_date):
        die(1, "--since-date %s is not a YYYY-MM-DD date" % since_date)
    pin = take_pin(factory)
    if since_sha is not None:
        since_sha = resolve_since(factory, since_sha, pin)
    try:
        os.makedirs(bundle, exist_ok=True)
    except OSError as e:
        die(2, "cannot create bundle dir %s: %s" % (bundle, e))
    ctx = {"scripts": scripts, "project": project, "since_date": since_date}
    results = run_collectors(bundle, Repo(factory, pin, since_sha), ctx)
    lines = ["pin " + pin, "since-date %s" % (since_date or "none"),
             "since-sha %s" % (since_sha or "none")]
    for name, fname in SOURCES:
        r = results[name]
        if r["ok"]:
            lines.append("source %s ok %s" % (name, fname))
        else:
            lines.append("source %s failed %s exit=%s stderr=%s"
                         % (name, fname, r["exit"], last_line(r["stderr"])))
    text = "\n".join(lines) + "\n"
    tmp = os.path.join(bundle, MANIFEST + ".tmp")
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, os.path.join(bundle, MANIFEST))
    sys.stdout.write(text)


def record(args):
    if len(args) != 2:
        die(2, USAGE)
    project, bundle = args
    if not os.path.isdir(project):
        die(2, "%s is not a directory" % project)
    try:
        with open(os.path.join(bundle, MANIFEST)) as f:
            manifest = f.read()
    except OSError:
        die(1, "no manifest in %s; the gather did not finish, checkpoint.json unchanged" % bundle)
    m = re.search(r"(?m)^pin ([0-9a-f]{40})$", manifest)
    if not m:
        die(1, "%s has no valid pin line; checkpoint.json unchanged" % MANIFEST)
    path = os.path.join(project, "checkpoint.json")
    data = {}
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        die(1, "%s: unreadable JSON (%s); checkpoint.json unchanged" % (path, e))
    if not isinstance(data, dict) or not isinstance(data.get("retro", {}), dict):
        die(1, "%s: not a JSON object with an object retro; checkpoint.json unchanged" % path)
    today = datetime.date.today().isoformat()
    retro = data.setdefault("retro", {})
    retro.pop("stateSha", None)
    retro.update(lastRun=today, sha=m.group(1))
    with open(path + ".tmp", "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(path + ".tmp", path)
    print("recorded lastRun=%s sha=%s" % (today, m.group(1)))


MILESTONE = re.compile(r"M\d+")
SECTION_HEAD = re.compile(r"^## (M\d+): .+$")


def tables(text, need, strict=True, first=False, where=""):
    """Rows, as header-name -> cell dicts, of every table (only the first with first) whose header
    row holds each name in need. With strict, a malformed row of such a table is Undecided."""
    try:
        return mdtable.rows(text, need, strict=strict, first=first, where=where)
    except mdtable.TableError as e:
        raise Undecided(str(e))


def graph_rows(text, strict=True, where="TASK-GRAPH.md"):
    """id -> (milestone, status) for one version of TASK-GRAPH.md; None (no file) has no rows."""
    return {r["id"]: (r["milestone"], r["status"])
            for r in tables(text or "", {"id", "milestone", "status"}, strict, where=where)
            if r.get("id")}


def blobs(root, specs):
    """The text of each `<rev>:<path>` in specs, None where it names no blob."""
    p = subprocess.run(["git", "-C", root, "cat-file", "--batch"], capture_output=True,
                       input="".join(s + "\n" for s in specs).encode())
    if p.returncode != 0:
        raise Undecided("cannot read %s: %s" % (root, last_line(p.stderr.decode(errors="replace"))))
    out, at, texts = p.stdout, 0, []
    for _ in specs:
        nl = out.index(b"\n", at)
        head, at = out[at:nl].decode().split(), nl + 1
        if len(head) == 3 and head[2].isdigit():
            size = int(head[2])
            texts.append(out[at:at + size].decode(errors="replace") if head[1] == "blob" else None)
            at += size + 1
        else:
            texts.append(None)
    return texts


def became_integrated(milestone, rows, before):
    return any(m == milestone and s == "integrated" and before.get(i, (None, None))[1] != "integrated"
               for i, (m, s) in rows.items())


def git_root(project):
    try:
        return run(["git", "-C", project, "rev-parse", "--show-toplevel"]).strip()
    except Failed as e:
        raise Undecided("%s: state repo cannot be read: %s" % (project, last_line(e.stderr)))


def transitions(project, milestone):
    """Commits reachable from HEAD at which a row of milestone became integrated against the first
    parent, plus "working tree" when one became integrated in the working file and not at HEAD."""
    root = git_root(project)
    rel = "projects/%s/TASK-GRAPH.md" % os.path.basename(os.path.abspath(project))
    try:
        log = run(["git", "-C", root, "log", "--full-history", "--format=%H %P", "HEAD", "--", rel])
    except Failed as e:
        raise Undecided("%s: state repo cannot be read: %s" % (root, last_line(e.stderr)))
    commits = [line.split()[:2] for line in log.splitlines() if line.strip()]
    revs = sorted({rev for c in commits for rev in c} | {"HEAD"})
    texts = dict(zip(revs, blobs(root, ["%s:%s" % (rev, rel) for rev in revs])))
    # A committed version cannot be corrected, so its malformed rows are skipped; the working
    # file's stop the decision.
    parsed = {rev: graph_rows(text, strict=False) for rev, text in texts.items()}
    found = [c[0] for c in commits
             if became_integrated(milestone, parsed[c[0]], parsed[c[1]] if len(c) > 1 else {})]
    try:
        with open(os.path.join(root, rel)) as f:
            working = f.read()
    except FileNotFoundError:
        working = None
    except OSError as e:
        raise Undecided("%s: cannot read %s: %s" % (root, rel, e))
    if became_integrated(milestone, graph_rows(working, where=rel), parsed["HEAD"]):
        found.append("working tree")
    return root, found


def covered(root, transition, sha):
    if transition == sha:
        return True
    if transition == "working tree":
        return False
    p = subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", transition, sha],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if p.returncode not in (0, 1):
        raise Undecided("cannot order %s against retro.sha %s: %s" % (transition, sha, last_line(p.stderr)))
    return p.returncode == 0


def decide_due(project, milestone):
    """(due, transitions, reason); raises Undecided when it cannot decide."""
    _, sha = checkpoint_window(project)
    root, found = transitions(project, milestone)
    if sha is None:
        if found:
            return True, found, "%s has %d integrated transition(s); no retro was recorded" % (milestone, len(found))
        return False, found, "%s has no integrated transition; no retro was recorded" % milestone
    try:
        full = run(["git", "-C", root, "rev-parse", "--verify", "-q", sha + "^{commit}"]).strip()
    except Failed:
        raise Undecided("retro.sha %s does not resolve to a commit in %s" % (sha, root))
    if not found:
        return False, found, "%s has no integrated transition" % milestone
    for t in found:
        if not covered(root, t, full):
            return True, found, "%s: a row of %s became integrated after retro.sha %s" % (t[:12], milestone, full[:12])
    return False, found, "every integrated transition of %s is covered by retro.sha %s" % (milestone, full[:12])


def due(args):
    if len(args) != 2:
        die(2, USAGE)
    project, milestone = args
    if not os.path.isdir(project):
        die(2, "%s is not a directory" % project)
    try:
        answer, _, reason = decide_due(project, milestone)
    except Undecided as e:
        die(1, str(e))
    print("due: %s %s" % ("yes" if answer else "no", reason))


def read_state(project, name):
    try:
        with open(os.path.join(project, name)) as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except OSError as e:
        raise Undecided("cannot read %s: %s" % (os.path.join(project, name), e))


def milestone_sections(text):
    """[(id, every criterion done)] in file order."""
    sections, lines = [], None
    for n, line in enumerate(text.splitlines()):
        m = SECTION_HEAD.match(line)
        if m:
            lines = [""] * (n + 1)  # keeps file line numbers in a malformed-row reason
            sections.append((m.group(1), lines))
        elif line.startswith("## "):
            lines = None
        elif lines is not None:
            lines.append(line)
    out = []
    for sid, body in sections:
        filled = [r for r in first_table(body, {"id", "status"}) if r.get("id")]
        out.append((sid, bool(filled) and all(r.get("status") == "done" for r in filled)))
    return out


def first_table(lines, need):
    """Rows of the first table in lines (of MILESTONES.md) whose header row holds each name in need."""
    return tables("\n".join(lines), need, first=True, where="MILESTONES.md")


def decide_trigger(project):
    checkpoint = load_checkpoint(project)
    sections = milestone_sections(read_state(project, "MILESTONES.md"))
    graph = read_state(project, "TASK-GRAPH.md")
    if not sections:
        return None, "no milestone section in MILESTONES.md"
    ids = [s[0] for s in sections]
    record = checkpoint.get("milestone")
    active = record.get("id") if isinstance(record, dict) else None
    if isinstance(active, str):
        if active not in ids:
            raise Undecided("checkpoint.json milestone.id %s names no MILESTONES.md section" % active)
        at = ids.index(active)
    else:
        at = next((n for n, s in enumerate(sections) if not s[1]), len(sections) - 1)
    active, done = sections[at]
    if done:
        case, checked = "closing", active
    elif not any(r.get("milestone") == active
                 for r in tables(graph, {"milestone"}, where="TASK-GRAPH.md")):
        if at == 0:
            return None, "opening %s: no previous milestone" % active
        checked, prev_done = sections[at - 1]
        if not prev_done:
            return None, "opening %s: previous milestone %s has a criterion not done" % (active, checked)
        case = "opening"
    else:
        return None, "%s has graph rows and a criterion not done" % active
    answer, _, reason = decide_due(project, checked)
    if answer:
        return (checked, case), reason
    return None, "%s %s: %s" % (case, checked, reason)


def trigger(args):
    if len(args) != 1:
        die(2, USAGE)
    project = args[0]
    if not os.path.isdir(project):
        die(2, "%s is not a directory" % project)
    try:
        pick, reason = decide_trigger(project)
    except Undecided as e:
        die(1, str(e))
    if pick:
        print("retro: yes %s %s %s" % (pick[0], pick[1], reason))
    else:
        print("retro: no %s" % reason)


ANSWERED = "answered; its answer routes first"


def handoff_decision(project, item):
    """(clear, reason) for one board item."""
    if item.answer:
        return False, ANSWERED
    if item.fields.get("kind") != "handoff":
        return False, "kind is %s, not handoff" % (item.fields.get("kind") or "missing")
    if "retro" not in item.fields:
        return False, "no retro field: not a retro handoff; the owner answers it"
    milestone = item.fields["retro"]
    if not MILESTONE.fullmatch(milestone):
        return False, "retro field %r is not one milestone id" % milestone
    try:
        answer, found, reason = decide_due(project, milestone)
    except Undecided as e:
        return False, "retro due for %s is undecided: %s" % (milestone, e)
    if answer or not found:
        return False, reason
    return True, reason


def handoff(scripts, args):
    if len(args) not in (1, 2):
        die(2, USAGE)
    project = args[0]
    if not os.path.isdir(project):
        die(2, "%s is not a directory" % project)
    path = os.path.join(project, "QUESTIONS.md")
    board_py = os.path.join(scripts, "..", "bot", "board.py")
    try:
        sys.path.insert(0, os.path.dirname(board_py))
        import board
        with open(path) as f:
            items = board.parse(f.read())
    except (ImportError, OSError) as e:
        die(1, "cannot read the board %s: %s" % (path, e))
    if len(args) == 1:
        for item in list(items.items):
            if item.fields.get("kind") == "handoff":
                handoff_one(board_py, path, project, item.id, item)
        return
    qid = args[1]
    if items.get(qid) is None:
        die(1, "no item %s on %s" % (qid, path))
    handoff_one(board_py, path, project, qid, items.get(qid))


def handoff_one(board_py, path, project, qid, item):
    clear, reason = handoff_decision(project, item)
    if not clear:
        print("handoff: keep %s: %s" % (qid, reason))
        return
    p = subprocess.run([sys.executable, board_py, path, "delete", qid, "--unanswered"],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if p.returncode == 3:
        print("handoff: keep %s: %s" % (qid, ANSWERED))
        return
    if p.returncode != 0:
        die(1, "board.py delete %s failed (exit %d): %s" % (qid, p.returncode, last_line(p.stderr)))
    print("handoff: clear %s: %s; deleted" % (qid, reason))


def main():
    scripts, args = sys.argv[1], sys.argv[2:]
    signal.signal(signal.SIGINT, interrupted)
    signal.signal(signal.SIGTERM, interrupted)
    try:
        if args[:1] == ["gather"]:
            gather(scripts, args[1:])
        elif args[:1] == ["record"]:
            record(args[1:])
        elif args[:1] == ["due"]:
            due(args[1:])
        elif args[:1] == ["trigger"]:
            trigger(args[1:])
        elif args[:1] == ["handoff"]:
            handoff(scripts, args[1:])
        else:
            die(2, USAGE)
    except Interrupted:
        die(4, "interrupted")


main()
PY

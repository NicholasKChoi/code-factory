#!/usr/bin/env bash
# Collects the retro's evidence for one window into a bundle dir (agents/retro.md), and records the
# window's end in the project checkpoint once the retro is applied (pipelines/retro.md).
#
# Usage: retro-gather.sh gather <FACTORY_DIR> <PROJECT_DIR> <bundle dir> [--since-sha <sha>] [--since-date <YYYY-MM-DD>]
#   Window start: without flags, <PROJECT_DIR>/checkpoint.json `retro` holds it as
#   {"lastRun": "<YYYY-MM-DD>", "sha": "<state-branch SHA, full or abbreviated>"}; lastRun is the
#   since-date and sha the since-sha. A missing checkpoint.json, a missing `retro` key, or an empty
#   `retro` object means the whole history and no since-date. Any other form (one key without the
#   other, a lastRun that is not a YYYY-MM-DD date, a non-string sha, another key, unreadable JSON)
#   exits 1 naming the field. Each flag overrides its checkpoint value on its own; the checkpoint is
#   not read when both are given.
#   Pin: the state dir's HEAD, resolved to a full SHA before any collector starts, is the window end.
#   Every state-branch read is taken at the pin (`git log <since-sha>..<pin>`, `git show <pin>:<path>`,
#   `git ls-tree <pin>`), so a commit made during the run, and any uncommitted edit, falls in the next
#   window. With no since-sha the git ranges cover the history up to the pin. A since-sha equal to the
#   pin is an empty window.
#   The cost source is the exception: drive-cost.py reads the working-tree drive logs and selects by
#   date (--since <since-date>), so the pin does not bound it. The PR list `gh` reports merged since
#   the since-date is a GitHub query and is not bounded by the pin either.
#   Sources, run concurrently, one file each in the bundle dir:
#     tickets        tickets.md         `## Rework` and `## Re-spec` sections added in the window to any
#                                       projects/*/tickets file, each after a line
#                                       `=== <slug> <path> <commit>`
#     gate-reports   gate-reports.md    for each ticket with a section in the window, its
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
#   bundle manifest's pin, keeping every other key (a missing checkpoint.json starts as {}).
#   It does not commit. Stdout: `recorded lastRun=<YYYY-MM-DD> sha=<pin>`.
#   Exit codes: 0 written; 1 no manifest in the bundle, a manifest without a valid pin, a checkpoint
#   that is not a JSON object, or a `retro` value that is not an object, with checkpoint.json left
#   unchanged; 2 usage error; 4 interrupted. On every non-zero exit the caller still commits the Apply stage's edits and tells the owner the reason and that the window did not advance.
set -euo pipefail

scripts=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
exec python3 - "$scripts" "$@" <<'PY'
import datetime, json, os, re, signal, subprocess, sys

USAGE = ("usage: retro-gather.sh gather <FACTORY_DIR> <PROJECT_DIR> <bundle dir> "
         "[--since-sha <sha>] [--since-date <YYYY-MM-DD>]\n"
         "       retro-gather.sh record <PROJECT_DIR> <bundle dir>")
SOURCES = (("tickets", "tickets.md"), ("gate-reports", "gate-reports.md"),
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


def checkpoint_window(project):
    path = os.path.join(project, "checkpoint.json")
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        return None, None
    except (OSError, ValueError) as e:
        die(1, "%s: unreadable JSON: %s" % (path, e))
    if not isinstance(data, dict):
        die(1, "%s: not a JSON object" % path)
    retro = data.get("retro", {})
    if not isinstance(retro, dict):
        die(1, "%s: retro is not an object" % path)
    extra = sorted(set(retro) - {"lastRun", "sha"})
    if extra:
        die(1, "%s: retro.%s is not a known field" % (path, extra[0]))
    if not retro:
        return None, None
    for key in ("lastRun", "sha"):
        if key not in retro:
            die(1, "%s: retro.%s is missing" % (path, key))
    if not is_date(retro["lastRun"]):
        die(1, "%s: retro.lastRun is not a YYYY-MM-DD date" % path)
    if not isinstance(retro["sha"], str):
        die(1, "%s: retro.sha is not a string" % path)
    return retro["lastRun"], retro["sha"]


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


def collect_gate_reports(repo, ctx):
    tickets = set()
    for _, path, _ in window_sections(repo):
        m = re.match(r"[A-Za-z][A-Za-z0-9]*-\d+", os.path.basename(path))
        if m:
            tickets.add((path.split("/")[1], m.group(0)))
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
        col = None
        for line in repo.show(path).splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if col is None:
                col = cells.index("pr") if "pr" in cells else -1
                continue
            if 0 <= col < len(cells):
                m = re.fullmatch(r"#?(\d+)|\S*/pull/(\d+)", cells[col])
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


COLLECTORS = {"tickets": collect_tickets, "gate-reports": collect_gate_reports,
              "pr-comments": collect_pr_comments, "evidence": collect_evidence,
              "graph-history": collect_graph_history, "priors": collect_priors, "cost": collect_cost}


def collector_child(name, path, repo, ctx, wfd):
    """Runs in a forked child: writes the source file, then its status as JSON to the pipe."""
    status = {"ok": True}
    try:
        text = COLLECTORS[name](repo, ctx)
    except Failed as e:
        status = {"ok": False, "exit": e.code, "stderr": e.stderr}
        text = "failed: exit %d\n%s" % (e.code, e.stderr)
    except Exception as e:
        status = {"ok": False, "exit": 1, "stderr": "%s: %s\n" % (type(e).__name__, e)}
        text = "failed: exit 1\n" + status["stderr"]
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
        since_date, since_sha = checkpoint_window(project)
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
    data.setdefault("retro", {}).update(lastRun=today, sha=m.group(1))
    with open(path + ".tmp", "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(path + ".tmp", path)
    print("recorded lastRun=%s sha=%s" % (today, m.group(1)))


def main():
    scripts, args = sys.argv[1], sys.argv[2:]
    signal.signal(signal.SIGINT, interrupted)
    signal.signal(signal.SIGTERM, interrupted)
    try:
        if args[:1] == ["gather"]:
            gather(scripts, args[1:])
        elif args[:1] == ["record"]:
            record(args[1:])
        else:
            die(2, USAGE)
    except Interrupted:
        die(4, "interrupted")


main()
PY

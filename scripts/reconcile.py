#!/usr/bin/env python3
"""Does the mechanical part of manage.md `run` step 0 (0.1 to 0.4 and the 0.5 selection) and prints one
line per action for the manager; also prints the `behind:` log line. Stdlib only.

Usage:
  reconcile.py run <PROJECT_DIR> <host/repo> <baseBranch> [--always-read] [--skip-rebase-above <pr>]
  reconcile.py behind <PROJECT_DIR> <pr> exit <code> | merge <result> <base tip>

run
  Options come in either order after the positionals. --always-read makes the batched read even when
  the base did not move (Mode merge). --skip-rebase-above <pr> (a positive integer, at most once) drops
  that PR's `rebase-above` line only; a PR not merged in this call is no effect.

  REPO.md is <PROJECT_DIR>/../../REPO.md; its column-0 frontmatter `humanReviewSignal:` (quotes and a
  ` #` comment dropped) is `undraft` when absent or empty, else `undraft`, `approve`, or
  `label:<name>`. The signal an open PR carries: undraft, `isDraft` false; approve, `reviewDecision`
  APPROVED; label:<name>, a `labels` entry whose `name` equals <name>.

  Reads, all before any write: TASK-GRAPH.md, ARCHIVE.md, checkpoint.json, tickets/, run logs (state.py;
  an unreadable one is exit 2);
  then `git fetch --no-auto-maintenance -q origin <baseBranch>` in the code repo code-repo.py prints;
  then one `gh pr list`. Tracked PRs: the `pr` cell (a bare PR number) of every graph row, plus every
  openPRs key. The base moved when the fetched tip differs from checkpoint.json lastBaseSha.
    un-drafted-only (base unchanged, no --always-read): `gh pr list --repo <host/repo> --state open
      --json number,state,isDraft,headRefName[,reviewDecision|,labels] --limit <n>`, n at least the
      tracked PRs whose row is in_review (and at least 100). It decides only the review signal.
    batched (otherwise): `gh pr list --repo <host/repo> --state all --json
      number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus[,signal field]
      --limit <n>`, n at least the tracked PRs (and at least 100).
    A tracked PR the form needs (every tracked PR batched; those with an in_review row un-drafted-only)
    that the list lacks is read with `gh pr view <pr> --repo <host/repo> --json <same fields>`; in the
    un-drafted-only form one that is not OPEN is left for the next batched read. Merged is `state`
    MERGED; mergedAt decides nothing.

  Writes, in this order; each line is printed and flushed right after the write it reports:
    1. 0.1: a ticket tickets/<ID>-*.md whose id has no row in TASK-GRAPH.md or ARCHIVE.md gets a
       `draft` row (`graph.py add`: id, title from `# <ID>: <title>`, milestone, criteria, component,
       risk, dependsOn from `Depends on` (`none` is empty), status=draft, ticket). criteria is `none`
       for Milestone none, else the <milestone>.<n> tokens of `Source`. A missing or unparseable
       field, or a milestone ticket whose Source names no criterion, gets no row and one stderr line.
       No stdout line.
    2. Each merged tracked PR with a graph row, in row order: `graph.py set <id> status=integrated`
       (skipped when already integrated), then removal of its openPRs entry (skipped when it has none),
       then, when either write ran:
         integrated <id> #<pr> old-tip <sha|none> base <baseRefName>
         rebase-above #<pr> <merged branch> <old tip|none> <child>...
       old tip is the removed entry's headSha. Children, bottom-up: the open PR whose row depends on
       the merged row and whose base is the merged branch or <baseBranch>, then each open PR based on
       the one below. No rebase-above line with no children, for --skip-rebase-above <pr>, or when the
       merged PR's baseRefName is not <baseBranch> (the integrated line's base field reports that).
    3. Each in_review row whose PR is open and carries the signal: `graph.py set <id>
       status=awaiting_merge`, then `awaiting_merge <id> #<pr>`.
    4. Base moved only: each integrated row no live row (status not integrated, superseded, or
       discarded) depends on: `graph.py archive <id>`, then `archived <id>`.
    5. lastBaseSha = the fetched tip when the base moved, unless the batched read reported
       mergeStateStatus UNKNOWN for an open PR whose row is in_review. The last write.
  Then, with no write: when the batched read ran, `behind #<pr> <branch>` for each open tracked PR
  reading DIRTY or BEHIND whose row is in_review, or is awaiting_merge with a latest decline
  (declines.latest, read before any write) of class merge-failed, unless the dedupe blocks it; then
  `refresh #<pr>` for each open tracked PR; then `base <sha> moved|unchanged`. Merge-failed comes only
  from Auto-merge's own merge attempt (`merge.py run`), so it marks a PR Auto-merge chose to merge; an
  awaiting_merge row with any other latest decline, none, or one a `resolved:` line cleared is not
  selected. A run log that cannot be read for that decline is exit 2 before any write.

  Dedupe: a run-log line is PR <n>'s when it holds `behind: #<n> ` at its start or after whitespace (a
  time prefix). Fields after it: `exit <code>` or `merge`, then an optional result, then `at <tip>`;
  text after the tip is ignored. The PR's latest such line (logs in name order, lines in file order)
  blocks it when its tip is the current base tip (one a prefix of the other) and its result is
  `failed`, or, with no result field, its exit code is non-zero.

  Exit 0 the call completed; 1 `git fetch`, code-repo.py, or `gh` failed, or `gh` output was not a JSON
  list (an object for `pr view`): nothing written, nothing on stdout; 2 bad arguments, a missing or
  unreadable REPO.md, an unknown humanReviewSignal form, or a malformed state file: nothing written,
  nothing on stdout; also 2 when a graph.py call or a checkpoint write fails mid-way: the failed call on
  stderr, stdout holds exactly the completed actions' lines, lastBaseSha unchanged, and a rerun
  finishes the rest (an integrated row whose openPRs entry is still there gets the removal and both
  lines).

behind
  Prints `behind: #<pr> <call> <result> at <base tip>` and writes nothing. <call> is `exit <code>` (an
  integer) or `merge`; <result> is pushed, aborted, deferred, or failed; <base tip> is 7 to 40 hex
  digits. Anything else: exit 2, nothing on stdout.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import declines  # noqa: E402
import mdtable  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402

GH_TIMEOUT = 120
FETCH_TIMEOUT = 300
MIN_LIMIT = 100
PR = re.compile(r"[1-9][0-9]*")
LIVE_NOT = ("integrated", "superseded", "discarded")
RESULTS = ("pushed", "aborted", "deferred", "failed")


class Usage(Exception):
    """Exit 2 before any write."""


class ReadFailed(Exception):
    """Exit 1 before any write."""


class WriteFailed(Exception):
    """Exit 2 after some writes."""


def say(line):
    print(line, flush=True)


def first_line(text):
    return next((s.strip() for s in text.splitlines() if s.strip()), "")


# ---- reading


def signal_setting(project):
    path = os.path.join(project, os.pardir, os.pardir, "REPO.md")
    try:
        with open(path) as f:
            text = f.read()
    except OSError as e:
        raise Usage("cannot read REPO.md: %s" % e)
    value = nx.frontmatter_value(text, "humanReviewSignal") or "undraft"
    if value in ("undraft", "approve") or re.fullmatch(r"label:\S.*", value):
        return value
    raise Usage("unknown humanReviewSignal value in REPO.md: %r" % value)


def signal_field(signal):
    return {"undraft": "", "approve": ",reviewDecision"}.get(signal, ",labels")


def carries(pr, signal):
    if signal == "undraft":
        return pr.get("isDraft") is False
    if signal == "approve":
        return pr.get("reviewDecision") == "APPROVED"
    name = signal[len("label:"):]
    labels = pr.get("labels")
    return isinstance(labels, list) and any(isinstance(x, dict) and x.get("name") == name for x in labels)


def archived_ids(project):
    path = os.path.join(project, "ARCHIVE.md")
    try:
        with open(path) as f:
            text = f.read()
    except FileNotFoundError:
        return set()
    return {r["id"] for r in mdtable.rows(text, {"id"}, where=path) if r.get("id")}


def read_state(project):
    try:
        cols, rows = state.graph(project)
        cp = state.checkpoint(project)
        archived = archived_ids(project)
    except (state.StateError, mdtable.TableError, OSError) as e:
        raise Usage(str(e))
    prs = cp.get("openPRs", {})
    if not isinstance(prs, dict):
        raise Usage("checkpoint.json openPRs is not an object")
    return cols, rows, cp, archived


def fetch_tip(project, base):
    try:
        done = subprocess.run(plugin.script_cmd("code-repo", project), capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise ReadFailed("code-repo.py: %s" % first_line(done.stderr or done.stdout))
        repo = done.stdout.strip()
        done = subprocess.run(["git", "-C", repo, "fetch", "--no-auto-maintenance", "-q", "origin", base],
                              capture_output=True, text=True, timeout=FETCH_TIMEOUT)
        if done.returncode:
            raise ReadFailed("git fetch origin %s: %s" % (base, first_line(done.stderr) or "failed"))
        done = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "-q", "refs/remotes/origin/%s^{commit}" % base],
                              capture_output=True, text=True, timeout=60)
        if done.returncode:
            raise ReadFailed("no origin/%s after the fetch" % base)
        return done.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ReadFailed(str(e))


def gh(*args):
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ReadFailed("gh %s: %s" % (args[1], e))
    if done.returncode:
        raise ReadFailed("gh %s: %s" % (args[1], first_line(done.stderr) or "exit %d" % done.returncode))
    try:
        return json.loads(done.stdout)
    except ValueError as e:
        raise ReadFailed("gh %s output is not JSON: %s" % (args[1], e))


def read_prs(repo, fields, state_arg, limit, needed):
    """{number str: pr dict} from one list call, plus one view call per needed PR the list lacks."""
    listed = gh("pr", "list", "--repo", repo, "--state", state_arg, "--json", fields, "--limit", str(limit))
    if not isinstance(listed, list) or not all(isinstance(p, dict) and "number" in p for p in listed):
        raise ReadFailed("gh pr list output is not a PR list")
    prs = {str(p["number"]): p for p in listed}
    for n in needed:
        if n in prs:
            continue
        view = gh("pr", "view", n, "--repo", repo, "--json", fields)
        if not isinstance(view, dict):
            raise ReadFailed("gh pr view %s output is not a PR object" % n)
        view.setdefault("number", int(n))
        prs[n] = view
    return prs


# ---- tickets (0.1)


def header_field(text, name):
    m = re.search(r"(?m)^- \*\*%s\*\*:[ \t]*(.*)$" % re.escape(name), text)
    return m.group(1).strip() if m else None


def ticket_row(path, tid):
    """(cells dict, None) or (None, the field that failed)."""
    with open(path) as f:
        text = f.read()
    m = re.search(r"(?m)^# %s: (.+)$" % re.escape(tid), text)
    if not m or "|" in m.group(1):
        return None, "title"
    cells = {"id": tid, "title": m.group(1).strip()}
    for field, col in (("Milestone", "milestone"), ("Component", "component"), ("Risk", "risk")):
        value = header_field(text, field)
        if not value or "|" in value or " " in value:
            return None, field
        cells[col] = value
    deps = header_field(text, "Depends on")
    if deps is None:
        return None, "Depends on"
    ids = re.findall(r"\b[A-Z][A-Z0-9]*-\d+\b", deps)
    if not ids and deps.strip("` ").lower() != "none":
        return None, "Depends on"
    cells["dependsOn"] = ",".join(dict.fromkeys(ids))
    if cells["milestone"] == "none":
        cells["criteria"] = "none"
    else:
        source = header_field(text, "Source") or ""
        crit = re.findall(r"(?<![\w.])%s\.\d+\b" % re.escape(cells["milestone"]), source)
        if not crit:
            return None, "Source"
        cells["criteria"] = ",".join(dict.fromkeys(crit))
    cells["status"] = "draft"
    cells["ticket"] = "tickets/" + os.path.basename(path)
    return cells, None


def new_tickets(project, known):
    out = []
    for path in sorted(glob.glob(os.path.join(project, "tickets", "*.md"))):
        m = re.match(r"([A-Z][A-Z0-9]*-\d+)-", os.path.basename(path))
        if not m or m.group(1) in known:
            continue
        tid = m.group(1)
        try:
            cells, bad = ticket_row(path, tid)
        except (OSError, ValueError) as e:
            cells, bad = None, "unreadable (%s)" % e
        if cells is None:
            print("reconcile.py: no row for %s: %s field missing or unparseable" % (tid, bad), file=sys.stderr)
            continue
        out.append(cells)
        known.add(tid)
    return out


# ---- the behind: dedupe


def same_commit(a, b):
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


def behind_line(line, pr):
    """(exit code or None for merge, result or None, tip) for PR <pr>'s behind: line, else None."""
    m = re.search(r"(?:^|\s)behind: #%s (.*)$" % re.escape(pr), line)
    if not m:
        return None
    t = m.group(1).split()
    if t[:1] == ["exit"] and len(t) > 1 and re.fullmatch(r"-?\d+", t[1]):
        code, rest = int(t[1]), t[2:]
    elif t[:1] == ["merge"]:
        code, rest = None, t[1:]
    else:
        return None
    if rest[:1] == ["at"] and len(rest) > 1:
        return code, None, rest[1]
    if len(rest) > 2 and rest[0] in RESULTS and rest[1] == "at":
        return code, rest[0], rest[2]
    return None


def read_logs(project):
    """Every run-log line, logs in name order; read before any write (exit 2 when unreadable)."""
    lines = []
    try:
        for path in state.run_logs(project):
            with open(path, errors="replace") as f:
                lines.extend(line.rstrip("\n") for line in f)
    except OSError as e:
        raise Usage("cannot read run logs: %s" % e)
    return lines


def blocked(lines, pr, tip):
    latest = None
    for line in lines:
        got = behind_line(line, pr)
        if got:
            latest = got
    if not latest:
        return False
    code, result, at = latest
    if not same_commit(at, tip):
        return False
    return result == "failed" if result else (code is not None and code != 0)


# ---- writes


def graph_sh(project, *args):
    path = os.path.join(project, "TASK-GRAPH.md")
    try:
        done = subprocess.run(plugin.script_cmd("graph", path, *args), capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise WriteFailed("graph.py %s: %s" % (" ".join(args[:2]), e))
    if done.returncode:
        raise WriteFailed("graph.py %s failed: %s" % (" ".join(args[:2]),
                                                     first_line(done.stderr or done.stdout)))


def checkpoint_write(project, fn, what):
    try:
        state.update_checkpoint(project, fn)
    except (state.StateError, OSError) as e:
        raise WriteFailed("checkpoint.json %s failed: %s" % (what, e))


def children_of(merged_id, merged_branch, base, rows, open_prs):
    """Open-PR branches above a merged PR, bottom-up."""
    order = {r["id"]: i for i, r in enumerate(rows)}
    by_branch = {}
    for r in rows:
        n = r.get("pr", "")
        if n in open_prs:
            by_branch.setdefault(open_prs[n].get("headRefName"), r)
    lowest = [r for r in rows if r.get("pr", "") in open_prs and merged_id in state.deps(r)
              and open_prs[r["pr"]].get("baseRefName") in (merged_branch, base)]
    if not lowest:
        return []
    chain = [open_prs[lowest[0]["pr"]]["headRefName"]]
    others = sorted(open_prs.values(), key=lambda p: (order.get(by_branch.get(p.get("headRefName"), {}).get("id"), 1 << 30),
                                                      int(p["number"])))
    while True:
        nxt = [p for p in others if p.get("baseRefName") == chain[-1] and p.get("headRefName") not in chain]
        if not nxt:
            return chain
        chain.append(nxt[0]["headRefName"])


def run(project, repo, base, always_read, skip):
    signal = signal_setting(project)
    cols, rows, cp, archived = read_state(project)
    known = {r["id"] for r in rows} | archived
    logs = read_logs(project)
    tracked = list(dict.fromkeys([r["pr"] for r in rows if PR.fullmatch(r.get("pr", ""))]
                                 + [k for k in cp.get("openPRs", {}) if PR.fullmatch(k)]))
    row_of = {}
    for r in rows:
        if PR.fullmatch(r.get("pr", "")):
            row_of.setdefault(r["pr"], r)
    in_review = [n for n in tracked if row_of.get(n, {}).get("status") == "in_review"]

    tip = fetch_tip(project, base)
    last = cp.get("lastBaseSha")
    moved = not (isinstance(last, str) and last == tip)
    batched = moved or always_read
    extra = signal_field(signal)
    if batched:
        fields = "number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus" + extra
        prs = read_prs(repo, fields, "all", max(len(tracked), MIN_LIMIT), tracked)
    else:
        fields = "number,state,isDraft,headRefName" + extra
        prs = read_prs(repo, fields, "open", max(len(in_review), MIN_LIMIT), in_review)
    tickets = new_tickets(project, set(known))
    stale = [n for n, p in prs.items() if batched and n in tracked and p.get("state") == "OPEN"
             and p.get("mergeStateStatus") in ("DIRTY", "BEHIND")]
    try:
        merge_failed = {n for n in stale if getattr(declines.latest(project, n), "cls", None) == "merge-failed"}
    except OSError as e:
        raise Usage("cannot read run logs: %s" % e)

    # 1. rows for tickets without one
    for cells in tickets:
        graph_sh(project, "add", *("%s=%s" % kv for kv in cells.items()))
    status = {r["id"]: r.get("status", "") for r in rows}
    open_prs = {n: p for n, p in prs.items() if p.get("state") == "OPEN"}

    # 2. merges
    if batched:
        for r in rows:
            n = r.get("pr", "")
            p = prs.get(n) if PR.fullmatch(n) else None
            if not p or p.get("state") != "MERGED":
                continue
            wrote = False
            if status[r["id"]] != "integrated":
                graph_sh(project, "set", r["id"], "status=integrated")
                status[r["id"]] = "integrated"
                wrote = True
            old = {"tip": None, "had": False}

            def drop(data, n=n, old=old):
                entry = data.get("openPRs", {}).pop(n, None)
                if entry is not None:
                    old["had"] = True
                    sha = entry.get("headSha") if isinstance(entry, dict) else None
                    old["tip"] = sha if isinstance(sha, str) and declines.HEX.fullmatch(sha) else None
            try:
                has = n in state.checkpoint(project).get("openPRs", {})
            except (state.StateError, OSError) as e:
                raise WriteFailed("checkpoint.json read failed: %s" % e)
            if has:
                checkpoint_write(project, drop, "removal of openPRs.%s" % n)
                wrote = wrote or old["had"]
            if not wrote:
                continue
            merged_base = p.get("baseRefName") or ""
            say("integrated %s #%s old-tip %s base %s" % (r["id"], n, old["tip"] or "none", merged_base or "none"))
            if skip == n or merged_base != base:
                continue
            kids = children_of(r["id"], p.get("headRefName"), base, rows, open_prs)
            if kids:
                say("rebase-above #%s %s %s %s" % (n, p.get("headRefName"), old["tip"] or "none", " ".join(kids)))

    # 3. human review signal
    for r in rows:
        n = r.get("pr", "")
        if status.get(r["id"]) == "in_review" and n in open_prs and carries(open_prs[n], signal):
            graph_sh(project, "set", r["id"], "status=awaiting_merge")
            status[r["id"]] = "awaiting_merge"
            say("awaiting_merge %s #%s" % (r["id"], n))

    # 4. archive on a moved base
    if moved:
        live = [r for r in rows if status.get(r["id"]) not in LIVE_NOT] + tickets
        needed = {d for r in live for d in state.deps(r)}
        for r in rows:
            if status.get(r["id"]) == "integrated" and r["id"] not in needed:
                graph_sh(project, "archive", r["id"])
                say("archived %s" % r["id"])

    # 5. lastBaseSha
    hold = batched and any(p.get("mergeStateStatus") == "UNKNOWN" and status.get(row_of.get(n, {}).get("id")) == "in_review"
                           for n, p in open_prs.items())
    if moved and not hold:
        checkpoint_write(project, lambda data: data.__setitem__("lastBaseSha", tip), "lastBaseSha")

    # 0.5 selection
    if batched:
        mine = [n for n in tracked if n in open_prs]
        for n in mine:
            row_status = status.get(row_of.get(n, {}).get("id"))
            if (n in stale and (row_status == "in_review" or row_status == "awaiting_merge" and n in merge_failed)
                    and not blocked(logs, n, tip)):
                say("behind #%s %s" % (n, open_prs[n].get("headRefName")))
        for n in mine:
            say("refresh #%s" % n)
    say("base %s %s" % (tip, "moved" if moved else "unchanged"))


def parse_run(argv):
    if len(argv) < 3:
        raise Usage("run takes <PROJECT_DIR> <host/repo> <baseBranch>")
    project, repo, base = argv[:3]
    always, skip, rest = False, None, argv[3:]
    while rest:
        a = rest.pop(0)
        if a == "--always-read" and not always:
            always = True
        elif a == "--skip-rebase-above" and skip is None and rest and PR.fullmatch(rest[0]):
            skip = rest.pop(0)
        else:
            raise Usage("bad or repeated option: %r" % a)
    if not os.path.isdir(project):
        raise Usage("no project dir: %s" % project)
    if not repo or not base:
        raise Usage("empty <host/repo> or <baseBranch>")
    return os.path.abspath(project), repo, base, always, skip


def behind(argv):
    if len(argv) == 6 and argv[2] == "exit" and re.fullmatch(r"-?\d+", argv[3]):
        call, rest = "exit %s" % argv[3], argv[4:]
    elif len(argv) == 5 and argv[2] == "merge":
        call, rest = "merge", argv[3:]
    else:
        raise Usage("behind takes <PROJECT_DIR> <pr> exit <code>|merge <result> <base tip>")
    if not PR.fullmatch(argv[1]) or rest[0] not in RESULTS or not re.fullmatch(r"[0-9a-f]{7,40}", rest[1]):
        raise Usage("bad <pr>, <result>, or <base tip>")
    say("behind: #%s %s %s at %s" % (argv[1], call, rest[0], rest[1]))


def main(argv):
    try:
        if argv[:1] == ["run"]:
            run(*parse_run(argv[1:]))
        elif argv[:1] == ["behind"]:
            behind(argv[1:])
        else:
            raise Usage("usage: reconcile.py run|behind ...")
    except Usage as e:
        print("reconcile.py: %s" % e, file=sys.stderr)
        return 2
    except ReadFailed as e:
        print("reconcile.py: %s" % e, file=sys.stderr)
        return 1
    except WriteFailed as e:
        print("reconcile.py: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

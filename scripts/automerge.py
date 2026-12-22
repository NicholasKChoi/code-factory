"""merge.sh qualify and merge.sh open: decides whether a PR qualifies for Auto-merge (manage.md,
Auto-merge), and lists the PRs whose latest decline is still open. Stdlib only. Run only by merge.sh,
which checks the arguments; its header states the arguments, the check order, and the exits.

Usage: automerge.py qualify <host/owner/repo> <pr> <project-dir> <caller> <log> <gate> <checks>
       automerge.py open <project-dir>

qualify evaluates the classes in Decline line order and stops at the first unmet one, so a later
class's reads and writes never run once an earlier one is unmet:
  risk           the bold word on the first non-empty line under the `## Merge risk` heading of
                 `gh pr view <pr> --repo <repo> --json body`; unmet when above maxMergeRisk
                 (low < medium < high). A failed read, no such section, or a word other than low,
                 medium, or high is unmet with detail `merge risk unreadable`. The ticket's risk tier
                 is never read.
  gate           unmet when <gate> is fail; empty detail.
  stale-body     `stale-body.sh check <repo> <project-dir> <log> <pr>`; its stdout is parsed, never
                 passed on. Exit 0 holds. Exit 3 with an `open #<pr> unsaved` line is class gate with
                 that line as detail (an unsaved body is an open needs-you: line); otherwise class
                 stale-body with the `open #<pr> stale-body` line. Any other exit is class gate with
                 the first non-empty stderr line, else stdout line, else a text naming the exit,
                 stripped; a call that cannot start is class gate with its error's first line.
  stack          unmet while a dependsOn row of a graph row whose pr is <pr> has a non-empty pr
                 other than <pr> and a status other than integrated; the detail names that PR. A
                 dependency with no row or no pr is ignored.
  no-head        the pin source is <line> for caller open-pr with requireChecks true, else the
                 recorded head (checkpoint.json openPRs.<pr>.headSha). Unmet when the source is the
                 recorded head and none is recorded; when the source is <line>, the <checks> exit is
                 0, and <line> has no `qualified at <sha>`; or when <checks> is exit 1 with a line
                 naming `no current head`, for any caller. For open-pr with requireChecks true, a
                 non-zero exit needs no pin and reads no recorded head.
  checks-pending <checks> exit 124; detail <line>.
  checks-failed  any other non-zero <checks> exit (5 included); detail <line>.
All hold: prints `qualified #<pr> <pin>`, exit 0. One unmet: prints what merge.sh decline prints for
that class, detail, and the recorded head (never the pin): the repeat rule of declines.py, and a
detail ending in ` head <hex>` dropped with an `issue:` line. It writes nothing but what
stale-body.sh check writes, and never readies or merges a PR.

open prints `open #<pr> <decline line>` in ascending PR order for each PR named in a
`needs-you: #<pr> not auto-merged:` line of reports/run-*.md whose declines.latest is not None and
which no task row with that pr has as integrated. Task rows are those of TASK-GRAPH.md and of
ARCHIVE.md beside it (where graph.py archive moves a retired row), each read as state.graph reads
the graph; an archived row counts only when integrated, and a missing ARCHIVE.md has no rows. An
unreadable TASK-GRAPH.md, ARCHIVE.md, or run log is exit 2 with a stderr message naming the file.
<decline line> is the last such line for the PR (logs in name order, lines in file order), from that
`needs-you:` to the right-stripped end. It reads no gh and no checkpoint.json.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import declines  # noqa: E402
import mdtable  # noqa: E402
import next as nx  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402

GH_TIMEOUT = 120
LEVELS = ("low", "medium", "high")
QUALIFIED = re.compile(r"qualified at (%s)(?![0-9a-f])" % declines.HEX.pattern)
UNREADABLE = "merge risk unreadable"


class Usage(Exception):
    """Exit 2: a bad REPO.md value, <checks> form, or state file; the message goes to stderr."""


class Off(Exception):
    """Exit 4: autoMerge.maxMergeRisk is empty or absent."""


def first_line(*texts):
    return next((line.strip() for text in texts for line in text.splitlines() if line.strip()), "")


def require_checks(factory):
    """REPO.md autoMerge.requireChecks; absent or empty reads as True."""
    lines = nx.read(os.path.join(factory, "REPO.md")).splitlines()
    if not lines or lines[0].strip() != "---":
        return True
    block = False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line and not line[0].isspace():
            block = re.fullmatch(r"autoMerge:\s*(#.*)?", line) is not None
        elif block and (m := re.match(r"\s+requireChecks:(.*)", line)):
            value = nx.unquote(m.group(1))
            if value in ("", "true", "false"):
                return value != "false"
            raise Usage("unknown autoMerge.requireChecks value in REPO.md: %r" % value)
    return True


def settings(project, checks):
    """(maxMergeRisk, requireChecks) after steps 2 and 3 of the header's check order."""
    factory = os.path.join(project, os.pardir, os.pardir)
    try:
        maximum = nx.max_merge_risk(factory)
        if maximum is None:
            raise Off()
        required = require_checks(factory)
    except (nx.Failure, OSError) as e:
        raise Usage(str(e))
    if required and checks == "none":
        raise Usage("autoMerge.requireChecks is true, so <checks> must be <exit>:<line>, not none")
    if not required and checks != "none":
        raise Usage("autoMerge.requireChecks is false, so <checks> must be none")
    return maximum, required


def read_state(project):
    try:
        return state.checkpoint(project), state.graph(project)[1]
    except (state.StateError, mdtable.TableError, OSError) as e:
        raise Usage(str(e))


def merge_risk(repo, pr):
    """The bold word on the first non-empty line under `## Merge risk`, or None."""
    try:
        done = subprocess.run(["gh", "pr", "view", pr, "--repo", repo, "--json", "body"],
                              capture_output=True, text=True, timeout=GH_TIMEOUT)
        body = json.loads(done.stdout)["body"] if done.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError):
        return None
    if not isinstance(body, str):
        return None
    lines = iter(body.splitlines())
    for line in lines:
        if line.strip() == "## Merge risk":
            under = next((text.strip() for text in lines if text.strip()), "")
            m = re.match(r"\*\*(\w+)\*\*", under)
            return m.group(1) if m and m.group(1) in LEVELS else None
    return None


def stale_body(repo, project, log, pr):
    """(class, detail) when `stale-body.sh check` leaves the PR unmet, else None."""
    try:
        done = subprocess.run(plugin.script_cmd("stale-body", "check", repo, project, log, pr),
                              capture_output=True, text=True)
    except OSError as e:
        return "gate", first_line(str(e)) or "stale-body.sh check could not start"
    if done.returncode == 0:
        return None
    lines = [line.strip() for line in done.stdout.splitlines()]
    if done.returncode == 3:
        if "open #%s unsaved" % pr in lines:
            return "gate", "open #%s unsaved" % pr
        return "stale-body", "open #%s stale-body" % pr if "open #%s stale-body" % pr in lines else ""
    return "gate", (first_line(done.stderr, done.stdout)
                    or "stale-body.sh check exited %d" % done.returncode)


def blocking_dependency(rows, pr):
    """A dependency of the PR's rows whose own PR is open, as a detail, or None."""
    by_id = {row["id"]: row for row in rows}
    own = [row for row in rows if row.get("pr") == pr]
    for row in own:
        for dep in state.deps(row):
            below = by_id.get(dep)
            if below is None or below.get("pr", "") in ("", pr):
                continue
            if below.get("status") != "integrated":
                return "#%s (%s) is %s" % (below["pr"], dep, below.get("status", ""))
    return None


def checks_result(checks):
    """(exit, line) of <checks>; (0, "") for none."""
    if checks == "none":
        return 0, ""
    code, line = checks.split(":", 1)
    return int(code), line


def pin_or_no_head(caller, required, checks, recorded):
    """(pin, None), (None, no-head detail), or (None, None) when the checks class decides alone."""
    code, line = checks_result(checks)
    if code == 1 and "no current head" in line:
        return None, line
    if caller == "open-pr" and required:
        if code != 0:
            return None, None
        m = QUALIFIED.search(line)
        return (m.group(1), None) if m else (None, line)
    return (recorded, None) if recorded else (None, "no recorded head")


def checks_class(checks):
    code, line = checks_result(checks)
    if code == 0:
        return None
    return ("checks-pending" if code == 124 else "checks-failed"), line


def first_unmet(repo, pr, project, caller, log, gate, checks, maximum, required, cp, rows):
    """(class, detail) of the first unmet class in Decline line order, or ("", pin) when all hold."""
    risk = merge_risk(repo, pr)
    if risk is None:
        return "risk", UNREADABLE
    if LEVELS.index(risk) > LEVELS.index(maximum):
        return "risk", "merge risk %s is above maxMergeRisk %s" % (risk, maximum)
    if gate == "fail":
        return "gate", ""
    unmet = stale_body(repo, project, log, pr)
    if unmet:
        return unmet
    blocker = blocking_dependency(rows, pr)
    if blocker:
        return "stack", blocker
    pin, no_head = pin_or_no_head(caller, required, checks, state.recorded_head(cp, pr))
    if no_head is not None:
        return "no-head", no_head
    return checks_class(checks) or ("", pin)


def qualify(repo, pr, project, caller, log, gate, checks):
    try:
        maximum, required = settings(project, checks)
        cp, rows = read_state(project)
    except Off:
        return 4
    except Usage as e:
        print("merge.sh qualify: %s" % e, file=sys.stderr)
        return 2
    cls, detail = first_unmet(repo, pr, project, caller, log, gate, checks, maximum, required, cp, rows)
    if not cls:
        print("qualified #%s %s" % (pr, detail))
        return 0
    for line in declines.decline_lines(project, pr, cls, detail, state.recorded_head(cp, pr)):
        print(line)
    return 3


def archived_rows(project):
    path = os.path.join(project, "ARCHIVE.md")
    try:
        with open(path) as f:
            text = f.read()
    except FileNotFoundError:
        return []
    cols = next((h for h, _ in mdtable.tables(text) if h and h[0] == "id"), [])
    return [r for r in mdtable.rows(text, {"id"}, where=path) if r["id"] and list(r) == cols]


def open_declines(project):
    decline = re.compile(r"needs-you: #([1-9][0-9]*) not auto-merged:")
    last = {}
    try:
        rows = state.graph(project)[1] + archived_rows(project)
        for path in state.run_logs(project):
            with open(path, errors="replace") as f:
                for line in f:
                    found = {}
                    for m in decline.finditer(line):
                        found.setdefault(m.group(1), line[m.start():].rstrip())
                    last.update(found)
    except (mdtable.TableError, OSError) as e:
        print("merge.sh open: %s" % e, file=sys.stderr)
        return 2
    merged = {row.get("pr") for row in rows if row.get("status") == "integrated"}
    for pr in sorted(last, key=int):
        if pr not in merged and declines.latest(project, pr) is not None:
            print("open #%s %s" % (pr, last[pr]))
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "open":
        sys.exit(open_declines(sys.argv[2]))
    sys.exit(qualify(*sys.argv[2:9]))

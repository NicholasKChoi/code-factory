#!/usr/bin/env python3
"""Writes a Rework section from a gate's report and sets the task's row to rework. Stdlib only. Both
a CLI (the manager's Rework in place) and a module (run-pass.py imports it by path, with the helpers
that read a ticket's Rework sections).

Usage: rework.py append <PROJECT_DIR> <id> <report> <gate> [--text]

<gate> is review, acceptance-test, or suite; it is also the verdict.py agent <report> is parsed as.
Its bounce word is REQUEST_CHANGES, IMPL_DEFECT, or FAIL. --text is valid only with gate review, and
only when the report holds `text-only: yes`; a report with `text-only: yes` needs it. There is no
flag for a (rebase) Rework: it has no report, so the manager writes it by hand.

Checks, in this order, all before anything is written: the gate is review, acceptance-test, or
suite, and --text comes only with review; the row exists and its ticket file reads; the report
parses; its word is the gate's bounce word; for review, --text agrees with the report's `text-only`
key; it has a Required fixes item for the task (for suite, under `### <id>`); each `criterion: <n>:`
is within the Acceptance criteria list.

The section appended after the ticket body, one blank line before it:
  ## Rework N - <today> (<gate>)            `(<gate>, text)` with --text
  Source: reports/<report basename>; passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>
  <blank>
  ### Required fixes
  <the items verbatim>
N is the count of `## Rework` headings outside fences plus 1, never the row's reworkCount.
Passed tips are the latest Rework's `Source:` tips (none after a later `## Re-spec` heading), minus
the bounced gate's own, listed in gate order (review, acceptance-test, suite). An acceptance-test
bounce records the row's branchTip as `review`; a suite bounce always has none. The bounced tip is the
report's `tip:` (suite: `sha:`), else the row's branchTip.
Each `criterion: <n>:` replaces Acceptance criteria item n in place; each `criterion: new:` is
inserted before the `No INVARIANTS.md regressions` item, else after the last item; each is tagged
`(rework N)`.

Then `ticket-lint.py --graph <PROJECT_DIR>/TASK-GRAPH.md` on the ticket, then one
`graph.py <graph> set <id> status=rework [reworkCount=<count + 1>]`; a non-numeric reworkCount counts
as 0, and --text leaves it unchanged. It decides neither the reworkCap nor the re-spec threshold.

stdout on success: `rework <id> <N> <reworkCount>` (the count after the call); stderr: each
`: warning: ` line of the lint. Exit codes:
  0  written and row set
  2  usage, including an unknown flag or --rebase, a flag that disagrees with the gate or report, a
     missing ticket file, an id with no row, a report verdict.py cannot parse (its reason on stderr), a
     `criterion: <n>:` past the list, or a failed `graph.py set`; nothing written, except after a
     failed set, when the section stays
  3  the report's word is not the gate's bounce word, or it has no Required fixes for the task; nothing
     written
  4  lint errors: the section stays in the file, the row is unchanged, the lint output is on stderr

Module use: append(project, rid, report, gate, text=False, write=None, set_row=None, warn=None)
returns Result(n, rework_count, warnings) and raises ReworkError subclasses (UsageError, NotBounce,
NoFixes, CriterionError with .criterion, LintError with .n and .output, SetError), each with .code.
write(path, text) and set_row(cells) default to writing the file and one graph.py set; the driver
passes its own so its bookkeeping stays in one place. warn(line) is called for each lint warning
before set_row, in the order the lint printed them.
"""
import argparse
import datetime
import importlib.util
import os
import re
import subprocess
import sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _load_verdict():
    spec = importlib.util.spec_from_file_location("verdict", os.path.join(HERE, "verdict.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["verdict"] = mod
    spec.loader.exec_module(mod)
    return mod


verdict = sys.modules.get("verdict") or _load_verdict()
import plugin  # noqa: E402
import state  # noqa: E402

GATE_ORDER = ("review", "acceptance-test", "suite")
BOUNCE_WORD = {"review": "REQUEST_CHANGES", "acceptance-test": "IMPL_DEFECT", "suite": "FAIL"}
SOURCE = re.compile(r"^Source: (\S+); passed tips: (.*); bounced tip: (\S+)\s*$")
REWORK_HEAD = re.compile(r"^## Rework (\d+) - \S+ \(([a-z-]+)(, text)?\)\s*$")
CRIT_ITEM = re.compile(r"^- \[[ x]\] ")

Result = namedtuple("Result", "n rework_count warnings")


class ReworkError(Exception):
    code = 2


class UsageError(ReworkError):
    pass


class NotBounce(ReworkError):
    code = 3


class NoFixes(ReworkError):
    code = 3


class CriterionError(ReworkError):
    def __init__(self, criterion):
        super().__init__(f"criterion {criterion} past the list")
        self.criterion = criterion


class LintError(ReworkError):
    code = 4

    def __init__(self, n, output):
        super().__init__(output)
        self.n = n
        self.output = output


class SetError(ReworkError):
    pass


def rework_sections(text):
    """[(line index, N, gate, text_only)] of `## Rework` headings outside fences."""
    lines = text.split("\n")
    fl = verdict.fence_map(lines)
    out = []
    for i, line in enumerate(lines):
        if not fl[i] and line.startswith("## Rework "):
            m = REWORK_HEAD.match(line)
            out.append((i, m.group(1) if m else None, m.group(2) if m else None, bool(m and m.group(3))))
    return out


def latest_rework(text):
    """Latest Rework section info, or None. A `## Re-spec` heading after it voids its delta tips."""
    lines = text.split("\n")
    fl = verdict.fence_map(lines)
    secs = rework_sections(text)
    if not secs:
        return None
    i, _, gate, text_only = secs[-1]
    info = {"heading": lines[i].strip(), "gate": gate, "text": text_only, "source": None,
            "passed": {}, "bounced": None}
    respec_after = any(not fl[j] and lines[j].startswith("## Re-spec ") for j in range(i + 1, len(lines)))
    for j in range(i + 1, len(lines)):
        if not fl[j] and lines[j].startswith("## "):
            break
        m = SOURCE.match(lines[j])
        if m and not respec_after:
            info["source"] = m.group(1)
            info["bounced"] = m.group(3)
            if m.group(2).strip() != "none":
                for part in m.group(2).split(","):
                    g, _, sha = part.strip().partition("=")
                    if g and sha:
                        info["passed"][g] = sha
            break
    return info


def first_review(text):
    """True when the latest Rework is a review's, not `(..., text)`, no earlier one came from a gate with a
    fix that was not text (a `rebase` does not count), and no `## Re-spec` follows it."""
    lines = text.split("\n")
    fl = verdict.fence_map(lines)
    secs = rework_sections(text)
    if not secs or secs[-1][2] != "review" or secs[-1][3]:
        return False
    if any(not s[3] and s[2] != "rebase" for s in secs[:-1]):
        return False
    return not any(not fl[j] and lines[j].startswith("## Re-spec ") for j in range(secs[-1][0] + 1, len(lines)))


def criteria_items(lines):
    """(start, end) of the Acceptance criteria section and [(first, last+1)] of its items."""
    fl = verdict.fence_map(lines)
    start = None
    for i, line in enumerate(lines):
        if not fl[i] and line.rstrip() == "## Acceptance criteria":
            start = i + 1
            break
    if start is None:
        return None, None, []
    end = len(lines)
    for i in range(start, len(lines)):
        if not fl[i] and lines[i].startswith("## "):
            end = i
            break
    items = []
    for i in range(start, end):
        if CRIT_ITEM.match(lines[i]):
            items.append([i, i + 1])
        elif items and lines[i].startswith("  ") and lines[i].strip() and items[-1][1] == i:
            items[-1][1] = i + 1
    return start, end, items


def apply_criteria(lines, edits, n):
    """Returns new lines with criterion edits applied, or raises ValueError(n) for an n past the list."""
    _, _, items = criteria_items(lines)
    for k, _ in edits:
        if k is not None and (k < 1 or k > len(items)):
            raise ValueError(k)
    if not edits:
        return lines
    replace, inserts = {}, []
    for k, text in edits:
        if k is None:
            inserts.append(f"- [ ] {text} (rework {n})")
        else:
            replace[k - 1] = f"- [ ] {text} (rework {n})"
    anchor = None
    for idx, (a, _) in enumerate(items):
        if lines[a][6:].startswith("No INVARIANTS.md regressions"):
            anchor = idx
    out = []
    item_at = {a: (idx, b) for idx, (a, b) in enumerate(items)}
    insert_line = items[anchor][0] if anchor is not None else (items[-1][1] if items else None)
    if insert_line is None and inserts:
        raise ValueError("no criteria list")
    i = 0
    while i < len(lines):
        if i == insert_line:
            out.extend(inserts)
        if i in item_at:
            idx, b = item_at[i]
            if idx in replace:
                out.append(replace[idx])
                i = b
                continue
        out.append(lines[i])
        i += 1
    if insert_line == len(lines):
        out.extend(inserts)
    return out


def _write_file(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _checked_report(report, gate, text):
    """The parsed report and the fixes to copy, after every report check."""
    try:
        v = verdict.parse(report, gate)
    except verdict.Unparsed as e:
        raise UsageError(f"{report}: unparsed: {e}") from e
    if v.word != BOUNCE_WORD[gate]:
        raise NotBounce(f"{gate} report verdict is {v.word}, not {BOUNCE_WORD[gate]}")
    if gate == "review" and text != (v.keys.get("text-only") == "yes"):
        raise UsageError("--text %s a report with text-only: %s" % (
            "on" if text else "missing on", v.keys.get("text-only", "absent")))
    return v


def append(project, rid, report, gate, text=False, write=None, set_row=None, warn=None):
    project = os.path.realpath(project)
    graph_path = os.path.join(project, "TASK-GRAPH.md")
    if gate not in BOUNCE_WORD:
        raise UsageError(f"gate must be one of {', '.join(GATE_ORDER)}")
    if text and gate != "review":
        raise UsageError("--text is valid only with gate review")
    try:
        _, rows = state.graph(project)
    except (OSError, ValueError) as e:
        raise UsageError(f"{graph_path}: {e}") from e
    row = next((r for r in rows if r["id"] == rid), None)
    if row is None:
        raise UsageError(f"no row for {rid} in {graph_path}")
    ticket = os.path.join(project, row.get("ticket", ""))
    try:
        with open(ticket, encoding="utf-8") as f:
            body_text = f.read()
    except OSError as e:
        raise UsageError(f"ticket {ticket}: {e.strerror or e}") from e
    v = _checked_report(report, gate, text)
    fixes = [f for f in v.fixes if gate != "suite" or f.task == rid]
    if not fixes:
        raise NoFixes(f"{gate} report has no Required fixes for {rid}")

    n = len(rework_sections(body_text)) + 1
    prev = latest_rework(body_text)
    passed = dict(prev["passed"]) if prev and gate != "suite" else {}
    if gate == "acceptance-test":
        passed["review"] = row.get("branchTip", "")
    passed.pop(gate, None)
    plist = ", ".join(f"{g}={passed[g]}" for g in GATE_ORDER if g in passed) or "none"
    bounced = v.keys.get("sha" if gate == "suite" else "tip") or row.get("branchTip", "")
    try:
        lines = apply_criteria(body_text.split("\n"), [c for f in fixes for c in f.criteria], n)
    except ValueError as e:
        raise CriterionError(e.args[0]) from e

    head = f"## Rework {n} - {datetime.date.today().isoformat()} ({gate}{', text' if text else ''})"
    src = f"Source: reports/{os.path.basename(report)}; passed tips: {plist}; bounced tip: {bounced}"
    section = "\n".join([head, src, "", "### Required fixes"] + [f.text for f in fixes])
    (write or _write_file)(ticket, "\n".join(lines).rstrip("\n") + "\n\n" + section + "\n")

    p = subprocess.run(["python3", os.path.join(HERE, "ticket-lint.py"), "--graph", graph_path, ticket],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode != 0:
        raise LintError(n, p.stdout.strip() or p.stderr.strip())
    warnings = [ln for ln in p.stdout.splitlines() if ": warning: " in ln]
    for ln in warnings:
        if warn:
            warn(ln)

    count = row.get("reworkCount", "")
    count = int(count) if count.isdigit() else 0
    cells = {"status": "rework"}
    if not text:
        count += 1
        cells["reworkCount"] = str(count)
    (set_row or (lambda c: _graph_set(graph_path, rid, c)))(cells)
    return Result(n, count, warnings)


def _graph_set(graph_path, rid, cells):
    args = [f"{k}={v}" for k, v in cells.items()]
    try:
        cmd = plugin.script_cmd("graph", graph_path, "set", rid, *args)
    except FileNotFoundError as e:
        raise SetError("graph.py set %s: no script named %s" % (rid, e))
    p = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if p.returncode != 0:
        raise SetError("graph.py set %s: %s" % (rid, p.stderr.strip() or p.stdout.strip()))


def main(argv):
    ap = argparse.ArgumentParser(prog="rework.py", allow_abbrev=False)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("append", allow_abbrev=False)
    a.add_argument("project")
    a.add_argument("id")
    a.add_argument("report")
    a.add_argument("gate")
    a.add_argument("--text", action="store_true")
    args = ap.parse_args(argv)
    try:
        r = append(args.project, args.id, args.report, args.gate, text=args.text)
    except ReworkError as e:
        print(f"rework.py: {e}", file=sys.stderr)
        return e.code
    for ln in r.warnings:
        print(ln, file=sys.stderr)
    print(f"rework {args.id} {r.n} {r.rework_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

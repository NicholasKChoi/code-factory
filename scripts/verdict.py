#!/usr/bin/env python3
"""Parses the verdict block an agent's report ends with, plus its Required fixes and Spec gaps
sections, and checks the agent's cross-field rules. Read-only. Stdlib only.

Usage: verdict.py <agent> <report>

Agents and their verdict words (WORDS, case-sensitive):
  spec-gate        READY NEEDS_SPEC
  ticket           WRITTEN NEEDS_DESIGN
  implementer,docs needs_review bounced needs_spec blocked
  review           APPROVE REQUEST_CHANGES NEEDS_SPEC BLOCKER
  acceptance-test  PASS IMPL_DEFECT SPEC_GAP BLOCKER SKIPPED
  suite            PASS FAIL BLOCKER
  tech-lead        OPENED NEEDS_HUMAN_REVIEW NEEDS_SPEC NOT_LINEAR EMPTY
  babysitter       RERAN FIXED ESCALATE
  rebase           DONE ABORTED FAILED

Report grammar (any break is "unparsed"):
  Fences: a line whose text after up to three leading spaces starts with three or more backticks or
    tildes opens a fence; the next such line of the same character closes it (an unclosed fence runs
    to the end of the file). Fence lines and the lines between them are never a heading.
  Headings are column-0 lines outside fences: `## ` starts a section (`# ` also ends one).
  Block: exactly one `## Verdict` line. Every non-blank line after it is `<key>: <value>` (key
    [a-z][a-z-]*, one space after the colon, value stripped and non-empty); the first is
    `verdict: <WORD>` with WORD in WORDS[agent]. A key appears at most once, except the repeatable
    keys in REPEATABLE (`pr`, `fail`, `body`, `pushed`). Any key name is kept; values are checked only by RULES.
  Headless block: with no `## Verdict` heading, the last run of non-blank lines (trailing blank lines
    ignored) is taken as the block when none of its lines is fenced or inside a fence, its first line
    is `verdict: <WORD>` and the report passes every other rule here with that run as the block;
    otherwise the reason is `no ## Verdict heading`. "Before `## Verdict`" below then means before
    the block.
  Required fixes: at most one `## Required fixes`; when present it is the last `##` heading before
    `## Verdict`. Its body holds blank lines, `### <task id>` headings, and items. An item starts at
    `- [ ] ` or `- [x] ` and takes each following line indented by two or more spaces (and blank
    lines followed by one) as continuation. A fence indented two or more spaces is continuation,
    kept verbatim with the lines inside it; a fence at column 0 in the section is a stray line.
    A continuation line starting `criterion: ` (after its indent) must be `criterion: <n>: <text>`
    (n a positive integer) or `criterion: new: <text>`, text non-empty.
  Spec gaps: at most one `## Spec gaps`; its body, up to the next `##` heading, holds blank lines and
    `- ` items with continuation as above. A gap's tag is `owner` or `mechanical` when its last line
    ends with `[owner]` or `[mechanical]`, else none.
  Any other non-blank line in either section is a stray line.

Cross-field rules (RULES, checked after the parse; "fixes" = a Required fixes section with at least
one item, "gaps" = a Spec gaps section with at least one item):
  every agent: a Spec gaps section only with NEEDS_SPEC or SPEC_GAP.
  spec-gate: NEEDS_SPEC needs gaps and key `gaps` equal to `<n> owner=<k> mechanical=<m>` of the
    section.
  ticket: WRITTEN needs `ticket`, `risk` (low|standard|high), `questions` (non-negative integer).
  implementer, docs: needs_review needs `tip`; every other word needs `reason`.
  implementer only: a needs_review report's `## Mutation checks` section may hold a markdown table; the
    last cell of each data row (not the header, the `|---|` separator, or a row outside that section) is
    not empty and not `none` or `gap` (case-insensitive, trimmed, a trailing period ignored; `n/a` and
    text such as `gap: reason` pass). A section with no table is not checked. The reason names the row.
  review: APPROVE, REQUEST_CHANGES, NEEDS_SPEC need `tip`. REQUEST_CHANGES needs fixes and
    `text-only` (yes|no): yes = every not-done fix contains `(text)`, no = at least one not-done fix
    does not. `text-only` only with REQUEST_CHANGES. NEEDS_SPEC needs gaps.
  acceptance-test: PASS and IMPL_DEFECT need `tip`; IMPL_DEFECT needs fixes; SPEC_GAP needs gaps.
  suite: PASS and FAIL need `sha` and `environment`; `environment`, when present, is ok|mismatch.
    FAIL needs a `fail:`; PASS and BLOCKER have none. Each `fail:` is `<task id> <class>`, class
    stale-test|impl-defect|spec-gap|environmental, each task id in one `fail:` at most. The
    `### <task id>` groups of Required fixes are exactly the task ids of stale-test and impl-defect
    `fail:` lines; every fix sits under a group and no group is empty.
  tech-lead: OPENED needs a `pr:`. Each `pr:` (any word) is `<task id> <number> <sha> <new|update>`,
    number a positive integer, sha 7-40 lowercase hex. NEEDS_SPEC needs gaps. Each `body:` (any word)
    is `<number> rewritten`, `<number> saved`, or `<number> unsaved <next.py exit>`, its number that of
    an `update` `pr:` line; every `update` `pr:` line has one.
  babysitter: FIXED needs `head` (7-40 lowercase hex, the pushed SHA). RERAN needs
    `tally`; `tally`, when present, is a one-line JSON object of job name to non-negative integer.
    ESCALATE needs `scope` (scoped|unscoped) and `reason`. `scope` only with ESCALATE.
  rebase: each `pushed:` (any word) is `<branch> <sha>` (sha 7-40 lowercase hex), each branch once.
    ABORTED and FAILED need `at` (the branch it stopped at) and `reason`; DONE has neither.

Library: parse(path, agent) -> Verdict(word, keys, lists, fixes, gaps, pairs); raises Unparsed(reason)
on any break above (including a missing or unreadable file) and ValueError for an agent not in WORDS.
keys holds the non-repeatable keys (verdict included), lists each repeatable key's values in report
order (an absent key gives []), pairs every (key, value) after `verdict` in block order.
Fix(task, done, text, criteria): task is the nearest `### ` heading above it in the section or None,
text the item's lines verbatim joined with "\n", criteria [(n or None for new, stripped text)].
Gap(text, tag).

CLI stdout on success (exit 0): `verdict=<WORD>`, each block key after it in order as `<key>=<value>`
(a repeatable key once per value), then `section.fixes=<n>` and
`section.gaps=<n> owner=<k> mechanical=<m>`.
A headless block that parses also writes `verdict.py: warning: block has no ## Verdict heading` to
stderr. parse and parse_text print nothing.
Unparsed: exit 3, empty stdout, stderr `verdict.py: unparsed: <reason>`.
Wrong argument count or unknown agent: exit 2, usage line on stderr.
"""
import json
import re
import sys
from dataclasses import dataclass, field

WORDS = {
    "spec-gate": ("READY", "NEEDS_SPEC"),
    "ticket": ("WRITTEN", "NEEDS_DESIGN"),
    "implementer": ("needs_review", "bounced", "needs_spec", "blocked"),
    "docs": ("needs_review", "bounced", "needs_spec", "blocked"),
    "review": ("APPROVE", "REQUEST_CHANGES", "NEEDS_SPEC", "BLOCKER"),
    "acceptance-test": ("PASS", "IMPL_DEFECT", "SPEC_GAP", "BLOCKER", "SKIPPED"),
    "suite": ("PASS", "FAIL", "BLOCKER"),
    "tech-lead": ("OPENED", "NEEDS_HUMAN_REVIEW", "NEEDS_SPEC", "NOT_LINEAR", "EMPTY"),
    "babysitter": ("RERAN", "FIXED", "ESCALATE"),
    "rebase": ("DONE", "ABORTED", "FAILED"),
}
REPEATABLE = {"pr", "fail", "body", "pushed"}

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
KEY_LINE = re.compile(r"^([a-z][a-z-]*): (.*)$")
FIX_START = re.compile(r"^- \[([ x])\] ")
TABLE_CELL_SPLIT = re.compile(r"(?<!\\)\|")
SEPARATOR_CELL = re.compile(r"^:?-+:?$")
CRITERION = re.compile(r"^criterion: (?:([1-9][0-9]*)|new): (.*)$")
GROUP = re.compile(r"^### (\S+)\s*$")
FAIL_VALUE = re.compile(r"^(\S+) (stale-test|impl-defect|spec-gap|environmental)$")
PR_VALUE = re.compile(r"^(\S+) ([1-9][0-9]*) ([0-9a-f]{7,40}) (new|update)$")


class Unparsed(Exception):
    pass


@dataclass
class Fix:
    task: "str | None"
    done: bool
    text: str
    criteria: list = field(default_factory=list)


@dataclass
class Gap:
    text: str
    tag: "str | None"


@dataclass
class Verdict:
    word: str
    keys: dict
    lists: dict
    fixes: list
    gaps: list
    pairs: list = field(default_factory=list)
    has_gaps_section: bool = False
    groups: dict = field(default_factory=dict)
    mutation_rows: list = field(default_factory=list)
    headless: bool = False


def fence_map(lines):
    """For each line, whether it is a fence line or inside a fence."""
    out, open_char = [], None
    for line in lines:
        m = FENCE.match(line)
        if open_char is None:
            if m:
                open_char = m.group(1)[0]
                out.append(True)
            else:
                out.append(False)
        else:
            out.append(True)
            if m and m.group(1)[0] == open_char:
                open_char = None
    return out


def indent(line):
    return len(line) - len(line.lstrip(" "))


def parse_items(lines, fenced, section, allow_groups):
    """Splits a section body into items: (group, first line, [lines], [is continuation outside fence])."""
    items, group, cur, pending = [], None, None, []
    i = 0
    while i < len(lines):
        line, inf = lines[i], fenced[i]
        if inf:
            if FENCE.match(line) and indent(line) < 2:
                raise Unparsed(f"{section}: stray fence line at column {indent(line)}: {line.strip()}")
            if cur is None:
                raise Unparsed(f"{section}: fenced line outside an item")
            cur[2].extend(pending)
            cur[3].extend([False] * len(pending))
            pending = []
            cur[2].append(line)
            cur[3].append(False)
            i += 1
            continue
        if not line.strip():
            if cur is not None:
                pending.append(line)
            i += 1
            continue
        if cur is not None and indent(line) >= 2:
            cur[2].extend(pending)
            cur[3].extend([False] * len(pending))
            pending = []
            cur[2].append(line)
            cur[3].append(True)
            i += 1
            continue
        pending = []
        g = GROUP.match(line) if allow_groups else None
        if g:
            group, cur = g.group(1), None
            items.append(("group", group))
        elif allow_groups and FIX_START.match(line) or not allow_groups and line.startswith("- "):
            cur = [group, line, [line], [False]]
            items.append(("item", cur))
        else:
            raise Unparsed(f"{section}: stray line: {line.strip()}")
        i += 1
    return items


def parse_fixes(lines, fenced):
    fixes, groups = [], {}
    for kind, val in parse_items(lines, fenced, "Required fixes", True):
        if kind == "group":
            if val in groups:
                raise Unparsed(f"Required fixes: group ### {val} appears twice")
            groups[val] = 0
            continue
        group, first, body, cont = val
        criteria = []
        for line, c in zip(body, cont):
            text = line.strip()
            if c and text.startswith("criterion: "):
                m = CRITERION.match(text)
                if not m:
                    raise Unparsed(f"Required fixes: criterion line is not 'criterion: <n>|new: <text>': {text}")
                criteria.append((int(m.group(1)) if m.group(1) else None, m.group(2).strip()))
        if group is not None:
            groups[group] += 1
        fixes.append(Fix(group, FIX_START.match(first).group(1) == "x", "\n".join(body), criteria))
    return fixes, groups


def parse_gaps(lines, fenced):
    gaps = []
    for _, val in parse_items(lines, fenced, "Spec gaps", False):
        body = val[2]
        last = body[-1].rstrip()
        tag = "owner" if last.endswith("[owner]") else "mechanical" if last.endswith("[mechanical]") else None
        gaps.append(Gap("\n".join(body), tag))
    return gaps


def gaps_summary(gaps):
    owner = sum(g.tag == "owner" for g in gaps)
    mech = sum(g.tag == "mechanical" for g in gaps)
    return f"{len(gaps)} owner={owner} mechanical={mech}"


def table_cells(line):
    inner = line.strip()[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    return [c.strip() for c in TABLE_CELL_SPLIT.split(inner)]


def parse_mutation_rows(lines, fenced):
    """[(row text, last cell)] of every data row of the markdown tables in a section body."""
    rows = [table_cells(l) if not f and l.strip().startswith("|") else None for l, f in zip(lines, fenced)]
    separators = [r is not None and all(SEPARATOR_CELL.match(c) for c in r) for r in rows]
    return [(lines[i].strip(), r[-1]) for i, r in enumerate(rows)
            if r is not None and not separators[i] and not (i + 1 < len(rows) and separators[i + 1])]


def parse_text(text, agent):
    if agent not in WORDS:
        raise ValueError(f"unknown agent: {agent}")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    fenced = fence_map(lines)
    heads = [(i, l.rstrip()) for i, l in enumerate(lines)
             if not fenced[i] and (l.startswith("## ") or l.startswith("# ") or l.rstrip() in ("#", "##"))]
    verdicts = [i for i, h in heads if h == "## Verdict"]
    if len(verdicts) > 1:
        raise Unparsed("more than one ## Verdict heading")
    if verdicts:
        return parse_block(lines, fenced, heads, verdicts[0], verdicts[0] + 1, agent)

    end = len(lines)
    while end and not lines[end - 1].strip():
        end -= 1
    start = end
    while start and lines[start - 1].strip():
        start -= 1
    if not any(fenced[start:end]):
        try:
            v = parse_block(lines, fenced, heads, start, start, agent)
            v.headless = True
            return v
        except Unparsed:
            pass
    # Callers route on this reason, so a broken headless block must not report its own.
    raise Unparsed("no ## Verdict heading")


def parse_block(lines, fenced, heads, vi, first, agent):
    """Parses the block from line `first`; the sections before it end at line `vi`."""
    keys, lists, pairs, word = {}, {k: [] for k in REPEATABLE}, [], None
    for line in lines[first:]:
        if not line.strip():
            continue
        m = KEY_LINE.match(line)
        if not m or not m.group(2).strip():
            raise Unparsed(f"block: line is not '<key>: <value>': {line.strip()}")
        key, value = m.group(1), m.group(2).strip()
        if word is None:
            if key != "verdict":
                raise Unparsed("block: first line is not 'verdict: <WORD>'")
            if value not in WORDS[agent]:
                raise Unparsed(f"block: verdict word {value!r} is not one of {agent}'s words")
            word = value
            keys["verdict"] = value
            continue
        if key in REPEATABLE:
            lists[key].append(value)
        elif key in keys:
            raise Unparsed(f"block: key {key!r} appears more than once")
        else:
            keys[key] = value
        pairs.append((key, value))
    if word is None:
        raise Unparsed("block: no 'verdict: <WORD>' line")

    before = [(i, h) for i, h in heads if i < vi]
    sections = {}
    for n, (i, h) in enumerate(before):
        if h in ("## Required fixes", "## Spec gaps"):
            if h in sections:
                raise Unparsed(f"more than one {h} section")
            end = before[n + 1][0] if n + 1 < len(before) else vi
            sections[h] = (i + 1, end)
    fixes, gaps = [], []
    if "## Required fixes" in sections:
        start, end = sections["## Required fixes"]
        if before[-1][1] != "## Required fixes":
            raise Unparsed("## Required fixes is not the last ## section before ## Verdict")
        fixes, groups = parse_fixes(lines[start:end], fenced[start:end])
    else:
        groups = {}
    if "## Spec gaps" in sections:
        start, end = sections["## Spec gaps"]
        gaps = parse_gaps(lines[start:end], fenced[start:end])

    mutation_rows = []
    for n, (i, h) in enumerate(before):
        if h == "## Mutation checks":
            end = before[n + 1][0] if n + 1 < len(before) else vi
            mutation_rows += parse_mutation_rows(lines[i + 1:end], fenced[i + 1:end])

    v = Verdict(word, keys, lists, fixes, gaps, pairs, "## Spec gaps" in sections, groups, mutation_rows)
    check_rules(v, agent)
    return v


def parse(path, agent):
    if agent not in WORDS:
        raise ValueError(f"unknown agent: {agent}")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Unparsed(f"cannot read report: {e}")
    return parse_text(text, agent)


# ---- cross-field rules ----

def need(cond, rule):
    if not cond:
        raise Unparsed(rule)


def require_keys(v, agent, words, names):
    if v.word in words:
        for k in names:
            need(k in v.keys, f"{agent}: {v.word} requires key {k}")


def rule_spec_gate(v):
    if v.word == "NEEDS_SPEC":
        need(v.gaps, "spec-gate: NEEDS_SPEC requires a ## Spec gaps item")
        need("gaps" in v.keys, "spec-gate: NEEDS_SPEC requires key gaps")
        need(v.keys["gaps"] == gaps_summary(v.gaps),
             f"spec-gate: key gaps {v.keys['gaps']!r} disagrees with the section ({gaps_summary(v.gaps)})")


def rule_ticket(v):
    require_keys(v, "ticket", ("WRITTEN",), ("ticket", "risk", "questions"))
    if v.word == "WRITTEN":
        need(v.keys["risk"] in ("low", "standard", "high"), "ticket: risk is not low, standard or high")
        need(re.fullmatch(r"[0-9]+", v.keys["questions"]), "ticket: questions is not a non-negative integer")


def rule_implementer(v, agent="implementer"):
    if v.word == "needs_review":
        need("tip" in v.keys, f"{agent}: needs_review requires key tip")
        if agent == "implementer":
            for row, cell in v.mutation_rows:
                need(cell.rstrip(".").lower() not in ("", "none", "gap"),
                     f"{agent}: Mutation checks row has an empty, none, or gap failing-line cell: {row}")
    else:
        need("reason" in v.keys, f"{agent}: {v.word} requires key reason")


def rule_review(v):
    require_keys(v, "review", ("APPROVE", "REQUEST_CHANGES", "NEEDS_SPEC"), ("tip",))
    if v.word != "REQUEST_CHANGES":
        need("text-only" not in v.keys, "review: text-only appears only with REQUEST_CHANGES")
    else:
        need(v.fixes, "review: REQUEST_CHANGES requires a ## Required fixes item")
        need("text-only" in v.keys, "review: REQUEST_CHANGES requires key text-only")
        t = v.keys["text-only"]
        need(t in ("yes", "no"), "review: text-only is not yes or no")
        open_fixes = [f for f in v.fixes if not f.done]
        if t == "yes":
            need(all("(text)" in f.text for f in open_fixes),
                 "review: text-only yes but a not-done fix lacks (text)")
        else:
            need(any("(text)" not in f.text for f in open_fixes),
                 "review: text-only no but every not-done fix is (text)")
    if v.word == "NEEDS_SPEC":
        need(v.gaps, "review: NEEDS_SPEC requires a ## Spec gaps item")


def rule_acceptance(v):
    require_keys(v, "acceptance-test", ("PASS", "IMPL_DEFECT"), ("tip",))
    if v.word == "IMPL_DEFECT":
        need(v.fixes, "acceptance-test: IMPL_DEFECT requires a ## Required fixes item")
    if v.word == "SPEC_GAP":
        need(v.gaps, "acceptance-test: SPEC_GAP requires a ## Spec gaps item")


def rule_suite(v):
    require_keys(v, "suite", ("PASS", "FAIL"), ("sha", "environment"))
    if "environment" in v.keys:
        need(v.keys["environment"] in ("ok", "mismatch"), "suite: environment is not ok or mismatch")
    fails = v.lists["fail"]
    if v.word == "FAIL":
        need(fails, "suite: FAIL requires a fail: line")
    else:
        need(not fails, f"suite: {v.word} has no fail: lines")
    seen, fixable = set(), set()
    for value in fails:
        m = FAIL_VALUE.match(value)
        need(m, f"suite: fail value is not '<task id> <stale-test|impl-defect|spec-gap|environmental>': {value}")
        need(m.group(1) not in seen, f"suite: task {m.group(1)} appears in more than one fail: line")
        seen.add(m.group(1))
        if m.group(2) in ("stale-test", "impl-defect"):
            fixable.add(m.group(1))
    need(all(f.task is not None for f in v.fixes), "suite: a Required fixes item sits under no ### group")
    need(all(n > 0 for n in v.groups.values()), "suite: a ### group in Required fixes has no item")
    need(set(v.groups) == fixable,
         f"suite: ### groups {sorted(v.groups)} differ from stale-test/impl-defect fail: tasks {sorted(fixable)}")


BODY_VALUE = re.compile(r"^([1-9][0-9]*) (rewritten|saved|unsaved [0-9]+)$")


def rule_tech_lead(v):
    updates = [m.group(2) for m in map(PR_VALUE.match, v.lists["pr"]) if m and m.group(4) == "update"]
    bodies = []
    for value in v.lists["body"]:
        m = BODY_VALUE.match(value)
        need(m, f"tech-lead: body value is not '<number> rewritten|saved|unsaved <exit>': {value}")
        bodies.append(m.group(1))
    if v.word == "OPENED":
        need(v.lists["pr"], "tech-lead: OPENED requires a pr: line")
    for value in v.lists["pr"]:
        need(PR_VALUE.match(value), f"tech-lead: pr value is not '<task id> <number> <sha> <new|update>': {value}")
    need(sorted(bodies) == sorted(updates),
         f"tech-lead: body lines {sorted(bodies)} differ from update pr lines {sorted(updates)}")
    if v.word == "NEEDS_SPEC":
        need(v.gaps, "tech-lead: NEEDS_SPEC requires a ## Spec gaps item")


def rule_babysitter(v):
    require_keys(v, "babysitter", ("FIXED",), ("head",))
    require_keys(v, "babysitter", ("RERAN",), ("tally",))
    require_keys(v, "babysitter", ("ESCALATE",), ("scope", "reason"))
    if "head" in v.keys:
        need(re.fullmatch(r"[0-9a-f]{7,40}", v.keys["head"]), "babysitter: head is not 7-40 lowercase hex")
    if "tally" in v.keys:
        try:
            t = json.loads(v.keys["tally"])
        except ValueError:
            t = None
        need(isinstance(t, dict) and all(isinstance(k, str) and type(n) is int and n >= 0 for k, n in t.items()),
             "babysitter: tally is not a JSON object of job name to non-negative integer")
    need(v.word == "ESCALATE" or "scope" not in v.keys, "babysitter: scope appears only with ESCALATE")
    if "scope" in v.keys:
        need(v.keys["scope"] in ("scoped", "unscoped"), "babysitter: scope is not scoped or unscoped")


def rule_rebase(v):
    require_keys(v, "rebase", ("ABORTED", "FAILED"), ("at", "reason"))
    need(v.word != "DONE" or not {"at", "reason"} & set(v.keys), "rebase: DONE takes no at or reason")
    branches = []
    for value in v.lists["pushed"]:
        m = re.fullmatch(r"(\S+) ([0-9a-f]{7,40})", value)
        need(m, "rebase: pushed is not <branch> <sha>: %r" % value)
        branches.append(m.group(1))
    need(len(branches) == len(set(branches)), "rebase: a branch has more than one pushed line")


RULES = {
    "spec-gate": rule_spec_gate,
    "ticket": rule_ticket,
    "implementer": rule_implementer,
    "docs": lambda v: rule_implementer(v, "docs"),
    "review": rule_review,
    "acceptance-test": rule_acceptance,
    "suite": rule_suite,
    "tech-lead": rule_tech_lead,
    "babysitter": rule_babysitter,
    "rebase": rule_rebase,
}


def check_rules(v, agent):
    need(not v.has_gaps_section or v.word in ("NEEDS_SPEC", "SPEC_GAP"),
         f"{agent}: a ## Spec gaps section appears only with NEEDS_SPEC or SPEC_GAP")
    RULES[agent](v)


def main(argv):
    usage = "usage: verdict.py <agent> <report>  (agents: " + " ".join(WORDS) + ")"
    if len(argv) != 2 or argv[0] not in WORDS:
        print(usage, file=sys.stderr)
        return 2
    try:
        v = parse(argv[1], argv[0])
    except Unparsed as e:
        print(f"verdict.py: unparsed: {e}", file=sys.stderr)
        return 3
    if v.headless:
        print("verdict.py: warning: block has no ## Verdict heading", file=sys.stderr)
    out = [f"verdict={v.word}"] + [f"{k}={val}" for k, val in v.pairs]
    out += [f"section.fixes={len(v.fixes)}", f"section.gaps={gaps_summary(v.gaps)}"]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

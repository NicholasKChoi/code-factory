#!/usr/bin/env python3
"""Checks code-factory tickets against templates/ticket.md. Read-only.

Usage: ticket-lint.py [--graph <TASK-GRAPH.md>] [--invariants <INVARIANTS.md>]
                      <ticket.md | tickets-dir>...

Prints `file:line: rule: message` per problem and exits 1 when any error is found (warnings alone
exit 0). With --graph, Risk must match the ticket's graph row, and when a directory is given,
tickets whose row is integrated, superseded, or discarded (or has no row) are skipped, and
Milestone must match the row (a Feature, or a Chore in a milestone, must cover a criterion there).
With INVARIANTS.md (--invariants, else the one in the state dir above the ticket's
projects/<slug>/tickets/, else none and the check is skipped), `Invariants: none` is an error when a
backticked path in Scope, before `**Out of scope:**`, matches the `Paths:` globs of an entry.
templates/ticket.md itself (title `# <ID>:`) gets the structure checks only, not the value checks,
so it lints clean.
"""
import os
import re
import sys

FIELDS = ["Type", "Component", "Milestone", "Priority", "Risk", "Invariants",
          "Unverified assumptions", "LOC estimate", "Depends on", "On merge", "Source"]
SECTIONS = ["Context", "Scope", "Diagrams", "Acceptance criteria", "Open questions"]
GATES = {"review", "acceptance-test", "suite", "tech-lead", "babysit", "owner", "rebase"}
DONE = {"integrated", "superseded", "discarded"}
TYPES = {"Feature", "Bug", "Chore", "Docs"}
LEGACY_TYPES = {"Task", "Sub-task"}
LEGACY_MILESTONE = "Milestone / criteria"

FIELD_RE = re.compile(r"^- \*\*(.+?)\*\*:\s*(.*)$")
REWORK_RE = re.compile(r"^## Rework (\d+) - (\d{4}-\d{2}-\d{2}) \(([^,()]+)(, text)?\)$")
RESPEC_RE = re.compile(r"^## Re-spec (\d+) - (\d{4}-\d{2}-\d{2})$")
TAG_RE = re.compile(r"\((rework|respec) (\d+)\)")


class Report:
    def __init__(self):
        self.errors = 0

    def __call__(self, path, line, rule, msg, warn=False):
        if not warn:
            self.errors += 1
        print(f"{path}:{line}: {'warning: ' if warn else ''}{rule}: {msg}")


def ticket_id(path):
    return "-".join(os.path.basename(path).split("-")[:2]).removesuffix(".md")


def read_graph(path):
    rows, cols = {}, None
    for line in open(path):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            cols = cells
        elif not set(cells[0]) <= set("-: "):
            rows[cells[0]] = dict(zip(cols, cells))
    return rows


def glob_regex(glob):
    """`**` crosses `/`; `*` and `?` do not; everything else is literal."""
    out, i = [], 0
    while i < len(glob):
        if glob.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        c = glob[i]
        out.append("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c))
        i += 1
    return re.compile("".join(out))


def blank_comments(text):
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", "", m.group(0)), text, flags=re.S)


def read_invariants(path):
    """[(title, [glob regex])] for each entry that has a Paths: line."""
    entries = []
    for block in re.split(r"(?m)^## ", blank_comments(open(path).read()))[1:]:
        title, _, body = block.partition("\n")
        m = re.search(r"(?m)^Paths:\s*(.*)$", body)
        if m:
            globs = [g.strip() for g in m.group(1).split(",") if g.strip()]
            entries.append((title.strip(), [glob_regex(g) for g in globs]))
    return entries


def scope_paths(lines):
    start = next((i for i, l in enumerate(lines) if l.strip() == "## Scope"), None)
    if start is None:
        return []
    body = []
    for l in lines[start + 1:]:
        if l.startswith("## "):
            break
        body.append(l)
    text = "\n".join(body).split("**Out of scope:**")[0]
    paths = []
    for tok in re.findall(r"`([^`\n]+)`", text):
        tok = re.sub(r":[\w.-]+$", "", tok)
        if " " not in tok and ("/" in tok or re.search(r"\.\w+$", tok)):
            paths.append(tok)
    return paths


def find_invariants(path, explicit):
    if explicit:
        return explicit
    state = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path)))))
    found = os.path.join(state, "INVARIANTS.md")
    return found if os.path.isfile(found) else None


def lint(path, rep, graph, invariants=None):
    raw = open(path).read()
    # Blank out HTML comments (template guidance), keeping line numbers.
    raw = re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", "", m.group(0)), raw, flags=re.S)
    lines = raw.split("\n")
    template = lines[0].startswith("# <ID>")
    h2 =[(i, l) for i, l in enumerate(lines, 1) if l.startswith("## ")]
    first_h2 = h2[0][0] if h2 else len(lines) + 1

    # Header fields; an indented line continues the field above it.
    fields, order = {}, []
    for i, l in enumerate(lines[:first_h2 - 1], 1):
        m = FIELD_RE.match(l)
        if m:
            name = m.group(1)
            fields[name] = (i, m.group(2))
            order.append(name)
        elif l.startswith("  ") and order:
            n = order[-1]
            fields[n] = (fields[n][0], fields[n][1] + " " + l.strip())
    # Drop HTML comments (the template's guidance) from field values.
    fields = {n: (i, re.sub(r"<!--.*?(-->|$)", "", v).strip()) for n, (i, v) in fields.items()}
    legacy = LEGACY_MILESTONE in fields and "Milestone" not in fields
    if legacy:
        rep(path, fields[LEGACY_MILESTONE][0], "milestone", f"legacy **{LEGACY_MILESTONE}**; "
            "write **Milestone**: <id or none>; the criteria go in the graph row", warn=True)
    for name in FIELDS:
        if name not in fields and not (legacy and name == "Milestone"):
            rep(path, 1, "field", f"missing **{name}**")
    known = [n for n in order if n in FIELDS]
    if known != [n for n in FIELDS if n in known]:
        rep(path, 1, "field-order", "header fields are out of template order", warn=True)
    for name in order:
        if name not in FIELDS and name != LEGACY_MILESTONE:
            rep(path, fields[name][0], "field", f"unknown header field **{name}**", warn=True)
        elif TAG_RE.search(fields[name][1]):
            rep(path, fields[name][0], "tag", f"(rework|respec N) tag on header field {name}; "
                "tags go on criteria only")
    if "Risk" in fields and not template:
        i, v = fields["Risk"]
        if v not in ("low", "standard", "high"):
            rep(path, i, "risk", f"Risk is {v!r}; must be exactly low, standard, or high")
        row = (graph or {}).get(ticket_id(path))
        if row and row.get("risk") and row["risk"] != v:
            rep(path, i, "risk", f"Risk {v!r} disagrees with the graph row ({row['risk']!r})")
    typ = fields.get("Type", (1, ""))[1]
    if "Type" in fields and not template:
        i = fields["Type"][0]
        if typ in LEGACY_TYPES:
            rep(path, i, "type", f"legacy Type {typ!r}; use Feature, Bug, Chore, or Docs", warn=True)
        elif typ not in TYPES:
            rep(path, i, "type", f"Type is {typ!r}; must be exactly Feature, Bug, Chore, or Docs")
    if "Milestone" in fields and not template:
        i, v = fields["Milestone"]
        if not v or re.search(r"[\s,/]", v):
            rep(path, i, "milestone", f"Milestone is {v!r}; write one milestone id or `none`")
        elif typ == "Feature" and v == "none":
            rep(path, i, "milestone", "a Feature names its milestone; bugs and chores are standalone tickets")
        elif typ == "Bug" and v != "none":
            rep(path, i, "milestone", "a Bug is a standalone ticket; write `none`")
        row = (graph or {}).get(ticket_id(path))
        if row and row.get("milestone") and row["milestone"] != v:
            rep(path, i, "milestone", f"Milestone {v!r} disagrees with the graph row "
                f"({row['milestone']!r})")
        elif row and v != "none" and row.get("criteria", "none") in ("", "none"):
            rep(path, i, "milestone", f"the graph row covers no criterion of {v}; a ticket in a "
                "milestone covers one, otherwise it is a standalone ticket (`none`)")
    if fields.get("Invariants", (0, ""))[1] == "none" and not template:
        source = find_invariants(path, invariants)
        entries = read_invariants(source) if source else []
        for sp in scope_paths(lines):
            hit = next((t for t, gs in entries if any(g.fullmatch(sp) for g in gs)), None)
            if hit:
                rep(path, fields["Invariants"][0], "invariants",
                    f"Invariants is `none` but Scope names `{sp}`, guarded by {hit!r}; list it")
                break
    if "On merge" in fields:
        i, v = fields["On merge"]
        if not v:
            rep(path, i, "on-merge", "On merge is empty; write `none`")
        elif v != "none" and re.match(r"(?i)none\b", v):
            rep(path, i, "on-merge", "On merge is `none` followed by prose; write exactly `none`, "
                "or list the updates as `; `-separated items")

    # Core sections once each, in order; after them only history sections.
    names = [l[3:].strip() for _, l in h2]
    for s in SECTIONS:
        n = names.count(s)
        if n != 1:
            rep(path, 1, "section", f"## {s} appears {n} times; must appear once")
    core = [(i, l[3:].strip()) for i, l in h2 if l[3:].strip() in SECTIONS]
    seen = [n for _, n in core]
    if seen != [s for s in SECTIONS if s in seen]:
        rep(path, core[0][0] if core else 1, "section-order", "core sections out of template order")
    oq_line = next((i for i, n in core if n == "Open questions"), None)

    counts = {"rework": 0, "respec": 0}
    last_date = None
    for idx, (i, l) in enumerate(h2):
        if l[3:].strip() in SECTIONS:
            continue
        end = h2[idx + 1][0] - 1 if idx + 1 < len(h2) else len(lines)
        body = lines[i:end]
        rw, rs = REWORK_RE.match(l), RESPEC_RE.match(l)
        if oq_line is None or i < oq_line or not (rw or rs):
            rep(path, i, "section", f"{l!r} is not a template section; history sections are "
                "`## Rework N - <date> (<gate>)` or `## Re-spec N - <date>`, after Open questions")
            continue
        kind = "rework" if rw else "respec"
        m = rw or rs
        counts[kind] += 1
        if int(m.group(1)) != counts[kind]:
            rep(path, i, "numbering", f"{kind} section numbered {m.group(1)}, expected "
                f"{counts[kind]} (sections run 1, 2, 3 oldest first)")
        if last_date and m.group(2) < last_date:
            rep(path, i, "order", "history date goes backwards; append sections oldest first")
        last_date = m.group(2)
        if rw:
            if rw.group(3) not in GATES:
                rep(path, i, "gate", f"Rework gate {rw.group(3)!r} is not one of "
                    + ", ".join(sorted(GATES)))
            if not any(re.match(r"\s*- \[[ xX]\]", b) for b in body):
                rep(path, i, "rework", "Rework section has no Required-fixes checklist")
        else:
            bullets = sum(1 for b in body if b.startswith("- "))
            if bullets > 3:
                rep(path, i, "respec", f"Re-spec section has {bullets} bullets; at most 3")

    # Tags point at existing sections.
    hist = [i for i, l in h2 if REWORK_RE.match(l) or RESPEC_RE.match(l)]
    hist_start = min(hist) if hist else len(lines) + 1
    for i, l in enumerate(lines[:hist_start - 1], 1):
        for kind, n in TAG_RE.findall(l):
            if not 1 <= int(n) <= counts[kind]:
                rep(path, i, "tag", f"({kind} {n}) has no matching section "
                    f"({counts[kind]} {kind} section(s))")

    # Open questions: none, or owner/designer bullets; never answers.
    if oq_line:
        nxt = [i for i, _ in h2 if i > oq_line]
        stop = nxt[0] - 1 if nxt else len(lines)
        body = [(j, b) for j, b in enumerate(lines[oq_line:stop], oq_line + 1)
                if b.strip() and not b.lstrip().startswith("<!--")]
        text = " ".join(b.strip() for _, b in body)
        if not body:
            rep(path, oq_line, "open-questions", "Open questions is empty; write `none`")
        elif text != "none":
            for j, b in body:
                if b.startswith("- ") and not re.match(r"- \*{0,2}(owner|designer)\*{0,2}:", b):
                    rep(path, j, "open-questions", "question bullet must start with "
                        "`owner:` or `designer:`")
            if re.search(r"(?i)\b(resolved|answered|decided)\b", text):
                rep(path, oq_line, "open-questions", "an answer is recorded in Open questions; "
                    "fold it into Scope and Acceptance criteria and delete the question")


def main(argv):
    graph, invariants, paths = None, None, []
    it = iter(argv)
    for a in it:
        if a == "--graph":
            graph = read_graph(next(it))
        elif a == "--invariants":
            invariants = next(it)
        elif a in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        else:
            paths.append(a)
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    rep = Report()
    for p in paths:
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if not f.endswith(".md"):
                    continue
                if graph is not None:
                    row = graph.get(ticket_id(f))
                    if row is None or row.get("status") in DONE:
                        continue
                lint(os.path.join(p, f), rep, graph, invariants)
        else:
            lint(p, rep, graph, invariants)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Reads, checks, and fills in a milestone's plan: the outlines the planner agent writes and the tickets
made from them. Stdlib only.

Usage: planfile.py check <PROJECT_DIR> <milestone>

The plan is the newest plans/<milestone>-<YYYYMMDD>.md, in the form agents/planner.md gives. The
`## Outlines` table has one row per ticket to write; `dependsOn` holds outline keys or ticket ids.
check prints one `problem: <text>` line for each of these, then one `question: <text>` line for each thing
only the owner can settle, then `outlines: <n>`:
  problem   no plan or no outline; a key that is missing, repeated, or not letters and digits; no title; a
            risk outside low, standard, high; no criterion, or one the milestone does not have; a dependsOn
            that names nothing, or a loop; a `code` criterion no outline covers and no question names
  question  a row under `## Design questions`, a line under `## Spec gaps` other than `None`, a
            `blocked-on:` in an outline's notes
Exit 0 with no problem line, 3 with one, 1 with the reason on stderr for a malformed table, 2 usage.

Importable, for run-pass.py, start-pass.py, and design-ahead.py:
  find(project, mid) -> path or None; new_path(project, mid) -> today's path
  outlines(project, mid) -> [dict]: the row's cells, plus keys, deps, criteria (lists of ids)
  problems(project, mid), questions(project, mid) -> [str]
  tickets(project, mid) -> {outline key: ticket id}, the plan's `## Tickets` table; add_ticket writes a row
  cover(project, mid, criteria, ticket): adds the ticket to `covered by` of those rows in MILESTONES.md
  retire(project, mid) -> [item text]: takes the backlog items the milestone decided to `take` or `drop`
      (design/<mid>-backlog.md) out of BACKLOG.md
  recorded(project) -> (milestone, step) of design-ahead.json, or (None, None)
  step(project, mid) -> `2 plan` or `3 tickets`, what /code-factory:design has planned next for mid
      (design-ahead.json); ValueError, in words for the owner, when it is not time for either: no approved
      design or no design file, a checked plan that waits for the owner, or unfinished tickets of another milestone
  answers(project, mid) -> {ticket id: text}: the `## <ticket id>` sections of design/<mid>-answers.md, the
      owner's answers to its open questions; applied(project, mid, id) renames one to `## <id> (applied)`
They raise ValueError where the command exits 1.
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import backlog  # noqa: E402
import brief  # noqa: E402
import mdtable  # noqa: E402
import newticket  # noqa: E402
import state  # noqa: E402

USAGE = "usage: planfile.py check <PROJECT_DIR> <milestone>"
RISKS = ("low", "standard", "high")
KEY = re.compile(r"[A-Za-z][A-Za-z0-9]*")
TICKET = re.compile(r"[A-Za-z][A-Za-z0-9]*-\d+")
NOTHING = re.compile(r"[\W_]*(none|n/a)?[\W_]*", re.I)
PLAN, TICKETS = "2 plan", "3 tickets"


def find(project, mid):
    folder = os.path.join(project, "plans")
    names = [n for n in (os.listdir(folder) if os.path.isdir(folder) else [])
             if re.fullmatch(re.escape(mid) + r"-\d{8}\.md", n)]
    return os.path.join(folder, max(names)) if names else None


def new_path(project, mid):
    return os.path.join(project, "plans", "%s-%s.md" % (mid, datetime.date.today().strftime("%Y%m%d")))


def _text(project, mid):
    path = find(project, mid)
    return re.sub(r"(?s)<!--.*?-->", "", brief.read(path)) if path else ""


def _ids(cell):
    return [x for x in re.split(r"[\s,;]+", cell.replace("`", "")) if not NOTHING.fullmatch(x)]


def outlines(project, mid):
    rows = mdtable.rows(brief.section(_text(project, mid), "Outlines"), {"key", "title", "criteria", "dependsOn", "risk"},
                        first=True, where="plan, Outlines: ")
    for r in rows:
        r["deps"] = _ids(r["dependsOn"])
        r["ids"] = re.findall(r"M\d+\.\w+", r["criteria"])
    return rows


def _entries(body):
    """The table rows and text lines of a section that say something."""
    out = [" | ".join(c for c in cells if c) for _, rows in mdtable.tables(body) for _, cells in rows
           if not all(NOTHING.fullmatch(c) for c in cells[1:] or cells)]
    return out + [x.strip().lstrip("-* ") for x in body.splitlines()
                  if not x.startswith("|") and not NOTHING.fullmatch(x)]


def questions(project, mid):
    text = _text(project, mid)
    out = ["design: " + e for e in _entries(brief.section(text, "Design questions"))]
    out += ["spec gap: " + e for e in _entries(brief.section(text, "Spec gaps"))]
    for r in outlines(project, mid):
        m = re.search(r"blocked-on: *(.+)", r.get("notes", ""))
        out += ["outline %s waits for: %s" % (r["key"], m.group(1))] if m else []
    return out


def _loop(rows):
    left = {r["key"]: {d for d in r["deps"]} for r in rows}
    while True:
        free = [k for k, deps in left.items() if not deps & set(left)]
        if not free:
            return sorted(left)
        for k in free:
            del left[k]


def problems(project, mid):
    if not find(project, mid):
        return ["no plan in plans/ for %s" % mid]
    rows, out = outlines(project, mid), []
    if not rows:
        return ["the plan has no outline"]
    criteria = {r["id"]: r.get("kind") for m in brief.milestones(project) if m.id == mid for r in m.rows}
    keys = [r["key"] for r in rows]
    archive = mdtable.rows(brief.read(os.path.join(project, "ARCHIVE.md")), {"id"}, where="ARCHIVE.md")
    known = set(keys) | {r["id"] for r in state.graph(project)[1] + archive}
    for n, r in enumerate(rows, 1):
        say = "outline %s: " % (r["key"] or "in row %d" % n)
        if not KEY.fullmatch(r["key"]):
            out.append(say + "its key is not a letter, then letters or digits")
        elif keys.count(r["key"]) > 1:
            out.append(say + "its key is used twice")
        if not r["title"]:
            out.append(say + "no title")
        if r["risk"] not in RISKS:
            out.append(say + "risk %r is not low, standard, or high" % r["risk"])
        if not r["ids"]:
            out.append(say + "names no criterion")
        out += [say + "%s has no criterion %s" % (mid, c) for c in r["ids"] if c not in criteria]
        out += [say + "dependsOn %s is no outline or ticket" % d for d in r["deps"] if d not in known]
    loop = _loop(rows)
    if loop:
        out.append("dependsOn goes in a loop: " + ", ".join(loop))
    covered = {c for r in rows for c in r["ids"]}
    asked = " ".join(questions(project, mid))
    out += ["criterion %s is covered by no outline" % c for c, kind in criteria.items()
            if kind == "code" and c not in covered and not re.search(re.escape(c) + r"\b", asked)]
    return out


def tickets(project, mid):
    return {r["key"]: r["id"] for r in mdtable.rows(brief.section(_text(project, mid), "Tickets"), {"key", "id"},
                                                    where="plan, Tickets: ")}


def _write(path, text):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def add_ticket(project, mid, key, rid):
    path = find(project, mid)
    text = brief.read(path).rstrip("\n") + "\n"
    if not re.search(r"(?m)^## Tickets[ \t]*$", text):
        text += "\n## Tickets\n\n| key | id |\n|---|---|\n"
    row = "| %s | %s |\n" % (key, rid)
    # The table goes on from its last row, wherever the section stands.
    head, body = re.split(r"(?m)^## Tickets[ \t]*\n", text, maxsplit=1)
    end = [m.end() for m in re.finditer(r"(?m)^\|.*\n", body.split("\n## ")[0] + "\n")][-1]
    _write(path, head + "## Tickets\n" + body[:end] + row + body[end:])


def cover(project, mid, criteria, rid):
    path = os.path.join(project, "MILESTONES.md")
    lines, inside, column = brief.read(path).split("\n"), False, None
    for n, line in enumerate(lines):
        if line.startswith("## "):
            inside, column = line.startswith("## %s:" % mid), None
        cells = mdtable.split_row(line) if inside and line.startswith("|") else []
        if "covered by" in cells and "id" in cells:
            column = cells.index("id"), cells.index("covered by")
        elif column and len(cells) > max(column) and cells[column[0]] in criteria:
            at = column[1] + 1
            raw = re.split(r"(?<!\\)\|", line)
            have = _ids(raw[at])
            if rid not in have:
                raw[at] = " %s " % ", ".join(have + [rid])
                lines[n] = "|".join(raw)
    _write(path, "\n".join(lines))


def retire(project, mid):
    factory, decided = brief.factory_of(project), brief.decisions(project, mid)
    text_at = dict(backlog.blocks(factory))
    gone = [text_at[i.line] for i in brief.items(project)
            if brief.needs_decision(i) and decided.get(i.key, {}).get("decision") in ("take", "drop")]
    return [t for t in gone if newticket.replace(factory, t)]


def recorded(project):
    """(milestone, step) of design-ahead.json, else (None, None)."""
    try:
        rec = json.loads(brief.read(os.path.join(project, "design-ahead.json")) or "{}")
    except ValueError:
        raise ValueError("design-ahead.json is not JSON")
    return rec.get("id"), rec.get("step")


def step(project, mid):
    rid, at = recorded(project)
    if rid != mid or at not in (PLAN, TICKETS):
        raise ValueError("%s has no approved design waiting to be planned; /code-factory:design sets one up" % mid)
    if at == TICKETS:
        return at
    if not os.path.isfile(os.path.join(project, "design", "%s.md" % mid)):
        raise ValueError("design/%s.md is missing" % mid)
    try:
        good = not problems(project, mid)
    except mdtable.TableError:
        good = False
    if good:
        raise ValueError("the plan waits for the owner's approval: %s" % find(project, mid))
    busy = ["%s (%s)" % (r["id"], r.get("status")) for r in state.graph(project)[1]
            if r.get("milestone") not in (mid, "none", "") and r.get("status") not in backlog.RETIRED]
    if busy:
        raise ValueError("planning waits until the milestone before it is finished; still open: " + ", ".join(busy))
    return at


def _answers_path(project, mid):
    return os.path.join(project, "design", "%s-answers.md" % mid)


def answers(project, mid):
    found = re.findall(r"(?ms)^## (%s)[ \t]*\n(.*?)(?=^## |\Z)" % TICKET.pattern,
                       brief.read(_answers_path(project, mid)))
    return {rid: body.strip() for rid, body in found if body.strip()}


def applied(project, mid, rid):
    path = _answers_path(project, mid)
    _write(path, re.sub(r"(?m)^## %s[ \t]*$" % re.escape(rid), "## %s (applied)" % rid, brief.read(path)))
    return path


def main(argv):
    if len(argv) != 3 or argv[0] != "check" or not os.path.isdir(argv[1]):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        wrong = problems(*argv[1:])
        lines = ["problem: " + p for p in wrong] + ["question: " + q for q in questions(*argv[1:])]
        lines.append("outlines: %d" % len(outlines(*argv[1:])))
    except (ValueError, OSError) as e:
        print("planfile.py: %s" % e, file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 3 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

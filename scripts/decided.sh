#!/usr/bin/env bash
# Prints what the owner already decided about a ticket or milestone, so the research agent can show it
# on a board item. Reads state files only: no git, no network.
# Usage: decided.sh <PROJECT_DIR> <id>...
#   Each <id> is a task id, a milestone id, or `backlog`.
# Stdout: one line per entry, `<source>\t<scope>\t<text>`, each line printed once however many ids
# reach it. `source` is one of
#   project   a line under `## Decisions` of PROJECT.md, bullet marker dropped (scope `-`)
#   design    an entry under `## Defaults` of design/<milestone>.md (scope: the milestone id); the
#             milestone is the id itself, or the milestone column of the id's row in TASK-GRAPH.md or
#             ARCHIVE.md; `none`, no row, or no design file gives no design lines
#   answered  an answered QUESTIONS.md item whose `blocks` names one of the ids (scope: the item id);
#             text is the question, ` -> `, the answer's first line
# Exit: 0 success, including no entries (prints nothing)
#       1 PROJECT_DIR has no PROJECT.md, or a state file it reads is unreadable or has a table row
#         whose cell count differs from its header's, cells split on unescaped `|` (stderr names it)
#       2 usage: no PROJECT_DIR, no id, or an empty argument
# The research agent (agents/research.md) reads stdout only. On a non-zero exit it drafts the item
# without `Decided so far` lines, names the exit in its report, and never fails the question on it.
set -euo pipefail

usage="usage: decided.sh <PROJECT_DIR> <id>..."
[[ $# -ge 2 ]] || { echo "$usage" >&2; exit 2; }
for arg in "$@"; do
  [[ -n $arg ]] || { echo "$usage" >&2; exit 2; }
done
dir=$1
shift
[[ -f $dir/PROJECT.md ]] || { echo "decided.sh: $dir/PROJECT.md not found" >&2; exit 1; }
python3 - "$dir" "$(dirname "${BASH_SOURCE[0]}")" "$@" <<'PY'
import os, re, sys
d, here, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.path.insert(0, os.path.join(here, "..", "bot"))
sys.path.insert(0, here)
import board  # noqa: E402
import mdtable  # noqa: E402

SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
seen, out = set(), []

def emit(source, scope, text):
    text = " ".join(text.split())
    if text:
        line = f"{source}\t{scope}\t{text}"
        if line not in seen:
            seen.add(line)
            out.append(line)

def read(name):
    path = os.path.join(d, name)
    if not os.path.isfile(path):
        return None
    try:
        with open(path) as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"decided.sh: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(1)

def section(text, title):
    """Lines under `## <title>` up to the next `## ` heading, HTML comment lines removed."""
    lines, inside, comment = [], False, False
    for line in text.splitlines():
        if re.match(r"##\s", line):
            if inside:
                break
            inside = line[2:].strip() == title
            continue
        if not inside:
            continue
        if comment or line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        lines.append(line)
    return lines

def entries(lines):
    """Each top-level `- ` bullet with its indented continuation lines joined by spaces."""
    out, cur = [], None
    for line in lines:
        if line.startswith("- "):
            cur = [line[2:].strip()]
            out.append(cur)
        elif cur is not None and line.strip() and line[0] in " \t":
            cur.append(line.strip())
        else:
            cur = None
    return [" ".join(parts) for parts in out]

def milestone_of(task):
    for name in ("TASK-GRAPH.md", "ARCHIVE.md"):
        try:
            rows = mdtable.rows(read(name), {"id", "milestone"}, where=os.path.join(d, name))
        except mdtable.TableError as e:
            print(f"decided.sh: {e}", file=sys.stderr)
            sys.exit(1)
        for row in rows:
            if row["id"] == task:
                return row["milestone"]
    return task

for line in section(read("PROJECT.md"), "Decisions"):
    emit("project", "-", re.sub(r"^-\s+", "", line.strip()))

for one in ids:
    ms = milestone_of(one)
    if ms != "none" and SAFE.fullmatch(ms):
        text = read(os.path.join("design", ms + ".md"))
        for entry in entries(section(text or "", "Defaults")):
            emit("design", ms, entry)

text = read("QUESTIONS.md")
for item in board.parse(text or "").items:
    blocked = {part.split()[0] for part in item.fields.get("blocks", "").split(",") if part.strip()}
    if item.answer and blocked & set(ids):
        first = next(line.strip() for line in item.answer.splitlines() if line.strip())
        emit("answered", item.id, f"{item.question} -> {first}")

if out:
    print("\n".join(out))
PY

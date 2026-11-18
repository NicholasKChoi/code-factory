#!/usr/bin/env bash
# Prepares the commit message of an Auto-merge `gh pr merge` call, and removes it afterwards.
# Reads only: it never creates, readies, merges, or edits a PR.
# Usage: merge-message.sh prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]
#        merge-message.sh clean <project-dir> <pr>
#   <project-dir>  holds PROJECT.md (idPrefix), TASK-GRAPH.md, the ticket files, and reports/
#   [trailer]      the co-author trailer line; empty or absent: none
# prepare with rebase: no gh call, no file, no output (each commit keeps its own message).
# prepare with squash or merge: reads `gh pr view <pr> --json title,body`, the graph rows whose `pr`
# cell is <pr>, and each row's ticket file (the `ticket` cell, relative to <project-dir>); writes the
# body to the path `next.sh <project-dir> report pr-<pr> merge-body` prints, and prints two lines:
#   subject: <the PR title as read, no suffix>
#   body-file: <absolute path>
# The body file holds, in order: the summary lines, a blank line, `Source: <kinds>` (omitted when
# no kind is found), `Merge risk: <tier>`, `Pipeline: <kind>`, then a blank line and the trailer
# when one is given. The PR body is read with \r\n or \n line ends; no \r reaches the file.
#   Summary: the first two lines of the PR body's `## Summary` section left after dropping empty
#     lines and any line holding `#<digits>`, `<idPrefix>-<digits>`, a whole-word `Q<digits>` or
#     `M<digits>`, `.claude/code-factory`, or a state file name (REPO.md, CONTEXT.md, INVARIANTS.md,
#     LESSONS.md, BACKLOG.md, spec-checklist.md, PROJECT.md, MILESTONES.md, TASK-GRAPH.md,
#     checkpoint.json). No section or no line left: no summary lines and no leading blank line.
#   Source: the kinds found in any ticket's `Source` field, each once, in this order. Each word
#     matches as a whole word, case-insensitively, so `reviewer` is not review:
#       GitHub issue      `GitHub issue #<digits>`
#       design            design
#       RCA               an `-rca.md` path, or RCA
#       discovery report  discovery
#       retro             retro
#       backlog item      backlog
#       review follow-up  review, tech-lead, implementer, or spec-gate
#       owner answer      owner, or `Q<digits>`
#   Merge risk: the bold first token (low, medium, or high) of the PR body's `## Merge risk` section.
#   Pipeline: milestone when a row's `milestone` cell is neither empty nor none, else docs when every
#     ticket's Type is Docs, else standalone.
# clean: removes every reports/pr-<pr>-merge-body-<k>.md and no other file.
# Exit 0: prepared (or rebase); clean left no merge-body file of the PR.
# Exit 1: prepare failed, with one stdout line `#<pr>: <step> failed: <detail>` and no body file
#   left from this call; or clean could not remove a file, with a stdout line naming its path.
# Exit 2: usage error (argument count, a non-numeric pr, an unknown subcommand or method, a missing
#   project dir, a trailer holding a line break), with a stderr message; no gh call and no file.
set -uo pipefail

usage() {
  echo "usage: merge-message.sh prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]" >&2
  echo "       merge-message.sh clean <project-dir> <pr>" >&2
  exit 2
}

case ${1-}:$# in
  prepare:5 | prepare:6) repo=$2 pr=$3 project=$4 method=$5 trailer=${6-} ;;
  clean:3) project=$2 pr=$3 ;;
  *) usage ;;
esac
[[ $pr =~ ^[1-9][0-9]*$ ]] || usage
[[ -d $project ]] || { echo "merge-message.sh: no project dir: $project" >&2; usage; }

if [[ $1 == clean ]]; then
  shopt -s nullglob
  code=0
  for file in "$project"/reports/pr-"$pr"-merge-body-*.md; do
    [[ ${file##*/} =~ ^pr-$pr-merge-body-[0-9]+\.md$ ]] || continue
    rm -f -- "$file" 2>/dev/null
    if [[ -e $file ]]; then
      echo "#$pr: clean failed: could not remove $file"
      code=1
    fi
  done
  exit "$code"
fi

[[ -n $repo ]] || usage
[[ $method == squash || $method == merge || $method == rebase ]] || usage
[[ $trailer != *$'\n'* && $trailer != *$'\r'* ]] || usage
[[ $method == rebase ]] && exit 0

fail() {
  echo "#$pr: $1 failed: $2"
  exit 1
}

view=$(gh pr view "$pr" --repo "$repo" --json title,body)
code=$?
((code == 0)) || fail "PR read" "gh pr view exited $code"

IFS= read -r -d '' prog <<'PY'
import json, os, re, sys

project, pr, trailer = sys.argv[1:4]
sys.stdout.reconfigure(encoding="utf-8")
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


def fail(step, detail):
    print("#%s: %s failed: %s" % (pr, step, detail))
    sys.exit(1)


def read(path, step, detail):
    try:
        with open(path, newline="") as f:
            return f.read()
    except OSError:
        fail(step, detail)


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


try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    title, pr_body = data["title"], data.get("body") or ""
except (OSError, ValueError, KeyError, TypeError):
    fail("PR read", "gh pr view returned no JSON title")
title = " ".join(str(title or "").splitlines())
if not title.strip():
    fail("title check", "the PR title is empty")

profile = read(os.path.join(project, "PROJECT.md"), "project profile read",
               "the project profile could not be read")
m = re.search(r"(?m)^idPrefix:[ \t]*\"?([A-Za-z][A-Za-z0-9]*)", profile)
if not m:
    fail("project profile read", "the project profile names no idPrefix")
id_prefix = m.group(1)

graph = read(os.path.join(project, "TASK-GRAPH.md"), "task graph read",
             "the task graph could not be read").splitlines()
header = next((l for l in graph if l.startswith("| id |")), "")
cols = [c.strip() for c in header.strip().strip("|").split("|")]
if not all(c in cols for c in ("milestone", "pr", "ticket")):
    fail("task graph read", "the task graph has no milestone, pr, or ticket column")
rows = []
for line in graph:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if line.startswith("|") and line != header and len(cells) == len(cols) \
            and cells[cols.index("pr")] == pr:
        rows.append(dict(zip(cols, cells)))
if not rows:
    fail("graph row lookup", "no task graph row has this PR")

tickets = []
for row in rows:
    if not row["ticket"]:
        fail("ticket read", "a graph row of the PR names no ticket file")
    tickets.append(read(os.path.join(project, row["ticket"]), "ticket read",
                        "a ticket file of the PR could not be read"))

lines = pr_body.splitlines()
skip = re.compile(r"#\d|\b%s-\d+\b|\b[QM]\d+\b|\.claude/code-factory|%s"
                  % (re.escape(id_prefix), "|".join(re.escape(n) for n in STATE_FILES)))
summary = [l.rstrip() for l in section(lines, "Summary") if l.strip() and not skip.search(l)][:2]

risk = next((l for l in section(lines, "Merge risk") if l.strip()), "")
m = re.match(r"\s*\*\*\s*(low|medium|high)\s*\*\*", risk, re.I)
if not m:
    fail("merge risk read", "the PR body's Merge risk section has no low, medium, or high tier")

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
print(title)
print("\n".join(out))
PY

# The JSON goes over stdin: one argument is capped at 128 KiB, a PR body can be larger.
body=$(printf '%s' "$view" | python3 -c "$prog" "$project" "$pr" "$trailer")
code=$?
if ((code != 0)); then
  [[ $body == "#$pr: "* ]] && { echo "$body"; exit 1; }
  fail "body build" "python3 exited $code"
fi
title=${body%%$'\n'*}
body=${body#*$'\n'}

path=$(bash "$(dirname "${BASH_SOURCE[0]}")/next.sh" "$project" report "pr-$pr" merge-body)
code=$?
((code == 0)) || fail "counter call" "next.sh exited $code"
[[ -n $path ]] || fail "counter call" "next.sh printed no path"

if ! printf '%s\n' "$body" 2>/dev/null >"$path"; then
  rm -f -- "$path"
  fail "write" "the body file could not be written"
fi
printf 'subject: %s\nbody-file: %s\n' "$title" "$path"

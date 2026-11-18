#!/usr/bin/env bash
# Opens a task's draft PR and writes PR bodies for the tech-lead gate (agents/tech-lead.md), so the
# title rule and every gh call live here, with each value passed to gh as one argument.
# Usage: pr.sh title <project-dir> <id>...
#        pr.sh create <host/owner/repo> <project-dir> <base> <branch> <id>...
#        pr.sh body <host/owner/repo> <project-dir> <pr> <body-file> <head-sha> [<id>...]
#   <project-dir>  holds TASK-GRAPH.md and the ticket files its `ticket` cells name
#   <id>...        the PR's tickets (graph ids)
#
# title: prints `<badge> <text>`. The badge comes from each ticket's `Type`: Feature `feat:`, Bug
#   `fix:`, Chore `chore:`, Docs `docs:`; tickets of mixed type take the highest, in the order
#   feat > fix > chore > docs. The text is the title of the highest-type ticket (the first in graph
#   order on a tie): its `# <id>: <title>` heading with the id and colon removed. The title carries
#   no ticket id, milestone id, or `#<n>` beyond what the ticket title itself says.
# create: `gh pr create --draft --base <base> --head <branch> --title <title> --body ""` and prints
#   `created #<n> <url>`.
# body: `gh api -X PATCH repos/<owner>/<repo>/pulls/<pr> -F body=@<body-file>`, plus
#   `-f title=<title>` (a raw string field) when ids are given (an update, so a change in ticket
#   types reaches the title). Prints `body #<pr> rewritten`. When the PATCH fails, saves the body to
#   the path `next.sh <project-dir> report pr-<pr> stale-body` prints, its first line
#   `<!-- stale-body head: <head-sha> -->` and the rest the body file, and prints
#   `body #<pr> failed: <first stderr line>; saved <path>`; when next.sh exits non-zero or prints no
#   path, saves nothing and prints `body #<pr> failed: <first stderr line>; unsaved (next.sh exit <c>)`.
#   The title is never saved; a later rewrite sets it.
# Exit 0: done. 1: the gh call failed (create), or a ticket could not be read (title/create/body;
#   one stdout line `failed: <why>`, no gh call). 3: PATCH failed, body saved. 4: PATCH failed,
#   nothing saved. 2: usage error (argument count, a non-numeric pr, a bad sha, a missing project dir
#   or body file), with a stderr message and no gh call.
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")

usage() {
  [[ -n ${1-} ]] && echo "pr.sh: $1" >&2
  echo "usage: pr.sh title <project-dir> <id>..." >&2
  echo "       pr.sh create <host/owner/repo> <project-dir> <base> <branch> <id>..." >&2
  echo "       pr.sh body <host/owner/repo> <project-dir> <pr> <body-file> <head-sha> [<id>...]" >&2
  exit 2
}

cmd=${1-}
case $cmd in
  title) (($# >= 3)) || usage; project=$2; shift 2 ;;
  create) (($# >= 6)) || usage; repo=$2 project=$3 base=$4 branch=$5; shift 5 ;;
  body)
    (($# >= 6)) || usage
    repo=$2 project=$3 pr=$4 file=$5 sha=$6; shift 6
    [[ $pr =~ ^[1-9][0-9]*$ ]] || usage "pr is not a number: $pr"
    [[ $sha =~ ^[0-9a-f]{40}$ ]] || usage "head-sha is not a full SHA: $sha"
    [[ -f $file ]] || usage "no body file: $file" ;;
  *) usage ;;
esac
[[ -d $project ]] || usage "no project dir: $project"
ids=("$@")

pr_title() {
  python3 - "$project" "$@" <<'PY'
import os, re, sys

project, ids = sys.argv[1], sys.argv[2:]
BADGE = {"Feature": "feat:", "Bug": "fix:", "Chore": "chore:", "Docs": "docs:"}
RANK = ["feat:", "fix:", "chore:", "docs:"]
lines = open(os.path.join(project, "TASK-GRAPH.md")).read().splitlines()
header = next((l for l in lines if l.startswith("| id |")), "")
cols = [c.strip() for c in header.strip().strip("|").split("|")]
rows = {}
for order, line in enumerate(lines):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if line.startswith("|") and len(cells) == len(cols) and cells[0] in ids:
        rows[cells[0]] = (order, cells[cols.index("ticket")])
best = None
for tid in ids:
    if tid not in rows:
        sys.exit("failed: no graph row for %s" % tid)
    order, ticket = rows[tid]
    try:
        text = open(os.path.join(project, ticket)).read()
    except OSError:
        sys.exit("failed: cannot read ticket %s" % ticket)
    kind = re.search(r"(?m)^\s*-?\s*\**Type\**:?\**:?\s*(\w+)", text)
    head = re.search(r"(?m)^# %s:\s*(.+?)\s*$" % re.escape(tid), text)
    if not kind or kind.group(1) not in BADGE:
        sys.exit("failed: %s has no Feature, Bug, Chore, or Docs Type" % ticket)
    if not head:
        sys.exit("failed: %s has no '# %s: <title>' heading" % (ticket, tid))
    key = (RANK.index(BADGE[kind.group(1)]), order)
    if best is None or key < best[0]:
        best = (key, "%s %s" % (BADGE[kind.group(1)], head.group(1)))
print(best[1])
PY
}

first_line() { sed -n '/./{p;q}' <<< "$1"; }

if [[ $cmd == title ]]; then
  out=$(pr_title "${ids[@]}" 2>&1) || { echo "$out"; exit 1; }
  echo "$out"
  exit 0
fi

if [[ $cmd == create ]]; then
  title=$(pr_title "${ids[@]}" 2>&1) || { echo "$title"; exit 1; }
  if ! out=$(gh pr create --repo "$repo" --draft --base "$base" --head "$branch" \
      --title "$title" --body "" 2>&1); then
    echo "failed: gh pr create: $(first_line "$out")"
    exit 1
  fi
  url=$(grep -o 'https://[^ ]*/pull/[0-9]*' <<< "$out" | tail -1)
  echo "created #${url##*/} $url"
  exit 0
fi

host=${repo%%/*} slug=${repo#*/}
args=(api --hostname "$host" -X PATCH "repos/$slug/pulls/$pr" -F "body=@$file")
if ((${#ids[@]})); then
  title=$(pr_title "${ids[@]}" 2>&1) || { echo "$title"; exit 1; }
  args+=(-f "title=$title")
fi
if err=$(gh "${args[@]}" 2>&1 >/dev/null); then
  echo "body #$pr rewritten"
  exit 0
fi
why=$(first_line "${err:-gh api exited non-zero}")
path=$(bash "$here/next.sh" "$project" report "pr-$pr" stale-body 2>/dev/null)
code=$?
if ((code != 0)) || [[ -z $path ]]; then
  echo "body #$pr failed: $why; unsaved (next.sh exit $code)"
  exit 4
fi
mkdir -p "$(dirname "$path")"
{ echo "<!-- stale-body head: $sha -->"; cat "$file"; } > "$path"
echo "body #$pr failed: $why; saved $path"
exit 3

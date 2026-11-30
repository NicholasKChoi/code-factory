#!/usr/bin/env bash
# Opens a task's draft PR and writes PR bodies for the tech-lead gate (agents/tech-lead.md), so the
# title rule and every gh call live here, with each value passed to gh as one argument.
# Usage: pr.sh title <project-dir> <id>...
#        pr.sh create <host/owner/repo> <project-dir> <base> <branch> <id>...
#        pr.sh body <host/owner/repo> <project-dir> <pr> <body-file> <head-sha> [<id>...]
#        pr.sh footer <host/owner/repo> <pr> <marker> <footer-file>
#        pr.sh base <host/owner/repo> <pr> <base>
#   <project-dir>  holds TASK-GRAPH.md and the ticket files its `ticket` cells name
#   <id>...        the PR's tickets (graph ids)
#
# title: prints `<badge> <text>`. The badge comes from each ticket's `Type`: Feature `feat:`, Bug
#   `fix:`, Chore `chore:`, Docs `docs:`; tickets of mixed type take the highest, in the order
#   feat > fix > chore > docs. The text is the title of the highest-type ticket (the first in graph
#   order on a tie): its `# <id>: <title>` heading with the id and colon removed. The title carries
#   no ticket id, milestone id, or `#<n>` beyond what the ticket title itself says.
# create: `gh pr create --draft --base <base> --head <branch> --title <title> --body ""` and prints
#   `created #<n> <url>`. A standalone PR (any given id has milestone `none`) bases on the base branch:
#   when <base> equals the `branch` cell of any graph row, it prints a stderr message naming <base>
#   and exits 2 with no gh call. A milestone id with any base is not checked.
# body: `gh api -X PATCH repos/<owner>/<repo>/pulls/<pr> -F body=@<body-file>`, plus
#   `-f title=<title>` (a raw string field) when ids are given (an update, so a change in ticket
#   types reaches the title). Prints `body #<pr> rewritten`. When the PATCH fails, saves the body to
#   the path `next.sh <project-dir> report pr-<pr> stale-body` prints, its first line
#   `<!-- stale-body head: <head-sha> -->` and the rest the body file, and prints
#   `body #<pr> failed: <first stderr line>; saved <path>`; when next.sh exits non-zero or prints no
#   path, saves nothing and prints `body #<pr> failed: <first stderr line>; unsaved (next.sh exit <c>)`.
#   The title is never saved; a later rewrite sets it.
# footer: reads the PR body with `gh pr view <pr> --json body --jq .body` (dropping the one newline jq
#   adds), keeps every character before the first `<!-- <marker> -->` (the marker is matched as plain
#   text), replaces from that comment to the end with the contents of <footer-file> (appended when the
#   body has no marker; an empty body gives the footer alone), checks the file it will send still
#   begins with the old text above the marker, and PATCHes it as `-F body=@<file>`. Prints
#   `footer #<pr> rewritten`. A failed read, a failed check, or a failed PATCH prints one line
#   `failed: <why>`, and the first two send no PATCH, so a failed read never sends the footer as the
#   whole body.
#   <footer-file> must contain `<!-- <marker> -->`, which an empty file does not.
# base: reads the PR's current base with `gh pr view <pr> --json baseRefName --jq .baseRefName`. When
#   it already equals <base>, sends no PATCH and prints `base #<pr> unchanged`. Otherwise PATCHes
#   `-f base=<base>` (a raw string field) and prints `base #<pr> set to <base>`. A failed read or
#   PATCH prints one line `failed: <why>` and exits 1; a failed read sends no PATCH.
#   <base> must be a branch name `git check-ref-format --branch` accepts and not start with `-`.
# Exit 0: done. 1: the gh call failed (create, or footer's or base's read or PATCH), a ticket could not be read
#   (title/create/body), or footer's check failed (one stdout line `failed: <why>`; for a read or
#   check failure no PATCH). 3: PATCH failed, body saved. 4: PATCH failed, nothing saved. 2: usage
#   error (argument count, a non-numeric pr, a bad sha, a missing project dir or body file, an empty
#   marker, a missing, empty, or marker-less footer file, an invalid base branch name) or create's
#   refusal of a standalone PR stacked on a graph row's branch, with a stderr message and no gh call.
set -uo pipefail

here=$(dirname "${BASH_SOURCE[0]}")

usage() {
  [[ -n ${1-} ]] && echo "pr.sh: $1" >&2
  echo "usage: pr.sh title <project-dir> <id>..." >&2
  echo "       pr.sh create <host/owner/repo> <project-dir> <base> <branch> <id>..." >&2
  echo "       pr.sh body <host/owner/repo> <project-dir> <pr> <body-file> <head-sha> [<id>...]" >&2
  echo "       pr.sh footer <host/owner/repo> <pr> <marker> <footer-file>" >&2
  echo "       pr.sh base <host/owner/repo> <pr> <base>" >&2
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
  footer)
    (($# == 5)) || usage
    repo=$2 pr=$3 marker=$4 file=$5; project=
    [[ $pr =~ ^[1-9][0-9]*$ ]] || usage "pr is not a number: $pr"
    [[ -n $marker ]] || usage "empty marker"
    grep -qF -e "<!-- $marker -->" "$file" || usage "footer file is missing or lacks <!-- $marker -->: $file" ;;
  base)
    (($# == 4)) || usage
    repo=$2 pr=$3 base=$4; project=
    [[ $pr =~ ^[1-9][0-9]*$ ]] || usage "pr is not a number: $pr"
    [[ $base != -* ]] && git check-ref-format --branch "$base" >/dev/null 2>&1 \
      || usage "not a usable branch name: $base" ;;
  *) usage ;;
esac
[[ $cmd == footer || $cmd == base || -d $project ]] || usage "no project dir: $project"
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

stacked_standalone() {
  python3 - "$project" "$base" "$@" <<'PY'
import os, sys

project, base, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
lines = open(os.path.join(project, "TASK-GRAPH.md")).read().splitlines()
header = next((l for l in lines if l.startswith("| id |")), "")
cols = [c.strip() for c in header.strip().strip("|").split("|")]
rows = [cells for cells in ([c.strip() for c in l.strip().strip("|").split("|")]
                            for l in lines if l.startswith("|"))
        if len(cells) == len(cols) and cells[0] != "id" and not set(cells[0]) <= {"-"}]
standalone = any(r[0] in ids and r[cols.index("milestone")] == "none" for r in rows)
if standalone and base and any(r[cols.index("branch")] == base for r in rows):
    print("1")
PY
}

if [[ $cmd == create ]]; then
  if ! refused=$(stacked_standalone "${ids[@]}" 2>&1) || [[ -n $refused && $refused != 1 ]]; then
    echo "failed: cannot read the task graph: $(first_line "$refused")"
    exit 1
  fi
  if [[ $refused == 1 ]]; then
    echo "pr.sh: refused base $base: a standalone PR bases on the base branch, not another task's branch" >&2
    exit 2
  fi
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

if [[ $cmd == base ]]; then
  if ! cur=$(gh pr view "$pr" --repo "$repo" --json baseRefName --jq .baseRefName 2>&1); then
    echo "failed: gh pr view: $(first_line "${cur:-gh pr view exited non-zero}")"
    exit 1
  fi
  if [[ $cur == "$base" ]]; then
    echo "base #$pr unchanged"
    exit 0
  fi
  if ! err=$(gh api --hostname "$host" -X PATCH "repos/$slug/pulls/$pr" -f "base=$base" 2>&1 >/dev/null); then
    echo "failed: gh api: $(first_line "${err:-gh api exited non-zero}")"
    exit 1
  fi
  echo "base #$pr set to $base"
  exit 0
fi

if [[ $cmd == footer ]]; then
  tmp=$(mktemp -d) || { echo "failed: mktemp"; exit 1; }
  trap 'rm -rf "$tmp"' EXIT
  if ! gh pr view "$pr" --repo "$repo" --json body --jq .body > "$tmp/old" 2> "$tmp/err"; then
    echo "failed: gh pr view: $(first_line "$(cat "$tmp/err")")"
    exit 1
  fi
  keep=$(python3 - "$tmp/old" "$file" "<!-- $marker -->" "$tmp/new" <<'PY'
import sys

old_path, footer_path, marker, new_path = sys.argv[1:]
old = open(old_path, "rb").read()
if old.endswith(b"\n"):
    old = old[:-1]
footer = open(footer_path, "rb").read()
at = old.find(marker.encode())
if at < 0:
    at = len(old)
open(new_path, "wb").write(old[:at] + footer)
print(at)
PY
  ) || { echo "failed: could not splice the footer"; exit 1; }
  if ((keep > 0)) && ! head -c "$keep" "$tmp/old" | cmp -s -n "$keep" - "$tmp/new"; then
    echo "failed: new body does not begin with the old text above the marker"
    exit 1
  fi
  if ! err=$(gh api --hostname "$host" -X PATCH "repos/$slug/pulls/$pr" -F "body=@$tmp/new" 2>&1 >/dev/null); then
    echo "failed: gh api: $(first_line "${err:-gh api exited non-zero}")"
    exit 1
  fi
  echo "footer #$pr rewritten"
  exit 0
fi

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

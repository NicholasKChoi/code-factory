#!/usr/bin/env bash
# Reads and edits rows of a TASK-GRAPH.md table by column name.
# Usage:
#   graph.sh <TASK-GRAPH.md> get <id>                  print the row as col=value lines
#   graph.sh <TASK-GRAPH.md> set <id> col=value ...    change cells of one row
#   graph.sh <TASK-GRAPH.md> add id=<id> col=value ... append a row (unnamed cells stay empty)
#   graph.sh <TASK-GRAPH.md> list [col ...]            print id and the named columns, tab-separated
#   graph.sh <TASK-GRAPH.md> archive <id>              move the row to ARCHIVE.md beside the graph;
#                                                      refused while a live row depends on it
# set refuses status=rework unless the row's ticket (relative to the graph's directory) ends in a
# "## Rework N" section with an unticked "- [ ]" item, or in a "## Re-spec N" section; headings and
# boxes inside code fences do not count. Append the Rework section before setting rework.
# Values may not contain "|" or newlines. A cell may hold an escaped `\|`, which get and list print
# as `|` and set keeps. A row whose cell count differs from the header's (an unescaped | in a cell)
# fails every command, naming the line.
set -euo pipefail

file=$1 cmd=$2
shift 2
[[ -f $file ]] || { echo "no such file: $file" >&2; exit 1; }
for a in "$@"; do
  [[ $a == *"|"* || $a == *$'\n'* ]] && { echo "value may not contain | or newline: $a" >&2; exit 1; }
done

id=""
case $cmd in
  get|archive) [[ $# -eq 1 ]] || { echo "usage: $cmd <id>" >&2; exit 1; }; id=$1; shift ;;
  set) [[ $# -ge 2 ]] || { echo "usage: set <id> col=value ..." >&2; exit 1; }; id=$1; shift ;;
  add) for a in "$@"; do [[ $a == id=* ]] && id=${a#id=}; done
       [[ -n $id ]] || { echo "usage: add id=<id> col=value ..." >&2; exit 1; } ;;
  list) ;;
  *) echo "unknown command: $cmd" >&2; exit 1 ;;
esac

history_state() {
  awk '
    /^[ \t]*(```|~~~)/ {
      f = substr($0, match($0, /[`~]/), 1)
      if (!fence) fence = f; else if (f == fence) fence = ""
      next
    }
    fence { next }
    /^## / {
      if ($0 ~ /^## Rework [0-9]+/) { kind = "rework"; inside = 1 }
      else if ($0 ~ /^## Re-spec [0-9]+/) { kind = "respec"; inside = 1 }
      else inside = 0
      next
    }
    inside && kind == "rework" && /^[ \t]*- \[ \]/ { kind = "open" }
    END { print kind == "" ? "none" : kind }
  ' "$1"
}

if [[ $cmd == set ]]; then
  want=
  for a in "$@"; do [[ $a == status=* ]] && want=${a#status=}; done
  if [[ $want == rework ]]; then
    ticket=$(bash "$0" "$file" get "$id" | sed -n 's/^ticket=//p')
    [[ -n $ticket ]] || { echo "$id: refusing status=rework: the row has no ticket cell" >&2; exit 1; }
    path=$(dirname "$file")/$ticket
    [[ -f $path ]] || { echo "$id: refusing status=rework: no ticket file $ticket" >&2; exit 1; }
    case $(history_state "$path") in
      open|respec) ;;
      *) echo "$id: refusing status=rework: append a new '## Rework N' section with an unticked '- [ ]' Required fix to $ticket first" >&2; exit 1 ;;
    esac
  fi
fi

args=
(( $# == 0 )) || args=$(printf '%s\037' "$@")
tmp=$(mktemp) row=$(mktemp)
trap 'rm -f "$tmp" "$row"' EXIT

awk -v cmd="$cmd" -v id="$id" -v args="$args" '
function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
function cells(line, out,   n, i, p) {
  gsub(/\\\|/, "\036", line)
  n = split(line, p, "|")
  for (i = 2; i < n; i++) out[i - 1] = unesc(trim(p[i]), "\\|")
  return n - 2
}
function unesc(s, rep,   k) {
  while ((k = index(s, "\036"))) s = substr(s, 1, k - 1) rep substr(s, k + 1)
  return s
}
function shown(s,   k) {
  while ((k = index(s, "\\|"))) s = substr(s, 1, k - 1) "|" substr(s, k + 2)
  return s
}
function render(v,   i, s) {
  s = "|"
  for (i = 1; i <= ncol; i++) s = s (v[i] == "" ? " |" : " " v[i] " |")
  return s
}
function fail(msg) { print msg > "/dev/stderr"; failed = 1; exit 1 }
function apply(v,   i, eq, k) {
  for (i = 1; i <= na; i++) {
    eq = index(a[i], "=")
    if (!eq) fail("expected col=value: " a[i])
    k = substr(a[i], 1, eq - 1)
    if (!(k in col)) fail("unknown column: " k)
    v[col[k]] = substr(a[i], eq + 1)
  }
}
BEGIN { na = split(args, a, "\037") - 1 }
{ line[NR] = $0 }
!ncol && /^\| *id *\|/ {
  n = split($0, p, "|"); ncol = n - 2; hdr = NR
  for (i = 1; i <= ncol; i++) { name[i] = trim(p[i + 1]); col[name[i]] = i }
  next
}
ncol && NR > hdr + 1 && /^\|/ {
  last = NR; isrow[NR] = 1
  split("", c); k = cells($0, c)
  if (k != ncol) fail(FILENAME ": line " NR " has " k " cells, its header " ncol " (an unescaped | in a cell?)")
  if (c[1] == id) found = NR
}
END {
  if (failed) exit 1
  if (!ncol) fail("no table header starting with | id |")
  if (cmd == "list") {
    for (i = 1; i <= na; i++) if (!(a[i] in col)) fail("unknown column: " a[i])
    for (r = hdr + 2; r <= NR; r++) if (r in isrow) {
      split("", c); cells(line[r], c); s = shown(c[1])
      for (i = 1; i <= na; i++) s = s "\t" shown(c[col[a[i]]])
      print s
    }
    exit 0
  }
  if (cmd == "get") {
    if (!found) fail("no row: " id)
    cells(line[found], c)
    for (i = 1; i <= ncol; i++) print name[i] "=" shown(c[i])
    exit 0
  }
  if (cmd == "set") {
    if (!found) fail("no row: " id)
    split("", c); cells(line[found], c); apply(c); line[found] = render(c)
    total = NR
  }
  if (cmd == "archive") {
    if (!found) fail("no row: " id)
    if ("dependsOn" in col) for (r = hdr + 2; r <= NR; r++) if ((r in isrow) && r != found) {
      split("", c); cells(line[r], c)
      if (c[col["status"]] ~ /^(integrated|superseded|discarded)$/) continue
      nd = split(c[col["dependsOn"]], d, /[ ,]+/)
      for (i = 1; i <= nd; i++) if (d[i] == id) fail("live row " c[1] " depends on " id)
    }
    print line[found] > rowout
    for (r = found; r < NR; r++) line[r] = line[r + 1]
    total = NR - 1
  }
  if (cmd == "add") {
    if (found) fail("row exists: " id)
    for (i = 1; i <= ncol; i++) c[i] = ""
    apply(c)
    at = last ? last : hdr + 1
    for (r = NR; r > at; r--) line[r + 1] = line[r]
    line[at + 1] = render(c); total = NR + 1
  }
  for (r = 1; r <= total; r++) print line[r] > out
}' out="$tmp" rowout="$row" "$file"

if [[ $cmd == archive ]]; then
  archive=$(dirname "$file")/ARCHIVE.md
  if [[ ! -f $archive ]]; then
    { printf '# Archive\n\nRetired task-graph rows. The ready-set scan ignores this file.\n\n'
      awk '/^\| *id *\|/ { print; getline; print; exit }' "$file"; } > "$archive"
  fi
  cat "$row" >> "$archive"
fi
if [[ $cmd == set || $cmd == add || $cmd == archive ]]; then cat "$tmp" > "$file"; fi

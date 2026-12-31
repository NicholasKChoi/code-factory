#!/usr/bin/env python3
"""Backlog intake decisions: whether a finding matches an existing item, a bullet's tag, and the
`triage:` count line (commands/manage.md, Backlog intake). Stdlib only. Run as a command; next.py and
run-pass.py import it for tag().

Usage:
  backlog.py match <PROJECT_DIR> '<finding text>'
  backlog.py tag '<bullet line>'
  backlog.py tally <found> <tagged> <filed> <asked> <left> <queued>

Every command prints only the lines below on stdout and diagnostics on stderr. Exit 0 when decided; 2
on a usage error or an unreadable state file (a malformed TASK-GRAPH.md row, an unreadable BACKLOG.md,
or a failed board read), with nothing on stdout. FACTORY_DIR is the grandparent of PROJECT_DIR.

match prints one line, the first match in this order: BACKLOG.md bullets, then open tickets, then open
board items (only when PROJECT.md `questionBoard` is true); within a kind, file order.
  match backlog <line number>   the 1-based line of the bullet's `- ` line
  match ticket <id>
  match board Q<n>
  file                          no match: the finding is filed
Candidates, each with the text it is compared on:
  a BACKLOG.md bullet: a `- ` line and the indented lines after it, the whole text. A missing file has
    no bullets.
  an open ticket: a row of the graph of any project under FACTORY_DIR/projects/ whose status is not
    integrated, superseded, or discarded: the row's title and the `## Scope` section of its ticket file,
    cut before the section's `**Out of scope:**` paragraph (a file named only as excluded never matches).
    A Scope with no such paragraph is compared whole.
    A missing ticket file compares the title alone and writes a stderr line. Its `Source` header line is
    read for external ids only.
  an open board item: one of PROJECT_DIR/QUESTIONS.md with no answer, queued ones included: its
    question and body, read through bot/board.py. With questionBoard true and no QUESTIONS.md the board
    is not compared and a stderr line says so.

Extraction, from the finding and from each candidate's text (URLs are never read for files or symbols):
  file: a token holding a `/` or ending in .md .sh .py .ts .js .json .yml .yaml .toml, with backticks,
    surrounding punctuation, and a trailing `:<line>` stripped. Files compare by exact string.
  symbol: a backticked token that is not a file, or `name()`; `name()` and `name` are one symbol.
    Symbols compare by exact string.
  external id: `#<n>`, the run number of an https://github.com/.../actions/runs/<n> URL, or a GHSA- id
    (case-insensitive). Ids compare by kind and value.

Match rule, finding against one item:
  a shared external id matches, whatever files either names;
  else a shared file matches when the symbols of the finding and of the item, taken flat across every
    file, either share one or are both empty; one side naming symbols and the other none, or both naming
    symbols with none shared, does not match;
  else no match, which includes a finding that names no file and no external id.

tag prints the tag of the leftmost `(<tag>)` in the bullet's first line (a later line is not read):
milestone, standalone bug, standalone chore, debug, docs; else `none`.

tally prints `triage: found <found> untagged, tagged <tagged>, filed <filed>, asked <asked>, left <left>,
queued <queued>` for six non-negative integers. Counts are items, except that a follow-up group's
question counts once in filed and asked. left: items whose question is already on the board, and items a
drive pass leaves because neither `triage.auto` nor `questionBoard` applies. queued: items held back for
lack of free board slots.
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import state  # noqa: E402

BOARD = os.path.join(os.path.dirname(HERE), "bot", "board.py")
TAG = re.compile(r"\((milestone|standalone bug|standalone chore|debug|docs)\)")
RETIRED = ("integrated", "superseded", "discarded")
EXTENSIONS = (".md", ".sh", ".py", ".ts", ".js", ".json", ".yml", ".yaml", ".toml")
URL = re.compile(r"https?://\S+")
RUN_URL = re.compile(r"https://github\.com/\S*?/actions/runs/(\d+)")
ISSUE = re.compile(r"(?<![\w/])#(\d+)(?!\w)")
GHSA = re.compile(r"\bGHSA(?:-[0-9a-z]+)+", re.I)
TICKED = re.compile(r"`([^`\n]+)`")
CALL = re.compile(r"\b([A-Za-z_][\w.]*)\(\)")
LINE_SUFFIX = re.compile(r"(?::\d+)+$")
TRAILING = ".,;:!?)]}>\"'"
LEADING = "([{<\"'"
OUT_OF_SCOPE = "**Out of scope:**"
SOURCE = re.compile(r"^- \*\*Source\*\*:(.*)$", re.M)
SCOPE = re.compile(r"^## Scope[ \t]*\n(.*?)(?=^## |\Z)", re.M | re.S)
USAGE = ("usage: backlog.py match <PROJECT_DIR> '<finding text>' | tag '<bullet line>' | "
         "tally <found> <tagged> <filed> <asked> <left> <queued>")


def tag(line):
    first = line.splitlines()[0] if line else ""
    m = TAG.search(first)
    return m.group(1) if m else "none"


def as_file(token):
    token = LINE_SUFFIX.sub("", token.lstrip(LEADING).rstrip(TRAILING))
    if re.search(r"\w", token) and ("/" in token or token.endswith(EXTENSIONS)):
        return token
    return None


class Facts:
    def __init__(self, text, id_text=None):
        self.files, self.symbols, self.ids = set(), set(), set()
        self._read(text)
        self._read_ids(text if id_text is None else id_text)

    def _read(self, text):
        plain = URL.sub(" ", text)
        for ticked in TICKED.findall(plain):
            ticked = ticked.strip()
            path = as_file(ticked)
            if path:
                self.files.add(path)
            else:
                self.symbols.add(ticked[:-2] if ticked.endswith("()") else ticked)
        rest = TICKED.sub(" ", plain)
        self.symbols.update(CALL.findall(rest))
        self.files.update(p for p in map(as_file, rest.split()) if p)

    def _read_ids(self, text):
        self.ids.update(("run", n) for n in RUN_URL.findall(text))
        self.ids.update(("issue", n) for n in ISSUE.findall(URL.sub(" ", text)))
        self.ids.update(("ghsa", m.lower()) for m in GHSA.findall(text))


def matches(finding, item):
    if finding.ids & item.ids:
        return True
    if not finding.files & item.files:
        return False
    if finding.symbols and item.symbols:
        return bool(finding.symbols & item.symbols)
    return not finding.symbols and not item.symbols


def read_text(path):
    with open(path, errors="replace") as f:
        return f.read()


def blocks(factory):
    """(line number, text) of each top-level bullet of BACKLOG.md with its indented lines."""
    try:
        lines = read_text(os.path.join(factory, "BACKLOG.md")).splitlines()
    except FileNotFoundError:
        return
    n = 0
    while n < len(lines):
        if not lines[n].startswith("- "):
            n += 1
            continue
        end = n + 1
        while end < len(lines) and lines[end][:1] in (" ", "\t"):
            end += 1
        yield n + 1, "\n".join(lines[n:end])
        n = end


def bullets(factory):
    for line, text in blocks(factory):
        yield line, Facts(text)


def tickets(factory):
    for project in sorted(glob.glob(os.path.join(factory, "projects", "*", ""))):
        for row in state.graph(project)[1]:
            if row.get("status") in RETIRED:
                continue
            title, scope, source = row.get("title", ""), "", ""
            path = os.path.join(project, row.get("ticket", ""))
            try:
                body = read_text(path) if row.get("ticket") else None
            except (FileNotFoundError, IsADirectoryError):
                body = None
            if body is None:
                print("backlog.py: %s: no ticket file %s; compared on its title" % (row["id"], path),
                      file=sys.stderr)
            else:
                m = SCOPE.search(body)
                scope = m.group(1).split(OUT_OF_SCOPE)[0] if m else ""
                source = "\n".join(SOURCE.findall(body))
            yield row["id"], Facts(title + "\n" + scope, title + "\n" + scope + "\n" + source)


def board_enabled(project):
    try:
        text = read_text(os.path.join(project, "PROJECT.md"))
    except FileNotFoundError:
        return False
    m = re.search(r"(?m)^questionBoard:[ \t]*(\S+)", text)
    return bool(m) and m.group(1) == "true"


def board_call(path, *args):
    done = subprocess.run([sys.executable, BOARD, path, *args], capture_output=True, text=True)
    if done.returncode:
        raise state.StateError("board.py %s: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout


def board_items(project):
    path = os.path.join(project, "QUESTIONS.md")
    if not os.path.exists(path):
        print("backlog.py: questionBoard is true but %s does not exist; board not compared" % path,
              file=sys.stderr)
        return
    for line in board_call(path, "list").splitlines():
        qid, _, status, _, _ = (line.split("\t", 4) + [""] * 5)[:5]
        if status == "answered" or not re.fullmatch(r"Q\d+", qid):
            continue
        got = board_call(path, "get", qid)
        question = got.split("\n", 1)[0].partition("=")[2]
        body = got.partition("\n--- body\n")[2].rpartition("\n--- answer")[0]
        yield qid, Facts(question + "\n" + body)


def match(project, finding_text):
    project = os.path.abspath(project)
    factory = os.path.dirname(os.path.dirname(project))
    finding = Facts(finding_text)
    for n, item in bullets(factory):
        if matches(finding, item):
            return "match backlog %d" % n
    for tid, item in tickets(factory):
        if matches(finding, item):
            return "match ticket %s" % tid
    if board_enabled(project):
        for qid, item in board_items(project):
            if matches(finding, item):
                return "match board %s" % qid
    return "file"


def tally(args):
    if len(args) != 6 or not all(re.fullmatch(r"[0-9]+", a) for a in args):
        raise ValueError(USAGE)
    found, tagged, filed, asked, left, queued = map(int, args)
    return ("triage: found %d untagged, tagged %d, filed %d, asked %d, left %d, queued %d"
            % (found, tagged, filed, asked, left, queued))


def main(argv):
    try:
        if argv[:1] == ["match"] and len(argv) == 3:
            if not os.path.isdir(argv[1]):
                raise ValueError("%s is not a directory" % argv[1])
            out = match(argv[1], argv[2])
        elif argv[:1] == ["tag"] and len(argv) == 2:
            out = tag(argv[1])
        elif argv[:1] == ["tally"]:
            out = tally(argv[1:])
        else:
            raise ValueError(USAGE)
    except (ValueError, OSError) as e:
        print("backlog.py: %s" % e, file=sys.stderr)
        return 2
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

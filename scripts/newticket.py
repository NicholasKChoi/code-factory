#!/usr/bin/env python3
"""File bookkeeping for turning a tagged BACKLOG.md item into a ticket and a graph row. Stdlib only.
Not a command: run-pass.py imports it for its Tickets stage (pipelines/standalone.md, ## ticket).

An item is a BACKLOG.md bullet, a `- ` line and the indented lines after it, as one string.

  items(factory)              the items tagged `(standalone bug)`, `(standalone chore)`, or `(docs)`, as
                              (type, item): Bug and Chore first, then Docs, each in file order
  next_id(project, prefix)    <prefix>-<nnn>, one above the highest number that TASK-GRAPH.md, ARCHIVE.md,
                              or a file name in tickets/ or reports/ uses; three digits at least
  replace(factory, item, new) puts `new` (None: nothing) in the item's place, under the lock the question
                              bot takes on BACKLOG.md; False when the item is no longer there
  untagged(item)              the item without its leftmost tag
  title(ticket text)          the heading's title without its id; `|` becomes `/`, which graph.py takes
  questions(ticket text)      the bullets under its `## Open questions` that start `owner:` or `designer:`
  docs_items(report text)     the texts under `## Proposed docs item` headings, each one line
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
for path in (HERE, os.path.join(os.path.dirname(HERE), "bot")):
    if path not in sys.path:
        sys.path.insert(0, path)
import backlog  # noqa: E402
import board  # noqa: E402

TYPES = {"standalone bug": "Bug", "standalone chore": "Chore", "docs": "Docs"}


def _split(text):
    """The file as blocks whose join is the file: an item each, or one other line."""
    blocks = []
    for line in text.splitlines(keepends=True):
        if line[:1] in (" ", "\t") and blocks and blocks[-1].startswith("- "):
            blocks[-1] += line
        else:
            blocks.append(line)
    return blocks


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def items(factory):
    found = [(TYPES[backlog.tag(b)], b.rstrip("\n")) for b in _split(_read(os.path.join(factory, "BACKLOG.md")))
             if b.startswith("- ") and backlog.tag(b) in TYPES]
    return [i for i in found if i[0] != "Docs"] + [i for i in found if i[0] == "Docs"]


def next_id(project, prefix):
    used = [0]
    for name in ("TASK-GRAPH.md", "ARCHIVE.md"):
        used += map(int, re.findall(r"(?m)^\|\s*%s-(\d+)\s*\|" % re.escape(prefix), _read(os.path.join(project, name))))
    for name in ("tickets", "reports"):
        folder = os.path.join(project, name)
        for f in os.listdir(folder) if os.path.isdir(folder) else ():
            m = re.match(r"%s-(\d+)-" % re.escape(prefix), f)
            used += [int(m.group(1))] if m else []
    return "%s-%03d" % (prefix, max(used) + 1)


def replace(factory, item, new=None):
    path = os.path.join(factory, "BACKLOG.md")
    with board.locked(path):
        blocks = _split(_read(path))
        at = next((i for i, b in enumerate(blocks) if b.rstrip("\n") == item), None)
        if at is None:
            return False
        blocks[at:at + 1] = [] if new is None else [new + "\n"]
        fd, tmp = tempfile.mkstemp(dir=factory, prefix=".backlog-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("".join(blocks))
        os.chmod(tmp, os.stat(path).st_mode & 0o777)
        os.replace(tmp, path)
    return True


def untagged(item):
    first, sep, rest = item.partition("\n")
    return re.sub(r" ?" + backlog.TAG.pattern, "", first, count=1) + sep + rest


def title(text):
    m = re.search(r"(?m)^# [A-Za-z][A-Za-z0-9]*-\d+: *(.+?) *$", text)
    return m.group(1).replace("|", "/") if m else ""


def questions(text):
    m = re.search(r"(?ms)^## Open questions[ \t]*\n(.*?)(?=^## |\Z)", re.sub(r"(?s)<!--.*?-->", "", text))
    return [" ".join(q.split()) for q in re.findall(r"(?ms)^- ((?:owner|designer):.*?)(?=^- |\Z)", m.group(1))] if m else []


def docs_items(text):
    found = re.findall(r"(?ms)^## Proposed docs items?[ \t]*\n(.*?)(?=^## |\Z)", text)
    return [t for t in (re.sub(r"\s+", " ", re.sub(r"(?m)^\s*[-*] ", "", body)).strip() for body in found)
            if t and t.lower().rstrip(".") != "none"]

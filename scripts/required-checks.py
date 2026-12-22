#!/usr/bin/env python3
"""Prints the check names REPO.md `autoMerge.requiredChecks` requires on a PR head before it qualifies.
Reads only <factory-dir>/REPO.md; calls no gh.
Usage: required-checks.py <factory-dir>
Accepted syntax, inside the two-space-indented `autoMerge:` block of the front matter (the whole file
when it has none); text from ` #` on is a comment:
  requiredChecks: []                      the empty list
  requiredChecks: [ci, "e2e / chrome"]    a flow list
  requiredChecks:                         a bare key, then more-indented `- <name>` lines up to the
    - ci                                  next line indented two spaces or less (comment-only lines
    - 'e2e / chrome'                      are skipped; a bare key with no items is the empty list;
                                          a `- ` item indented two spaces or less, by spaces or a
                                          tab, is a config error)
An item is a plain word (no spaces, commas, quotes, colons, brackets, or braces) or a single- or
double-quoted non-empty string, which may hold spaces and commas. An absent key or absent `autoMerge`
block is the empty list.
Stdout: each required name on its own line, in order; nothing for the empty list.
Exit 0: the list was read. Exit 2: usage error.
Exit 5: config error: REPO.md missing or unreadable, or any other value (a scalar, an unclosed
  bracket, an empty or nested item, a map, an `autoMerge:` line with a value); stderr names
  `autoMerge.requiredChecks` and the value found, and no name is printed.
"""
import re
import sys

CONFIG = 5
PLAIN = re.compile(r"[^\s,'\"\[\]{}:]+")


def fail(found):
    print(f"autoMerge.requiredChecks: unreadable value: {found}", file=sys.stderr)
    sys.exit(CONFIG)


def strip_comment(text):
    at = text.find(" #")
    return (text[:at] if at >= 0 else text).strip()


def item(text, found):
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        inner = text[1:-1]
        if inner.strip() and text[0] not in inner:
            return inner
    elif PLAIN.fullmatch(text):
        return text
    fail(found)


def flow(value):
    if not (value.startswith("[") and value.endswith("]")):
        fail(value)
    body = value[1:-1].strip()
    if not body:
        return []
    parts, cur, quote = [], "", None
    for ch in body:
        if quote:
            quote = None if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch == ",":
            parts.append(cur.strip())
            cur = ""
            continue
        cur += ch
    if quote:
        fail(value)
    parts.append(cur.strip())
    return [item(p, value) for p in parts]


def block(lines):
    names = []
    for line in lines:
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent <= 2:
            if line.lstrip().startswith("-"):
                fail(line.strip())
            break
        text = strip_comment(line)
        if not text or text.startswith("#"):
            continue
        m = re.fullmatch(r"-(?:\s+(.*))?", text)
        if not m:
            fail(text)
        names.append(item((m.group(1) or "").strip(), text))
    return names


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
    except (OSError, UnicodeDecodeError) as e:
        print(f"autoMerge.requiredChecks: cannot read {path}: {e}", file=sys.stderr)
        sys.exit(CONFIG)
    if lines and lines[0].rstrip("\r") == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r") == "---"), len(lines))
        lines = lines[1:end]
    lines = [line.rstrip("\r") for line in lines]
    top = next((i for i, line in enumerate(lines) if re.match(r"autoMerge:(\s|$)", line)), None)
    if top is None:
        return []
    if strip_comment(lines[top][len("autoMerge:"):]):
        fail(lines[top])
    for i in range(top + 1, len(lines)):
        line = lines[i]
        if line.strip() and not line.startswith(" "):
            break
        m = re.match(r"  requiredChecks:(\s.*|)$", line)
        if m:
            value = strip_comment(m.group(1))
            return flow(value) if value else block(lines[i + 1:])
    return []


def main(argv):
    if len(argv) != 2 or not argv[1]:
        print("usage: required-checks.py <factory-dir>", file=sys.stderr)
        return 2
    for name in read(argv[1] + "/REPO.md"):
        print(name)
    return 0


sys.exit(main(sys.argv))

#!/usr/bin/env python3
r"""Reads and edits rows of a TASK-GRAPH.md table by column name.
Usage:
  graph.py <TASK-GRAPH.md> get <id>                  print the row as col=value lines
  graph.py <TASK-GRAPH.md> set <id> col=value ...    change cells of one row
  graph.py <TASK-GRAPH.md> add id=<id> col=value ... append a row (unnamed cells stay empty)
  graph.py <TASK-GRAPH.md> list [col ...]            print id and the named columns, tab-separated
  graph.py <TASK-GRAPH.md> archive <id>              move the row to ARCHIVE.md beside the graph;
                                                     refused while a live row depends on it
set refuses status=rework unless the row's ticket (relative to the graph's directory) ends in a
"## Rework N" section with an unticked "- [ ]" item, or in a "## Re-spec N" section; headings and
boxes inside code fences do not count. Append the Rework section before setting rework.
Values may not contain "|" or newlines. A cell may hold an escaped `\|`, which get and list print
as `|` and set keeps. A row whose cell count differs from the header's (an unescaped | in a cell)
fails every command, naming the line.
"""
import os
import re
import sys

ARCHIVE_HEADER = b"# Archive\n\nRetired task-graph rows. The ready-set scan ignores this file.\n\n"
HEADER = re.compile(rb"\| *id *\|")
RETIRED = re.compile(rb"integrated|superseded|discarded")
FENCE = re.compile(rb"[ \t]*(```|~~~)")
REWORK = re.compile(rb"## Rework [0-9]+")
RESPEC = re.compile(rb"## Re-spec [0-9]+")
OPEN_BOX = re.compile(rb"[ \t]*- \[ \]")
NUMBER = re.compile(rb"[ \t\n]*([+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?|[+-](inf|nan))[ \t\n]*",
                    re.IGNORECASE)
SIMPLE_ESCAPES = {b"\\": b"\\", b'"': b'"', b"/": b"/", b"a": b"\a", b"b": b"\b", b"f": b"\f",
                  b"n": b"\n", b"r": b"\r", b"t": b"\t", b"v": b"\v"}
HEX = b"0123456789abcdefABCDEF"


class Failed(Exception):
    pass


def awk_value(s):
    """`s` with awk string escapes replaced, as gawk replaces them in a `-v` value: `\\t` is a tab, `\\\\`
    one backslash, up to three octal or two `\\x` hex digits a byte, any other escaped byte itself, and a
    trailing backslash is dropped."""
    out = bytearray()
    i = 0
    while i < len(s):
        if s[i:i + 1] != b"\\":
            out += s[i:i + 1]
            i += 1
            continue
        i += 1
        c = s[i:i + 1]
        if not c:
            break
        if c in SIMPLE_ESCAPES:
            out += SIMPLE_ESCAPES[c]
            i += 1
        elif c in b"01234567":
            n = 1
            while n < 3 and s[i + n:i + n + 1] and s[i + n:i + n + 1] in b"01234567":
                n += 1
            out.append(int(s[i:i + n], 8) & 0xFF)
            i += n
        elif c == b"x" and s[i + 1:i + 2] and s[i + 1:i + 2] in HEX:
            n = 2 if s[i + 2:i + 3] and s[i + 2:i + 3] in HEX else 1
            out.append(int(s[i + 1:i + 1 + n], 16))
            i += 1 + n
        else:
            out += c
            i += 1
    return bytes(out)


def awk_equal(a, b):
    """`==` as gawk compares two values that may look numeric: as numbers when both do (NaN equal to
    NaN), else as bytes."""
    if NUMBER.fullmatch(a) and NUMBER.fullmatch(b):
        x, y = float(a), float(b)
        return x == y or (x != x and y != y)
    return a == b


def trim(s):
    return s.strip(b" \t")


def cells(line):
    return [trim(p).replace(b"\x1e", b"\\|") for p in pieces(line)]


def pieces(line):
    return line.replace(b"\\|", b"\x1e").split(b"|")[1:-1]


def id_matches(line, row_id):
    """The row's id cell equals `row_id` as gawk compares them: as numbers when both look numeric and
    the cell had no blanks around it and no `\\|` (gawk keeps an unchanged field numeric)."""
    first = pieces(line)[0]
    if first == trim(first) and b"\x1e" not in first:
        return awk_equal(first, row_id)
    return cells(line)[0] == row_id


def shown(s):
    while (k := s.find(b"\\|")) >= 0:
        s = s[:k] + b"|" + s[k + 2:]
    return s


def dirname(path):
    stripped = path.rstrip(b"/")
    if not stripped:
        return b"/" if path else b"."
    k = stripped.rfind(b"/")
    if k < 0:
        return b"."
    return stripped[:k].rstrip(b"/") or b"/"


class Table:
    """The table of a graph file: the first `| id |` line is the header, the line after it is skipped,
    and every later line starting with `|` is a row."""

    def __init__(self, path, data, row_id):
        self.lines = data.split(b"\n")
        if data.endswith(b"\n") or not data:
            self.lines.pop()
        self.ncol = self.hdr = self.last = self.found = 0
        self.names = []
        self.col = {}
        self.rows = []
        for nr, text in enumerate(self.lines, 1):
            if not self.ncol and HEADER.match(text):
                parts = text.split(b"|")
                self.ncol, self.hdr = len(parts) - 2, nr
                self.names = [trim(p) for p in parts[1:-1]]
                for i, name in enumerate(self.names):
                    self.col[name] = i
                continue
            if self.ncol and nr > self.hdr + 1 and text.startswith(b"|"):
                self.last = nr
                self.rows.append(nr)
                c = cells(text)
                if len(c) != self.ncol:
                    raise Failed(path + b": line %d has %d cells, its header %d (an unescaped | in a cell?)"
                                 % (nr, len(c), self.ncol))
                if id_matches(text, row_id):
                    self.found = nr
        if not self.ncol:
            raise Failed(b"no table header starting with | id |")
        self.row_id = row_id

    def line(self, nr):
        return self.lines[nr - 1] if nr <= len(self.lines) else b""

    def found_cells(self):
        if not self.found:
            raise Failed(b"no row: " + self.row_id)
        return cells(self.line(self.found))

    def render(self, values):
        return b"|" + b"".join(b" |" if v == b"" else b" " + v + b" |" for v in values)

    def apply(self, values, args):
        for a in args:
            eq = a.find(b"=")
            if eq < 0:
                raise Failed(b"expected col=value: " + a)
            if a[:eq] not in self.col:
                raise Failed(b"unknown column: " + a[:eq])
            values[self.col[a[:eq]]] = a[eq + 1:]

    def get(self):
        c = self.found_cells()
        return [name + b"=" + shown(value) for name, value in zip(self.names, c)]

    def list(self, args):
        for a in args:
            if a not in self.col:
                raise Failed(b"unknown column: " + a)
        out = []
        for nr in self.rows:
            c = cells(self.line(nr))
            out.append(b"\t".join([shown(c[0])] + [shown(c[self.col[a]]) for a in args]))
        return out

    def set(self, args):
        c = self.found_cells()
        self.apply(c, args)
        self.lines[self.found - 1] = self.render(c)

    def archive(self):
        self.found_cells()
        if b"dependsOn" in self.col:
            for nr in self.rows:
                if nr == self.found:
                    continue
                c = cells(self.line(nr))
                if b"status" in self.col and RETIRED.fullmatch(c[self.col[b"status"]]):
                    continue
                deps = c[self.col[b"dependsOn"]]
                for d in re.split(rb"[ ,]+", deps) if deps else []:
                    if awk_equal(d, self.row_id):
                        raise Failed(b"live row " + c[0] + b" depends on " + self.row_id)
        return self.lines.pop(self.found - 1)

    def add(self, args):
        if self.found:
            raise Failed(b"row exists: " + self.row_id)
        c = [b""] * self.ncol
        self.apply(c, args)
        at = self.last or self.hdr + 1
        if at <= len(self.lines):
            self.lines.insert(at, self.render(c))
        else:
            # A header with no separator line: the row is dropped and an empty line takes the
            # separator's place.
            self.lines.append(b"")

    def text(self):
        return b"".join(line + b"\n" for line in self.lines)


def history_state(path):
    kind = b""
    inside = False
    fence = b""
    with open(path, "rb") as f:
        lines = f.read().split(b"\n")
    for line in lines:
        m = FENCE.match(line)
        if m:
            f = m.group(1)[:1]
            if not fence:
                fence = f
            elif f == fence:
                fence = b""
            continue
        if fence:
            continue
        if line.startswith(b"## "):
            if REWORK.match(line):
                kind, inside = b"rework", True
            elif RESPEC.match(line):
                kind, inside = b"respec", True
            else:
                inside = False
            continue
        if inside and kind == b"rework" and OPEN_BOX.match(line):
            kind = b"open"
    return kind or b"none"


def rework_guard(path, data, raw_id):
    """Raises Failed unless the row's ticket allows status=rework (the module docstring's rule)."""
    lines = Table(path, data, awk_value(raw_id)).get()
    ticket = b"\n".join(line[len(b"ticket="):] for line in lines if line.startswith(b"ticket=")).rstrip(b"\n")
    refusing = raw_id + b": refusing status=rework: "
    if not ticket:
        raise Failed(refusing + b"the row has no ticket cell")
    if not os.path.isfile(dirname(path) + b"/" + ticket):
        raise Failed(refusing + b"no ticket file " + ticket)
    if history_state(dirname(path) + b"/" + ticket) not in (b"open", b"respec"):
        raise Failed(refusing + b"append a new '## Rework N' section with an unticked '- [ ]' Required fix to "
                     + ticket + b" first")


def check_args(cmd, args):
    """The row id and the col=value arguments; raises Failed on a usage error."""
    if cmd in (b"get", b"archive"):
        if len(args) != 1:
            raise Failed(b"usage: " + cmd + b" <id>")
        return args[0], []
    if cmd == b"set":
        if len(args) < 2:
            raise Failed(b"usage: set <id> col=value ...")
        return args[0], args[1:]
    if cmd == b"add":
        row_id = b""
        for a in args:
            if a.startswith(b"id="):
                row_id = a[3:]
        if not row_id:
            raise Failed(b"usage: add id=<id> col=value ...")
        return row_id, args
    if cmd == b"list":
        return b"", args
    raise Failed(b"unknown command: " + cmd)


def run(argv):
    if len(argv) < 2:
        raise Failed(b"usage: graph.py <TASK-GRAPH.md> get|set|add|list|archive ...")
    path, cmd, args = argv[0], argv[1], argv[2:]
    if not os.path.isfile(path):
        raise Failed(b"no such file: " + path)
    for a in args:
        if b"|" in a or b"\n" in a:
            raise Failed(b"value may not contain | or newline: " + a)
    row_id, rest = check_args(cmd, args)
    with open(path, "rb") as f:
        data = f.read()
    if cmd == b"set":
        want = None
        for a in rest:
            if a.startswith(b"status="):
                want = a[len(b"status="):]
        if want == b"rework":
            rework_guard(path, data, row_id)
    values = awk_value(b"".join(a + b"\x1f" for a in rest)).split(b"\x1f")[:-1]
    table = Table(path, data, awk_value(row_id))
    if cmd == b"get":
        return table.get()
    if cmd == b"list":
        return table.list(values)
    if cmd == b"set":
        table.set(values)
    elif cmd == b"add":
        table.add(values)
    else:
        header = data.split(b"\n")[table.hdr - 1:table.hdr + 1]
        row = table.archive()
        archive = dirname(path) + b"/ARCHIVE.md"
        if not os.path.isfile(archive):
            with open(archive, "wb") as f:
                f.write(ARCHIVE_HEADER + b"".join(line + b"\n" for line in header))
        with open(archive, "ab") as f:
            f.write(row + b"\n")
    with open(path, "wb") as f:
        f.write(table.text())
    return []


def main():
    try:
        out = run([os.fsencode(a) for a in sys.argv[1:]])
    except Failed as e:
        sys.stderr.buffer.write(e.args[0] + b"\n")
        return 1
    except OSError as e:
        sys.stderr.buffer.write(os.fsencode(str(e)) + b"\n")
        return 1
    sys.stdout.buffer.write(b"".join(line + b"\n" for line in out))
    return 0


if __name__ == "__main__":
    sys.exit(main())

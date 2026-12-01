r"""Reads the markdown pipe tables of the state files (TASK-GRAPH.md, ARCHIVE.md, MILESTONES.md).

Contract:
  split_row(line) -> [str]
    The cells of one table line, each stripped. A cell boundary is a `|` not preceded by a backslash;
    the line's leading and trailing boundary are dropped, and `\|` inside a cell reads as `|`.
  tables(text) -> [(header, [(line number, cells)])]
    Every table in text: a run of lines starting with `|`. Its first line is the header (cell names);
    the delimiter line (only `|`, `-`, `:`, and spaces) and lines whose cells are all empty are
    skipped. Line numbers are 1-based.
  rows(text, need=(), strict=True, first=False, where="") -> [{name: cell}]
    One dict per body row of each table whose header holds every name in need (only the first such
    table with first=True). With strict, a body row of such a table whose cell count differs from its
    header's raises TableError naming `where`, the line number, and both counts; without strict that
    row is skipped. A table whose header lacks a name in need is never checked.
  TableError(ValueError)
    A malformed row. Callers turn it into their own failure exit; none reads a malformed row as data,
    so an unescaped `|` in a cell stops the caller instead of shifting a column.
"""
import re

_BOUNDARY = re.compile(r"(?<!\\)\|")


class TableError(ValueError):
    pass


def split_row(line):
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.strip().replace("\\|", "|") for c in _BOUNDARY.split(body)]


def tables(text):
    out, cur = [], None
    for n, line in enumerate((text or "").splitlines(), 1):
        if not line.startswith("|"):
            cur = None
            continue
        cells = split_row(line)
        if cur is None:
            cur = (cells, [])
            out.append(cur)
        elif not any(cells) or set("".join(cells)) <= set("-: "):
            continue
        else:
            cur[1].append((n, cells))
    return out


def rows(text, need=(), strict=True, first=False, where=""):
    need, out = set(need), []
    for header, body in tables(text):
        if not need <= set(header):
            continue
        for n, cells in body:
            if len(cells) != len(header):
                if strict:
                    raise TableError("%sline %d has %d cells, its header %d (an unescaped | in a cell?)"
                                     % (where + ": " if where else "", n, len(cells), len(header)))
                continue
            out.append(dict(zip(header, cells)))
        if first:
            break
    return out

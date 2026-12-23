#!/usr/bin/env python3
"""Lists the test items a work tree adds or changes against a base, so the implementer's mutation record
can hold one row per item and review can check the record against the same list.
Usage: mutation-items.py <checkout> <base>
       mutation-items.py check [--skip-hash] [--skip-item <file:line>]... <checkout> <base> <report>...
Output: first an `at <sha> <hash>` line, then one line per item, `file:line kind text`, in diff order
  then untracked files, lines ascending.
  sha    HEAD of the work tree
  hash   16 hex digits over the final state of every test file that differs from the merge-base:
         the sorted (path, content) pairs, a deleted file as its path with a deletion marker. It does
         not depend on whether that state is committed, staged, or loose, and a non-test file never
         changes it, so a record built from an earlier run is stale when the hash differs. A
         directory (a submodule, a directory symlink) counts as its HEAD, link target, or a marker.
  file   path from the work tree's top level
  line   new-side line number
  kind   test | row | assertion
  text   the source line, trimmed
The items come from `git diff -U0` against the merge-base of <base> and HEAD (committed, staged, and
unstaged changes) plus every untracked, non-ignored file, which is read in full. Only test files are read: `*.test.*` and `*.spec.*`
(JS/TS), `test_*.py` and `*_test.py`, `*_test.go`, and under a `tests/`, `test/`, or `__tests__/`
directory any `.py` (Python) or `.sh`/`.bats` (shell) file. Another file under such a directory is named
on stderr as skipped and the exit stays 0. An untracked file that cannot be read is named on stderr as
skipped too; an untracked directory (a nested repo, a directory symlink) is not, and counts in `hash`
when it is named like a test file or sits under a `tests/`, `test/`, or `__tests__/` directory.
A line the diff only moves or re-indents is not an item: an added line whose trimmed text equals a
removed line of the same file is dropped, one removed line pairing with one added line at most.
A line inside a Python triple-quoted string or a JS/TS template literal is not an item.
Prints only the `at` line and exits 0 when the diff adds no item.
Exits: 0 success; 1 <checkout> is not a git work tree, <base> does not resolve, <base> and HEAD have no
merge-base, a git command failed, or a changed regular test file cannot be read (nothing on stdout);
2 usage, including an empty argument.

Check mode: dispatched when the first argument is literally `check` and at least three arguments are
given (a two-argument call is the listing, `check` being the checkout path). It runs the listing above
for <checkout> and <base>, reads the `## Mutation checks` section (to the next `## ` heading) of each
<report>, and compares. A listing with no item needs no record, so nothing is checked then.
  Reports  implementer reports of one ticket, any order. Each name ends `-<n>.md`; the newest is the
           highest <n> (numeric). Only the newest report's `at <sha> <hash>` line is read; item rows
           are read from every report, since a rework report holds only the rows it re-ran.
  Item row a table line of the section, other than the header (the line above the `|---|` separator)
           and the separator, whose first cell, trimmed and with one pair of surrounding backticks
           removed, equals an item's `file:line` exactly. A `file:line` in any other cell never makes
           a row. Its last cell is the failing line.
  Claim row a table line whose first cell is `claim`, whitespace, then an item `file:line`. It is
           never an item row and nothing else about it is checked.
  --skip-item <file:line>  (repeatable) removes the listed item whose `file:line` equals it exactly
           from the items that need a row, rows included; a skip naming no listed item is ignored.
  --skip-hash  does not compare the quoted hash with the listing's.
Output: one line per problem, nothing when clean. Problems: the newest report has no section or no
  `at` line; its hash differs from the listing's (`stale record`, unless --skip-hash); an item has
  no item row whose last cell is a failing line (`missing`, or `bad failing line` when it has rows
  but each last cell is empty, `none`, or `gap`: trimmed, case-insensitive, a trailing period ignored).
Exits: 0 clean; 1 problems, an unreadable report, or a listing failure; 2 usage, including `check`
  with no report, an empty argument, or a report name without the `-<n>.md` ending.
"""
import sys

# Run as a script, sys.path[0] is this directory; a sibling module named like a stdlib module must not shadow it.
if __name__ == "__main__":
    del sys.path[0]

import hashlib  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
from collections import Counter, namedtuple  # noqa: E402

NAME = "mutation-items.py"

Lang = namedtuple("Lang", "patterns table row row_depth closer_ends comment quotes multiline escaped")

JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts"}
TEST_DIRS = {"tests", "test", "__tests__"}

LANGS = {
    "js": Lang(
        [("test", re.compile(r"^(?:it|test)(?:\.(?:only|skip|todo|fails|concurrent|each))*[(`]")),
         ("assertion", re.compile(r"^(?:await\s+)?expect(?:\.\w+)?\("))],
        re.compile(r"\.each\s*\("), re.compile(r"^[\[{]"), 2, True, "//", ("`", '"', "'"), {"`"}, {"`", '"', "'"}),
    "py": Lang(
        [("row", re.compile(r"\bparametrize\(|\bparameterized\.expand\(|\bself\.subTest\(")),
         ("test", re.compile(r"^(?:async\s+)?def\s+test_")),
         ("assertion", re.compile(r"^assert\b|\bself\.assert\w*\("))],
        re.compile(r"\bparametrize\(|\bparameterized\.expand\("),
        re.compile(r"^(?:[(\[{]|pytest\.param\()"), 2, True, "#",
        ('"""', "'''", '"', "'"), {'"""', "'''"}, {'"""', "'''", '"', "'"}),
    "go": Lang(
        [("test", re.compile(r"^func\s+(?:\(\w+\s+\*?\w+\)\s+)?Test\w*\(")),
         ("assertion", re.compile(r"\bt\.(?:Error|Errorf|Fatal|Fatalf|Fail|FailNow)\(|^(?:require|assert)\.\w+\("))],
        re.compile(r"^(?!func\b).*(?::=|=|\bvar\b).*(?:\[\]|\bmap\[[^\]]*\])\s*(?:struct\b|\*?[\w.]+)\s*\{\s*$"),
        re.compile(r'^(?:\{|"[^"]*"\s*:\s*\{)'), 1, False, "//", ("`", '"', "'"), set(), {'"', "'"}),
    "sh": Lang(
        [("test", re.compile(r"^@test\b")),
         ("assertion", re.compile(r"^assert\w*\b"))],
        None, None, 0, False, "#", ('"', "'", "`"), set(), {'"', "'", "`"}),
}


def run_git(argv, stderr=None):
    """(exit code, stdout bytes) of git with `argv`; a git that cannot start counts as a failed command."""
    try:
        done = subprocess.run(["git", *argv], stdout=subprocess.PIPE, stderr=stderr)
    except OSError:
        return 127, b""
    return done.returncode, done.stdout


def git(top, *args):
    code, stdout = run_git(["-C", top, "-c", "core.quotepath=off", *args], subprocess.DEVNULL)
    if code:
        sys.stderr.write("%s: git %s failed\n" % (NAME, args[0]))
        sys.exit(1)
    return stdout.decode("utf-8", "replace")


def language(path):
    name = os.path.basename(path)
    ext = os.path.splitext(name)[1]
    if ext in JS_EXT and re.search(r"\.(?:test|spec)\.", name):
        return "js"
    if ext == ".py" and (name.startswith("test_") or name.endswith("_test.py")):
        return "py"
    if name.endswith("_test.go"):
        return "go"
    if TEST_DIRS & set(path.split("/")[:-1]):
        return {".py": "py", ".sh": "sh", ".bats": "sh"}.get(ext, "skip")
    return None


def parse_diff(text):
    """path -> (removed trimmed texts, [(new line, trimmed text)]) of the added lines."""
    files = {}
    path = None
    in_hunk = False
    new = 0
    for line in text.split("\n"):
        if line.startswith("diff --git "):
            path, in_hunk = None, False
        elif not in_hunk and line.startswith("+++ "):
            target = line[4:].rstrip("\t")
            path = target[2:] if target.startswith("b/") else None
            if path is not None:
                files[path] = ([], [])
        elif line.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", line)
            if m and path is not None:
                in_hunk, new = True, int(m.group(1))
        elif in_hunk and path is not None:
            if line.startswith("+"):
                files[path][1].append((new, line[1:].strip()))
                new += 1
            elif line.startswith("-"):
                files[path][0].append(line[1:].strip())
    return files


def scan(spec, text, quote):
    """(text with strings and the trailing comment blanked, the multi-line string left open or None)."""
    code = []
    i = 0
    while i < len(text):
        if quote:
            if quote in spec.escaped and text[i] == "\\":
                i += 2
            elif text.startswith(quote, i):
                code.append('""')
                i, quote = i + len(quote), None
            else:
                i += 1
        elif text.startswith(spec.comment, i):
            break
        else:
            quote = next((q for q in spec.quotes if text.startswith(q, i)), None)
            if quote:
                i += len(quote)
            else:
                code.append(text[i])
                i += 1
    return "".join(code), quote if quote in spec.multiline else None


def classify(lang, lines):
    """line number -> kind for every recognized line of a whole file."""
    spec = LANGS[lang]
    kinds = {}
    depth = 0
    in_table = False
    quote = None
    for number, raw in enumerate(lines, 1):
        text = raw.strip()
        inside_string = quote is not None
        code, quote = scan(spec, text, quote)
        started_at = depth
        if inside_string:
            pass
        elif in_table and depth == spec.row_depth and spec.row.match(text):
            kinds[number] = "row"
        else:
            for kind, pattern in spec.patterns:
                if pattern.search(text):
                    kinds[number] = kind
                    break
        if not in_table and spec.table is not None and spec.table.search(code):
            in_table, depth, started_at = True, 0, -1
        if in_table:
            depth += sum(code.count(c) for c in "([{") - sum(code.count(c) for c in ")]}")
            closes_table = spec.closer_ends and started_at == spec.row_depth and text[:1] in (")", "]", "}")
            if depth <= 0 or closes_table:
                in_table, depth = False, 0
    return kinds


def unpaired(removed, added):
    left = Counter(removed)
    kept = []
    for number, text in added:
        if left[text] > 0:
            left[text] -= 1
        else:
            kept.append((number, text))
    return kept


def directory_state(full):
    if os.path.islink(full):
        return "symlink " + os.readlink(full)
    # An uninitialized submodule dir is not its own top level, and rev-parse there would report the
    # outer repo's HEAD, which moves on every commit.
    done = subprocess.run(["git", "-C", full, "rev-parse", "--show-toplevel", "HEAD"], capture_output=True)
    lines = done.stdout.decode("utf-8", "replace").split()
    if done.returncode == 0 and len(lines) == 2 and os.path.realpath(lines[0]) == os.path.realpath(full):
        return "repo " + lines[1]
    return "directory"


def state_hash(top, paths):
    digest = hashlib.sha256()
    for path in sorted({p.rstrip("/") for p in paths if language(p) is not None}):
        full = os.path.join(top, path)
        if os.path.isdir(full):
            digest.update(path.encode() + b"\0" + directory_state(full).encode() + b"\n")
            continue
        try:
            with open(os.path.join(top, path), "rb") as f:
                body = hashlib.sha256(f.read()).hexdigest()
        except FileNotFoundError:
            body = "deleted"
        except OSError:
            sys.stderr.write("%s: cannot read %s\n" % (NAME, path))
            sys.exit(1)
        digest.update(path.encode() + b"\0" + body.encode() + b"\n")
    return digest.hexdigest()[:16]


def listing(top, base):
    """The listing's stdout without its final newline; exits 1 on a failed git command or unreadable file."""
    diff = parse_diff(git(top, "diff", "-U0", "--no-color", "--no-ext-diff", "--no-renames",
                          "--src-prefix=a/", "--dst-prefix=b/", base))
    untracked = [p for p in git(top, "ls-files", "-z", "--others", "--exclude-standard").split("\0") if p]

    changes = {path: (removed, added) for path, (removed, added) in diff.items()}
    for path in untracked:
        if os.path.isdir(os.path.join(top, path)):
            continue
        try:
            with open(os.path.join(top, path), encoding="utf-8", errors="replace") as f:
                changes[path] = ([], [(n, t.strip()) for n, t in enumerate(f.read().split("\n"), 1)])
        except OSError:
            sys.stderr.write("%s: skipped %s: unreadable\n" % (NAME, path))

    changed = [p for p in git(top, "diff", "--name-only", "-z", "--no-color", "--no-ext-diff", "--no-renames",
                              base).split("\0") if p]
    at_line = "at %s %s" % (git(top, "rev-parse", "HEAD").strip(), state_hash(top, changed + untracked))

    out = []
    for path, (removed, added) in changes.items():
        lang = language(path)
        if lang is None:
            continue
        if lang == "skip":
            sys.stderr.write("%s: skipped %s: unrecognized test file kind\n" % (NAME, path))
            continue
        try:
            with open(os.path.join(top, path), encoding="utf-8", errors="replace") as f:
                kinds = classify(lang, f.read().split("\n"))
        except OSError:
            continue
        for number, text in unpaired(removed, added):
            if number in kinds:
                out.append("%s:%d %s %s" % (path, number, kinds[number], text))
    return "\n".join([at_line] + out)


def resolve(checkout, base):
    """(work tree top, merge-base sha) for the listing; exits 1 with the listing's message when either fails."""
    code, stdout = run_git(["-C", checkout, "rev-parse", "--show-toplevel"], subprocess.DEVNULL)
    if code:
        sys.stderr.write("%s: %s is not a git work tree\n" % (NAME, checkout))
        sys.exit(1)
    top = os.fsdecode(stdout).rstrip("\n")
    code, stdout = run_git(["-C", top, "rev-parse", "--verify", "--quiet", "--end-of-options", base + "^{commit}"])
    if code:
        sys.stderr.write("%s: %s does not resolve\n" % (NAME, base))
        sys.exit(1)
    code, stdout = run_git(["-C", top, "merge-base", os.fsdecode(stdout).rstrip("\n"), "HEAD"])
    if code:
        sys.stderr.write("%s: no merge-base of %s and HEAD\n" % (NAME, base))
        sys.exit(1)
    return top, os.fsdecode(stdout).rstrip("\n")


def number(path):
    return int(re.search(r"-([0-9]+)\.md$", path).group(1))


def cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [c.strip() for c in parts[1:-1]] if line.strip().endswith("|") else [c.strip() for c in parts[1:]]


def section(path):
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
    except OSError as err:
        sys.stderr.write("%s: cannot read %s: %s\n" % (NAME, path, err.strerror))
        sys.exit(1)
    body, inside, found = [], False, False
    for line in lines:
        if re.match(r"##\s", line):
            inside = re.match(r"##\s+Mutation checks\s*$", line) is not None
            found = found or inside
        elif inside:
            body.append(line)
    return body if found else None


def rows(body):
    table = [cells(line) for line in body if line.lstrip().startswith("|")]
    separator = [bool(c) and all(re.fullmatch(r":?-+:?", x) for x in c) for c in table]
    header = {i - 1 for i, is_sep in enumerate(separator) if is_sep and i}
    return [c for i, c in enumerate(table) if not separator[i] and i not in header and c]


def first(row):
    cell = row[0]
    return cell[1:-1] if len(cell) >= 2 and cell[0] == cell[-1] == "`" else cell


def check(skip_hash, listed, skipped, reports):
    """Prints the problems of the newest report against the listing; exits 1 when there are any."""
    lines = listed.split("\n")
    at_line, items = lines[0], [line.split(" ", 1)[0] for line in lines[1:] if line]
    if not items:
        sys.exit(0)
    listed_hash = at_line.split(" ")[2]

    order = sorted(reports, key=number)
    sections = {path: section(path) for path in order}
    newest = sections[order[-1]]
    problems = []

    quoted = None
    if newest is not None:
        quoted = next((m for m in (re.search(r"\bat ([0-9a-f]{7,40}) ([0-9a-f]{16})\b", l) for l in newest) if m), None)
    if newest is None:
        problems.append("no ## Mutation checks section in %s" % order[-1])
    elif quoted is None:
        problems.append("no `at <sha> <hash>` line in the Mutation checks of %s" % order[-1])
    elif not skip_hash and quoted.group(2) != listed_hash:
        problems.append("stale record: %s quotes hash %s, the listing's is %s" % (order[-1], quoted.group(2), listed_hash))

    wanted = [i for i in items if i not in skipped]
    good, bad = set(), set()
    for body in sections.values():
        for row in rows(body or []):
            name = first(row)
            if name not in wanted:
                continue
            last = row[-1].rstrip(".").lower() if len(row) > 1 else ""
            (bad if last in ("", "none", "gap") else good).add(name)
    for item in wanted:
        if item in good:
            continue
        if item in bad:
            problems.append("%s: bad failing line (empty, none, or gap)" % item)
        else:
            problems.append("%s: missing item row" % item)
    if problems:
        print("\n".join(problems))
        sys.exit(1)


def check_usage():
    sys.stderr.write("usage: %s check [--skip-hash] [--skip-item <file:line>]... <checkout> <base> <report>...\n" % NAME)
    sys.exit(2)


def check_mode(args):
    skip_hash = False
    skipped = set()
    while args:
        if args[0] == "--skip-hash":
            skip_hash = True
            args = args[1:]
        elif args[0] == "--skip-item":
            if len(args) < 2 or not args[1]:
                check_usage()
            skipped.add(args[1])
            args = args[2:]
        else:
            break
    if len(args) < 3 or not all(args):
        check_usage()
    checkout, base, reports = args[0], args[1], args[2:]
    if not all(re.search(r"-[0-9]+\.md\Z", os.path.basename(r)) for r in reports):
        check_usage()
    top, sha = resolve(checkout, base)
    check(skip_hash, listing(top, sha).rstrip("\n"), skipped, reports)


def main(argv):
    if argv[:1] == ["check"] and len(argv) >= 3:
        return check_mode(argv[1:])
    if len(argv) != 2 or not argv[0] or not argv[1]:
        sys.stderr.write("usage: %s <checkout> <base>\n" % NAME)
        sys.exit(2)
    top, sha = resolve(*argv)
    print(listing(top, sha))


if __name__ == "__main__":
    main(sys.argv[1:])

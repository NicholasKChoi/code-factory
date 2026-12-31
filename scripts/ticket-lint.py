#!/usr/bin/env python3
"""Checks code-factory tickets against templates/ticket.md. Read-only.

Usage: ticket-lint.py [--graph <TASK-GRAPH.md>] [--invariants <INVARIANTS.md>]
                      [--spec <code repo> <ref> [--repo-md <REPO.md>]] <ticket.md | tickets-dir>...

Prints `file:line: rule: message` per problem and exits 1 when any error is found (warnings alone
exit 0). Exit 2 is usage, or, with --spec, a REPO.md `criticalPaths` that read_critical_paths rejects
(one stderr line, no lint output). With no path it prints this help to stderr. A flag without its value, or a
ticket path or --graph, --invariants, or --repo-md value that is not a readable UTF-8 file (a ticket
path may also be a directory), prints one stderr line and no lint output.
With --graph, Risk must match the ticket's graph row, and when a directory is given,
tickets whose row is integrated, superseded, or discarded (or has no row) are skipped, and
Milestone must match the row (a Feature, or a Chore in a milestone, must cover a criterion there).
With INVARIANTS.md (--invariants, else the one in the state dir above the ticket's
projects/<slug>/tickets/, else none and the check is skipped), the Invariants field (`none` included)
must name, as a case-insensitive substring, every entry whose `Paths:` globs match a backticked path in
Scope before `**Out of scope:**`; each unnamed entry is one `invariants` error.
templates/ticket.md itself (title `# <ID>:`) gets the structure checks only, not the value checks,
so it lints clean.

--spec adds the mechanical items of spec-gate's checklist (agents/spec-gate.md, Check), reading the
code at <ref> (e.g. origin/main) in the git repo <code repo>:
  path           error: a backticked file in Scope (before `**Out of scope:**`) is not at <ref> (a
                 path with `/` as written; a bare file name as any file's name), and its line does
                 not say the file is new (the word new, create, or add). State files and the state
                 dir are skipped.
  loc            warning: LOC estimate above 400 (split it unless the estimate says why it is one
                 unit); error: above 800.
  depends        error (with --graph): a Depends on id has neither a graph row nor a ticket file.
  critical-path  a Scope path is a REPO.md criticalPaths entry's path and Risk is not high: an error
                 when the entry lists no symbols (any change to the file counts), else a warning to
                 confirm the change leaves those symbols' behavior and signature alone.
  stale-number   warning: an acceptance criterion pins a `file:line` location.
  code-search    warning: an acceptance criterion proves something by searching a code file
                 (grep, rg, search); searches are only for doc and comment wording.
  review-only    warning: an acceptance criterion says a reviewer reading proves it ("checked by
                 review", "review confirms/checks/reads", "reviewer confirms/checks/reads", "by
                 reading the diff", "by reading the code"); a criterion on runnable code names a
                 test, the build, the typecheck, or lint that fails instead, and one on text no
                 test can run (a prompt, a doc, a prose-only Bug's prose) may keep it. Data held in
                 a source file (a list, a table, a set) is runnable: a test that loads it proves it,
                 and a criterion that claims such a set is complete ("covers every X") has Scope
                 fix the set's size and boundary cases so a test can assert them.
  structure-claim  warning: an acceptance criterion asserts how code is organized ("is shared with",
                 "not shared", "shares the same helper with", "imports no", "does not import",
                 "never imports", "through a private helper"); no test input tells two structures
                 apart, so Scope keeps the structure and the criterion states what a test observes.
                 "shares a file with" describes data and does not match.
  open-question  warning: Open questions is not `none`; confirm none decides main-path behavior.
  docs           error (Type: Bug): a backticked token on the Context's `Docs:` line that names a file
                 is not at <ref>; headings, tokens with spaces, and extension-less tokens are skipped.
Also with --graph only (no --spec needed):
  sibling-overlap  warning: the ticket's Scope paths (before `**Out of scope:**`; only file names count:
                 a token with a `/` and a non-empty last segment, or a bare name with a non-empty stem
                 ending in a known file extension, and none with `<`, `>`, `*`, or `$`) share a file with
                 another ticket file in the same directory whose id has a graph row with a status outside
                 integrated, superseded, and discarded, and neither ticket's Depends on reaches the other,
                 directly or through other tickets' Depends on fields. One file named with and without its
                 directory (`allow.sh`, `scripts/allow.sh`, `./allow.sh`) counts once; two different
                 directories do not match. Each pair is reported once per shared file per run.
Whether or not --spec is given, a Bug's Context needs a line starting `Docs:` (rule `docs`, warning when missing), and
`Docs: none` needs text after `none` naming the docs item to file (a warning when it has none).
With --spec, REPO.md (--repo-md, else the one in the state dir above the ticket's
projects/<slug>/tickets/) gives criticalPaths; without one, critical-path is skipped.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mdtable  # noqa: E402
import verdict  # noqa: E402

FIELDS = ["Type", "Component", "Milestone", "Priority", "Risk", "Invariants",
          "Unverified assumptions", "LOC estimate", "Depends on", "On merge", "Source"]
SECTIONS = ["Context", "Scope", "Diagrams", "Acceptance criteria", "Open questions"]
GATES = {"review", "acceptance-test", "suite", "tech-lead", "babysit", "owner", "rebase"}
DONE = {"integrated", "superseded", "discarded"}
FILE_EXTENSIONS = {"md", "sh", "py", "json", "yml", "yaml", "toml", "txt", "cfg", "ini", "js", "ts", "html", "css"}
TYPES = {"Feature", "Bug", "Chore", "Docs"}
LEGACY_TYPES = {"Task", "Sub-task"}
LEGACY_MILESTONE = "Milestone / criteria"

CODE_NOUN = r"(helper|function|logic|code|implementation|module|routine)s?"
STRUCTURE_CLAIMS = [re.compile(p, re.I) for p in (
    r"\b(is|are)\s+(not\s+)?shared\s+(with|between)\b",
    r"\bnot\s+shared\b",
    r"\bshares\s+the\s+(\w+\s+){0,2}" + CODE_NOUN + r"\s+(with|of)\b",
    r"\bimports\s+no\b",
    r"\b(does\s+not|doesn't|do\s+not|don't)\s+import\b",
    r"\bnever\s+imports\b",
    r"\bthrough\s+a\s+(private|shared)\s+helper\b",
)]
FIELD_RE = re.compile(r"^- \*\*(.+?)\*\*:\s*(.*)$")
REWORK_RE = re.compile(r"^## Rework (\d+) - (\d{4}-\d{2}-\d{2}) \(([^,()]+)(, text)?\)$")
RESPEC_RE = re.compile(r"^## Re-spec (\d+) - (\d{4}-\d{2}-\d{2})$")
TAG_RE = re.compile(r"\((rework|respec) (\d+)\)")


class Report:
    def __init__(self):
        self.errors = 0
        self.overlaps = set()

    def __call__(self, path, line, rule, msg, warn=False):
        if not warn:
            self.errors += 1
        print(f"{path}:{line}: {'warning: ' if warn else ''}{rule}: {msg}")


def ticket_id(path):
    return "-".join(os.path.basename(path).split("-")[:2]).removesuffix(".md")


def read_graph(path):
    with open(path) as f:
        return {r["id"]: r for r in mdtable.rows(f.read(), {"id"}, first=True, where=path)}


def glob_regex(glob):
    """`**` crosses `/`; `*` and `?` do not; everything else is literal."""
    out, i = [], 0
    while i < len(glob):
        if glob.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        c = glob[i]
        out.append("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c))
        i += 1
    return re.compile("".join(out))


def blank_comments(text):
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", "", m.group(0)), text, flags=re.S)


def read_invariants(path):
    """[(title, [glob regex])] for each entry that has a Paths: line."""
    entries = []
    for block in re.split(r"(?m)^## ", blank_comments(open(path).read()))[1:]:
        title, _, body = block.partition("\n")
        m = re.search(r"(?m)^Paths:\s*(.*)$", body)
        if m:
            globs = [g.strip() for g in m.group(1).split(",") if g.strip()]
            entries.append((title.strip(), [glob_regex(g) for g in globs]))
    return entries


def headings(lines):
    """(0-based index, line) of each `## ` line outside a code fence."""
    fenced = verdict.fence_map(lines)
    return [(i, l) for i, l in enumerate(lines) if not fenced[i] and l.startswith("## ")]


def section_body(lines, name):
    """(0-based index of the heading, [lines to the next heading]) of `## name`, or (None, [])."""
    heads = headings(lines)
    start = next((n for n, (_, l) in enumerate(heads) if l.strip() == f"## {name}"), None)
    if start is None:
        return None, []
    end = heads[start + 1][0] if start + 1 < len(heads) else len(lines)
    return heads[start][0], lines[heads[start][0] + 1:end]


def scope_paths(lines):
    start, body = section_body(lines, "Scope")
    if start is None:
        return []
    text = "\n".join(body).split("**Out of scope:**")[0]
    paths = []
    for tok in re.findall(r"`([^`\n]+)`", text):
        tok = re.sub(r":[\w.-]+$", "", tok)
        if " " not in tok and ("/" in tok or re.search(r"\.\w+$", tok)):
            paths.append(tok)
    return paths


def depends_on(path):
    """Ids named on the Depends on header field of a ticket file."""
    prefix = ticket_id(path).split("-")[0]
    for l in blank_comments(open(path).read()).split("\n"):
        m = FIELD_RE.match(l)
        if m and m.group(1) == "Depends on":
            return set(re.findall(r"\b%s-\d+\b" % re.escape(prefix), m.group(2)))
    return set()


def reaches(deps, start, goal):
    seen, todo = set(), [start]
    while todo:
        cur = todo.pop()
        if cur == goal:
            return True
        if cur not in seen:
            seen.add(cur)
            todo.extend(deps.get(cur, ()))
    return False


def scope_files(lines):
    """Scope paths that name a file, without a leading `./`."""
    files = set()
    for tok in scope_paths(lines):
        if re.search(r"[<>*$]", tok):
            continue
        tok = tok[2:] if tok.startswith("./") else tok
        name = tok.rsplit("/", 1)[-1]
        stem, _, ext = name.rpartition(".")
        if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):
            files.add(tok)
    return files


def shared_files(mine, theirs):
    """One name per file both sets name, with its directory when either form has one."""
    found = set()
    for a in mine:
        for b in theirs:
            if a == b or ("/" not in a and a == b.rsplit("/", 1)[-1]) or ("/" not in b and b == a.rsplit("/", 1)[-1]):
                found.add(max(a, b, key=lambda t: t.count("/")))
    return {f for f in found if "/" in f or not any(o != f and o.endswith("/" + f) for o in found)}


def sibling_overlap(path, lines, rep, graph):
    mine = ticket_id(path)
    shared_dir = os.path.dirname(os.path.abspath(path))
    files = {ticket_id(f): os.path.join(shared_dir, f) for f in sorted(os.listdir(shared_dir))
             if f.endswith(".md")}
    deps = {i: depends_on(f) for i, f in files.items()}
    paths = scope_files(lines)
    for sib, f in files.items():
        row = graph.get(sib)
        if sib == mine or row is None or row.get("status") in DONE:
            continue
        if reaches(deps, mine, sib) or reaches(deps, sib, mine):
            continue
        for shared in sorted(shared_files(paths, scope_files(blank_comments(open(f).read()).split("\n")))):
            if (frozenset((mine, sib)), shared) not in rep.overlaps:
                rep.overlaps.add((frozenset((mine, sib)), shared))
                rep(path, 1, "sibling-overlap", f"{mine} and {sib} both name `{shared}` in Scope and "
                    "neither depends on the other; set Depends on, or say in the report why they can run "
                    "in parallel", warn=True)


def find_invariants(path, explicit):
    if explicit:
        return explicit
    state = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path)))))
    found = os.path.join(state, "INVARIANTS.md")
    return found if os.path.isfile(found) else None


def find_state_file(path, name, explicit):
    if explicit:
        return explicit
    state = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path)))))
    found = os.path.join(state, name)
    return found if os.path.isfile(found) else None


QUOTED = r""""[^\s"]+"|'[^\s']+'"""
# A bare item of a one-line list may hold a `[..]` glob class, but not start with a bracket or brace.
LIST_ITEM = QUOTED + r"""|(?![\[{])(?:[^\s,'"\[\]{}]|\[[^\s,'"\[\]{}]+\])+"""
ONE_LINE_LIST = r"\[\s*(?:(?:%s)(?:\s*,\s*(?:%s))*)?\s*\]" % (LIST_ITEM, LIST_ITEM)
BLOCK_ENTRY = r"""-\s+(?:path:\s*)?(%s|(?![\[{])[^\s'"]*[^\s'":])""" % QUOTED


def read_critical_paths(path, field="criticalPaths"):
    """[(path, [symbols])] from the REPO.md list `field`. Reads `[]`, an empty quoted string, a one-line
    list of paths, and the block form (`- path:` entries with optional one-line `symbols:`, or bare
    strings). Skips blank and comment lines, and an entry's other keys (`why:`) with their continuation
    lines. Raises ValueError, naming the file, field, and text, for a second key line of the field or
    any other value or line in it."""
    def reject(text):
        raise ValueError(f"{path}: {field}: unreadable value: {text.strip()}")

    def before_comment(text):
        return re.split(r"\s#", text)[0].strip()

    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    if lines[0].rstrip() == "---":
        lines = lines[1:next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), len(lines))]
    keys = [i for i, line in enumerate(lines) if line.startswith(field + ":")]
    if not keys:
        return []
    if len(keys) > 1:
        reject(lines[keys[1]])
    value = before_comment(lines[keys[0]][len(field) + 1:])
    if value and value not in ('""', "''") and not re.fullmatch(ONE_LINE_LIST, value):
        reject(lines[keys[0]])
    entries, dash, other_key = [], None, None  # indents of the current entry and of its ignored key
    for line in lines[keys[0] + 1:]:
        if re.match(r"\w+:", line):
            break
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if value:
            reject(line)
        text, indent = before_comment(line), len(line) - len(line.lstrip())
        if re.match(r"-(\s|$)", text):
            m = re.fullmatch(BLOCK_ENTRY, text)
            if not m or not indent:
                reject(line)
            entries.append((m.group(1).strip("\"'"), []))
            dash, other_key = indent, None
        elif dash is None:
            reject(line)
        elif other_key is not None and indent > other_key:
            continue
        elif indent <= dash:
            reject(line)
        elif text.startswith("symbols:"):
            m = re.fullmatch(r"symbols:\s*\[([^\[\]]*)\]", text)
            if not m:
                reject(line)
            entries[-1][1][:] = [x.strip().strip("\"'") for x in m.group(1).split(",") if x.strip()]
            other_key = None
        elif text.startswith("path:"):
            reject(line)
        elif re.match(r"[\w-]+:(\s|$)", text):
            other_key = indent
        else:
            reject(line)
    if value.startswith("["):
        return [(item.strip("\"'"), []) for item in re.findall(LIST_ITEM, value[1:-1])]
    return entries


STATE_FILES = {"REPO.md", "CONTEXT.md", "INVARIANTS.md", "LESSONS.md", "BACKLOG.md", "spec-checklist.md",
               "PROJECT.md", "MILESTONES.md", "TASK-GRAPH.md", "QUESTIONS.md", "checkpoint.json",
               "discovery.json"}
FILE_EXT = re.compile(r"\.(md|sh|py|ts|tsx|js|jsx|mjs|json|ya?ml|toml|txt|css|html|go|rs|java|rb)$")
_trees = {}


def missing_at(repo, ref, tok):
    """True when tok names a repo file that is not at ref. A path with a `/` must exist as written;
    a bare file name must be some file's name. State files, the state dir, routes, slash commands,
    relative imports, and tokens without a file extension (identifiers such as `Scratch.run`) are
    never reported."""
    if not re.fullmatch(r"[\w.@-]+(/[\w.@-]+)*/?", tok) or tok.startswith((".", "-")):
        return False  # a route, slash command, home path, relative import, MIME type, or call
    if tok in STATE_FILES or not (FILE_EXT.search(tok) or tok.endswith("/")):
        return False
    tok = tok.rstrip("/")
    if "/" in tok:
        return subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{ref}:{tok}"],
                              capture_output=True).returncode != 0
    if not FILE_EXT.search(tok):
        return False
    if (repo, ref) not in _trees:
        out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", ref],
                             capture_output=True, text=True).stdout
        _trees[(repo, ref)] = {os.path.basename(f) for f in out.split()}
    return tok not in _trees[(repo, ref)]


def section(lines, name):
    """(first line number, [lines]) of a ## section, or (None, [])."""
    start, body = section_body(lines, name)
    if start is None:
        return None, []
    return start + 2, body


def spec_tokens(line):
    """Backticked tokens of a line that may name a file, as spec_checks checks them."""
    for tok in re.findall(r"`([^`\n]+)`", line):
        tok = re.sub(r":[\w.-]+$", "", tok)
        if not (" " in tok or "$" in tok or "<" in tok or "*" in tok):
            yield tok


def docs_line(lines):
    """(line number, text after `Docs:`) of the Context's Docs line, or None."""
    first, ctx = section(lines, "Context")
    for n, l in enumerate(ctx, first or 0):
        m = re.match(r"Docs:\s*(.*)$", l)
        if m:
            return n, m.group(1)
    return None


def spec_checks(path, lines, fields, rep, graph, spec):
    repo, ref, repo_md = spec
    first, scope = section(lines, "Scope")
    if first is not None:
        for n, l in enumerate(scope, first):
            if "**Out of scope:**" in l:
                break
            for tok in spec_tokens(l):
                if missing_at(repo, ref, tok) and not re.search(r"(?i)\b(new|create|add)", l):
                    rep(path, n, "path", f"`{tok}` does not exist at {ref}; fix the path or say it is new")
    docs = docs_line(lines) if fields.get("Type", (0, ""))[1] == "Bug" else None
    if docs:
        for tok in spec_tokens(docs[1]):
            if missing_at(repo, ref, tok):
                rep(path, docs[0], "docs", f"`{tok}` on the Docs line does not exist at {ref}")
    if "LOC estimate" in fields:
        i, v = fields["LOC estimate"]
        m = re.search(r"\d+", v.replace(",", ""))
        if m and int(m.group(0)) > 800:
            rep(path, i, "loc", f"LOC estimate {m.group(0)} is above ~800; split the ticket")
        elif m and int(m.group(0)) > 400:
            rep(path, i, "loc", f"LOC estimate {m.group(0)} is above ~400; split it unless the estimate "
                "says why it is one unit", warn=True)
    if graph is not None and "Depends on" in fields:
        i, v = fields["Depends on"]
        prefix = ticket_id(path).split("-")[0]
        tickets = os.path.dirname(os.path.abspath(path))
        for dep in re.findall(r"\b%s-\d+\b" % re.escape(prefix), v):
            archived = any(f.startswith(dep + "-") or f == dep + ".md" for f in os.listdir(tickets))
            if dep not in graph and not archived:
                rep(path, i, "depends", f"Depends on {dep}, which has no graph row")
    if repo_md and "Risk" in fields and fields["Risk"][1] != "high":
        paths = set(scope_paths(lines))
        for cp, symbols in read_critical_paths(repo_md):
            if cp in paths:
                if symbols:
                    rep(path, fields["Risk"][0], "critical-path", f"Scope touches criticalPaths file `{cp}`; "
                        f"Risk must be high if the change alters {', '.join(symbols)}", warn=True)
                else:
                    rep(path, fields["Risk"][0], "critical-path",
                        f"Scope touches criticalPaths file `{cp}`; Risk must be high")
    first, crit = section(lines, "Acceptance criteria")
    for n, l in enumerate(crit, first or 0):
        if re.search(r"`[^`\s]+\.\w+:\d+", l):
            rep(path, n, "stale-number", "criterion pins a file:line; state the behavior instead", warn=True)
        if re.search(r"(?i)\b(grep|rg|search)\b", l) and re.search(r"`[^`\s]+\.(?!md\b)\w+`", l):
            rep(path, n, "code-search", "criterion searches a code file; prove it with a test or the "
                "typecheck (searches are for doc wording)", warn=True)
        if re.search(r"(?i)\b(checked by review|review(er)? (confirms|checks|reads)|by reading the (diff|code))\b", l):
            rep(path, n, "review-only", "criterion is proven only by a reviewer reading; for runnable code "
                "name a test, the build, the typecheck, or lint that fails; a criterion on text no test "
                "can run (a prompt, a doc, a prose-only Bug's prose) may keep its review-checked form; "
                "data held in a source file (a list, a table, a set) is runnable and needs a test that "
                "loads it, and a criterion claiming such a set is complete (\"covers every X\") has "
                "Scope fix the set's size and boundary cases so a test can assert them",
                warn=True)
        if any(r.search(l) for r in STRUCTURE_CLAIMS):
            rep(path, n, "structure-claim", "criterion describes how code is organized, which no test "
                "input can tell apart; keep the structure in Scope and state what a test observes "
                "(outputs that agree on a table of inputs; a module that loads with a forbidden import "
                "made to throw)", warn=True)
    first, oq = section(lines, "Open questions")
    if first is not None and "\n".join(oq).strip().lower() not in ("none", "none."):
        rep(path, first - 1, "open-question", "Open questions is not none; confirm none decides "
            "main-path behavior", warn=True)


def lint(path, rep, graph, invariants=None, spec=None):
    # Blank out HTML comments (template guidance), keeping line numbers.
    raw = blank_comments(open(path).read())
    lines = raw.split("\n")
    template = lines[0].startswith("# <ID>")
    h2 = [(i + 1, l) for i, l in headings(lines)]
    first_h2 = h2[0][0] if h2 else len(lines) + 1

    # Header fields; an indented line continues the field above it.
    fields, order = {}, []
    for i, l in enumerate(lines[:first_h2 - 1], 1):
        m = FIELD_RE.match(l)
        if m:
            name = m.group(1)
            fields[name] = (i, m.group(2))
            order.append(name)
        elif l.startswith("  ") and order:
            n = order[-1]
            fields[n] = (fields[n][0], fields[n][1] + " " + l.strip())
    # Drop HTML comments (the template's guidance) from field values.
    fields = {n: (i, re.sub(r"<!--.*?(-->|$)", "", v).strip()) for n, (i, v) in fields.items()}
    legacy = LEGACY_MILESTONE in fields and "Milestone" not in fields
    if legacy:
        rep(path, fields[LEGACY_MILESTONE][0], "milestone", f"legacy **{LEGACY_MILESTONE}**; "
            "write **Milestone**: <id or none>; the criteria go in the graph row", warn=True)
    for name in FIELDS:
        if name not in fields and not (legacy and name == "Milestone"):
            rep(path, 1, "field", f"missing **{name}**")
    known = [n for n in order if n in FIELDS]
    if known != [n for n in FIELDS if n in known]:
        rep(path, 1, "field-order", "header fields are out of template order", warn=True)
    for name in order:
        if name not in FIELDS and name != LEGACY_MILESTONE:
            rep(path, fields[name][0], "field", f"unknown header field **{name}**", warn=True)
        elif TAG_RE.search(fields[name][1]):
            rep(path, fields[name][0], "tag", f"(rework|respec N) tag on header field {name}; "
                "tags go on criteria only")
    if "Risk" in fields and not template:
        i, v = fields["Risk"]
        if v not in ("low", "standard", "high"):
            rep(path, i, "risk", f"Risk is {v!r}; must be exactly low, standard, or high")
        row = (graph or {}).get(ticket_id(path))
        if row and row.get("risk") and row["risk"] != v:
            rep(path, i, "risk", f"Risk {v!r} disagrees with the graph row ({row['risk']!r})")
    typ = fields.get("Type", (1, ""))[1]
    if "Type" in fields and not template:
        i = fields["Type"][0]
        if typ in LEGACY_TYPES:
            rep(path, i, "type", f"legacy Type {typ!r}; use Feature, Bug, Chore, or Docs", warn=True)
        elif typ not in TYPES:
            rep(path, i, "type", f"Type is {typ!r}; must be exactly Feature, Bug, Chore, or Docs")
    if "Milestone" in fields and not template:
        i, v = fields["Milestone"]
        if not v or re.search(r"[\s,/]", v):
            rep(path, i, "milestone", f"Milestone is {v!r}; write one milestone id or `none`")
        elif typ == "Feature" and v == "none":
            rep(path, i, "milestone", "a Feature names its milestone; bugs and chores are standalone tickets")
        elif typ == "Bug" and v != "none":
            rep(path, i, "milestone", "a Bug is a standalone ticket; write `none`")
        row = (graph or {}).get(ticket_id(path))
        if row and row.get("milestone") and row["milestone"] != v:
            rep(path, i, "milestone", f"Milestone {v!r} disagrees with the graph row "
                f"({row['milestone']!r})")
        elif row and v != "none" and row.get("criteria", "none") in ("", "none"):
            rep(path, i, "milestone", f"the graph row covers no criterion of {v}; a ticket in a "
                "milestone covers one, otherwise it is a standalone ticket (`none`)")
    if typ == "Bug" and not template:
        docs = docs_line(lines)
        if docs is None:
            rep(path, 1, "docs", "a Bug's Context ends with a `Docs:` line linking the docs that cover "
                "the feature, or `Docs: none` and the docs item to file", warn=True)
        elif re.match(r"none\b", docs[1], re.I) and not docs[1][4:].strip():
            rep(path, docs[0], "docs", "`Docs: none` needs the docs item to file after `none`", warn=True)
    if "Invariants" in fields and not template:
        line, value = fields["Invariants"]
        source = find_invariants(path, invariants)
        entries = read_invariants(source) if source else []
        sps = scope_paths(lines)
        for title, gs in entries:
            hit = next((sp for sp in sps if any(g.fullmatch(sp) for g in gs)), None)
            if hit and title.lower() not in value.lower():
                rep(path, line, "invariants",
                    f"Invariants does not name {title!r}, which guards Scope path `{hit}`; list it")
    if "On merge" in fields:
        i, v = fields["On merge"]
        if not v:
            rep(path, i, "on-merge", "On merge is empty; write `none`")
        elif v != "none" and re.match(r"(?i)none\b", v):
            rep(path, i, "on-merge", "On merge is `none` followed by prose; write exactly `none`, "
                "or list the updates as `; `-separated items")

    # Core sections once each, in order; after them only history sections.
    names = [l[3:].strip() for _, l in h2]
    for s in SECTIONS:
        n = names.count(s)
        if n != 1:
            rep(path, 1, "section", f"## {s} appears {n} times; must appear once")
    core = [(i, l[3:].strip()) for i, l in h2 if l[3:].strip() in SECTIONS]
    seen = [n for _, n in core]
    if seen != [s for s in SECTIONS if s in seen]:
        rep(path, core[0][0] if core else 1, "section-order", "core sections out of template order")
    oq_line = next((i for i, n in core if n == "Open questions"), None)

    counts = {"rework": 0, "respec": 0}
    last_date = None
    for idx, (i, l) in enumerate(h2):
        if l[3:].strip() in SECTIONS:
            continue
        end = h2[idx + 1][0] - 1 if idx + 1 < len(h2) else len(lines)
        body = lines[i:end]
        rw, rs = REWORK_RE.match(l), RESPEC_RE.match(l)
        if oq_line is None or i < oq_line or not (rw or rs):
            rep(path, i, "section", f"{l!r} is not a template section; history sections are "
                "`## Rework N - <date> (<gate>)` or `## Re-spec N - <date>`, after Open questions")
            continue
        kind = "rework" if rw else "respec"
        m = rw or rs
        counts[kind] += 1
        if int(m.group(1)) != counts[kind]:
            rep(path, i, "numbering", f"{kind} section numbered {m.group(1)}, expected "
                f"{counts[kind]} (sections run 1, 2, 3 oldest first)")
        if last_date and m.group(2) < last_date:
            rep(path, i, "order", "history date goes backwards; append sections oldest first")
        last_date = m.group(2)
        if rw:
            if rw.group(3) not in GATES:
                rep(path, i, "gate", f"Rework gate {rw.group(3)!r} is not one of "
                    + ", ".join(sorted(GATES)))
            if not any(re.match(r"\s*- \[[ xX]\]", b) for b in body):
                rep(path, i, "rework", "Rework section has no Required-fixes checklist")
        else:
            bullets = sum(1 for b in body if b.startswith("- "))
            if bullets > 3:
                rep(path, i, "respec", f"Re-spec section has {bullets} bullets; at most 3")

    # Tags point at existing sections.
    hist = [i for i, l in h2 if REWORK_RE.match(l) or RESPEC_RE.match(l)]
    hist_start = min(hist) if hist else len(lines) + 1
    for i, l in enumerate(lines[:hist_start - 1], 1):
        for kind, n in TAG_RE.findall(l):
            if not 1 <= int(n) <= counts[kind]:
                rep(path, i, "tag", f"({kind} {n}) has no matching section "
                    f"({counts[kind]} {kind} section(s))")

    # Open questions: none, or owner/designer bullets; never answers.
    if oq_line:
        nxt = [i for i, _ in h2 if i > oq_line]
        stop = nxt[0] - 1 if nxt else len(lines)
        body = [(j, b) for j, b in enumerate(lines[oq_line:stop], oq_line + 1)
                if b.strip() and not b.lstrip().startswith("<!--")]
        text = " ".join(b.strip() for _, b in body)
        if not body:
            rep(path, oq_line, "open-questions", "Open questions is empty; write `none`")
        elif text != "none":
            for j, b in body:
                if b.startswith("- ") and not re.match(r"- \*{0,2}(owner|designer)\*{0,2}:", b):
                    rep(path, j, "open-questions", "question bullet must start with "
                        "`owner:` or `designer:`")
            if re.search(r"(?i)\b(resolved|answered|decided)\b", text):
                rep(path, oq_line, "open-questions", "an answer is recorded in Open questions; "
                    "fold it into Scope and Acceptance criteria and delete the question")

    if graph is not None and not template:
        sibling_overlap(path, lines, rep, graph)

    if spec and not template:
        repo, ref, repo_md = spec
        spec_checks(path, lines, fields, rep, graph,
                    (repo, ref, find_state_file(path, "REPO.md", repo_md)))


def unreadable(arg, allow_dir):
    """Reason `arg` cannot be read as a text file (or listed, when a directory is allowed), else None."""
    try:
        if allow_dir and os.path.isdir(arg):
            os.listdir(arg)
        else:
            with open(arg, encoding="utf-8") as f:
                f.read()
    except UnicodeDecodeError:
        return f"{arg}: not valid UTF-8 text"
    except OSError as e:
        return f"{arg}: {e.strerror}"
    return None


def main(argv):
    paths = []
    flags = {"--graph": 1, "--invariants": 1, "--spec": 2, "--repo-md": 1}
    vals = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        if a in flags:
            n = flags[a]
            if i + n >= len(argv):
                print(f"ticket-lint: {a} needs a value", file=sys.stderr)
                return 2
            vals[a] = argv[i + 1:i + 1 + n]
            i += n
        else:
            paths.append(a)
        i += 1
    graph_path = vals.get("--graph", [None])[0]
    invariants = vals.get("--invariants", [None])[0]
    repo_md = vals.get("--repo-md", [None])[0]
    spec = tuple(vals["--spec"]) if "--spec" in vals else None
    checks = [(flag, v[0]) for flag, v in vals.items() if flag != "--spec"]
    checks += [("path", p) for p in paths]
    for kind, arg in checks:
        why = unreadable(arg, kind == "path")
        if why:
            print(f"ticket-lint: {why}" + (f" ({kind})" if kind != "path" else ""), file=sys.stderr)
            return 2
    try:
        graph = read_graph(graph_path) if graph_path else None
    except mdtable.TableError as e:
        print(f"ticket-lint: {e} (--graph)", file=sys.stderr)
        return 2
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    spec = spec + (repo_md,) if spec else None
    tickets = []
    for p in paths:
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if not f.endswith(".md"):
                    continue
                if graph is not None:
                    row = graph.get(ticket_id(f))
                    if row is None or row.get("status") in DONE:
                        continue
                tickets.append(os.path.join(p, f))
        else:
            tickets.append(p)
    if spec:
        # Before any ticket is linted, so a rejected list leaves stdout empty.
        try:
            for found in sorted({find_state_file(t, "REPO.md", repo_md) for t in tickets} - {None}):
                read_critical_paths(found)
        except (OSError, ValueError) as e:
            print(f"ticket-lint: {e}", file=sys.stderr)
            return 2
    rep = Report()
    for t in tickets:
        lint(t, rep, graph, invariants, spec)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

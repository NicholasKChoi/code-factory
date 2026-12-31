#!/usr/bin/env python3
"""Decides whether a reviewed task runs acceptance-test or skips it (manage.md Gate order). Stdlib only.
Run by the manager as a command; run-pass.py imports it by path.

Usage: gate-skip.py <PROJECT_DIR> <id> <checkout> <base>
  PROJECT_DIR  absolute path of the project state dir; FACTORY_DIR is its grandparent.
  id           the task's TASK-GRAPH.md row; its `ticket` cell names the ticket file.
  checkout     the task checkout, a git work tree holding the row's branchTip.
  base         the ref the task branches from there, normally origin/<baseBranch>.
Stdout: `acceptance: skip <reason>` or `acceptance: run <reason>`, exit 0. Exit 2, nothing on stdout,
the reason on stderr: a usage error, no row for <id>, no ticket file, an unreadable TASK-GRAPH.md or
REPO.md, <checkout> not a git work tree, <base> not a commit there, the row's branchTip empty or not
a commit in <checkout>, or a failed diff.

Inputs: REPO.md `acceptanceGate`, `all` (also when absent or empty) or `high`; any other value is an
exit 2. The row's risk and branchTip; the ticket's `- **Type**:` line and its `## Acceptance criteria`
items (each `- ` line with the lines up to the next one); REPO.md `acceptanceHarness` and
`commands.acceptance` (the two-space `  acceptance:` line under `commands:`); and the changed paths of
`git -C <checkout> diff --no-renames --name-only <base>...<branchTip>`. The diff is taken to
branchTip, never to the checkout's HEAD, which can sit at another commit. A rename lists its old and
its new path.

The spec pattern is the first whitespace-separated token of acceptanceHarness, backticks and a
trailing `:` dropped, each `<...>` read as one or more non-`/` characters. A token with no `/` gives
no pattern. The harness files are the other tokens of acceptanceHarness that hold a `/`, with
backticks, quotes, brackets, and trailing punctuation stripped.

The first rule that holds decides; rules 6 to 8 need a non-empty diff in which every path qualifies:
  1. skip no-harness       acceptanceHarness and commands.acceptance are both empty
  -  acceptanceGate `high`, the row's risk `low` or `standard`: `run criteria` when rule 3 holds, else
     `skip not-high`; the rules below are not read. CI runs the specs then, and the implementer writes them.
  -  run default           there is no spec pattern (the script cannot tell a spec from another file)
  2. run spec-added        a changed path, as a whole path, matches the spec pattern
  3. run criteria          a criteria item holds a string the spec pattern matches, or the phrase
                           `acceptance test` or `acceptance spec` (any case)
  4. skip low              the row's risk is `low`
  5. skip chore            the ticket's Type is Chore
  6. skip docs-only        every changed path ends in `.md` or starts `docs/`
  7. skip unit-tests-only  every changed path is a unit test file: its basename starts `test_`, ends
                           `_test.<ext>`, or holds `.test.` or `.spec.`, or a directory is `test`,
                           `tests`, or `__tests__` (none is a spec, by rule 2)
  8. skip harness          every changed path is a harness file
  9. run default
A comment-only code diff is not detected: it runs.

Importable: decide(project, rid, checkout, base) -> (word, reason); raises GateError on every exit-2
condition.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import mdtable  # noqa: E402
import model  # noqa: E402
import state  # noqa: E402

USAGE = "usage: gate-skip.py <PROJECT_DIR> <id> <checkout> <base>"
TYPE_LINE = re.compile(r"(?m)^- \*\*Type\*\*: *(\S+)")
PHRASE = re.compile(r"acceptance (test|spec)", re.I)
UNIT_NAME = re.compile(r"^test_|_test\.[^./]+$|\.test\.|\.spec\.")
UNIT_DIRS = {"test", "tests", "__tests__"}


class GateError(Exception):
    pass


def harness_config(factory):
    try:
        fields, lines = model.read_fields(os.path.join(factory, "REPO.md"))
    except OSError as e:
        raise GateError(f"cannot read REPO.md: {e}")
    harness = fields.get("acceptanceHarness", ("", 0))[0]
    command = ""
    if "commands" in fields:
        for line in lines[fields["commands"][1] + 1:]:
            if line.strip() and not line.startswith(" "):
                break
            m = re.match(r"^  acceptance:(?:\s(.*))?$", line)
            if m:
                command = model.unquote(model.strip_comment(m.group(1) or ""))
                break
    gate = fields.get("acceptanceGate", ("", 0))[0] or "all"
    if gate not in ("all", "high"):
        raise GateError(f"REPO.md acceptanceGate must be all or high, not {gate!r}")
    return harness, command, gate


def spec_pattern(harness):
    tokens = harness.split()
    first = tokens[0].strip("`").rstrip(":").strip("`") if tokens else ""
    if "/" not in first:
        return None, set()
    regex = re.compile("[^/]+".join(re.escape(p) for p in re.split(r"<[^>]*>", first)))
    files = set()
    for tok in tokens[1:]:
        name = tok.strip("`'\"()[]").rstrip(".,;:)`'\"")
        if "/" in name and name != first:
            files.add(name)
    return regex, files


def git(checkout, *args):
    p = subprocess.run(["git", "-C", checkout, *args], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout


def changed_paths(checkout, base, tip):
    code, out = git(checkout, "rev-parse", "--is-inside-work-tree")
    if code != 0 or out.strip() != "true":
        raise GateError(f"not a git work tree: {checkout}")
    if git(checkout, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")[0] != 0:
        raise GateError(f"base is not a commit in the checkout: {base}")
    if not tip or git(checkout, "cat-file", "-e", f"{tip}^{{commit}}")[0] != 0:
        raise GateError(f"branchTip is not a commit in the checkout: {tip or '(empty)'}")
    code, out = git(checkout, "diff", "--no-renames", "--name-only", "-z", f"{base}...{tip}")
    if code != 0:
        raise GateError(f"git diff {base}...{tip} failed")
    return [p for p in out.split("\0") if p]


def criteria(text):
    items, inside = [], False
    for line in text.split("\n"):
        if line.startswith("## "):
            inside = line.rstrip() == "## Acceptance criteria"
        elif inside and line.startswith("- "):
            items.append(line)
        elif inside and items and line.strip():
            items[-1] += "\n" + line
    return items


def is_unit_test(path):
    parts = path.split("/")
    return bool(UNIT_NAME.search(parts[-1])) or any(d in UNIT_DIRS for d in parts[:-1])


def every(paths, rule):
    return bool(paths) and all(rule(p) for p in paths)


def read_row(project, rid):
    try:
        _, rows = state.graph(project)
    except (mdtable.TableError, state.StateError) as e:
        raise GateError(str(e))
    row = next((r for r in rows if r["id"] == rid), None)
    if row is None:
        raise GateError(f"no row: {rid}")
    try:
        with open(os.path.join(project, row.get("ticket", "")), encoding="utf-8") as f:
            return row, f.read()
    except OSError as e:
        raise GateError(f"cannot read the ticket of {rid}: {e}")


def asks_for_spec(ticket, pattern):
    return any((pattern and pattern.search(item)) or PHRASE.search(item) for item in criteria(ticket))


def decide(project, rid, checkout, base):
    row, ticket = read_row(project, rid)
    harness, command, gate = harness_config(os.path.dirname(os.path.dirname(project)))
    paths = changed_paths(checkout, base, row.get("branchTip", ""))
    if not harness and not command:
        return "skip", "no-harness"
    pattern, harness_files = spec_pattern(harness)
    if gate == "high" and row.get("risk") in ("low", "standard"):
        return ("run", "criteria") if asks_for_spec(ticket, pattern) else ("skip", "not-high")
    if pattern is None:
        return "run", "default"
    if any(pattern.fullmatch(p) for p in paths):
        return "run", "spec-added"
    if asks_for_spec(ticket, pattern):
        return "run", "criteria"
    if row.get("risk") == "low":
        return "skip", "low"
    m = TYPE_LINE.search(ticket)
    if m and m.group(1) == "Chore":
        return "skip", "chore"
    if every(paths, lambda p: p.endswith(".md") or p.startswith("docs/")):
        return "skip", "docs-only"
    if every(paths, is_unit_test):
        return "skip", "unit-tests-only"
    if every(paths, lambda p: p in harness_files):
        return "skip", "harness"
    return "run", "default"


def main(argv):
    if len(argv) != 4 or not all(argv):
        print(USAGE, file=sys.stderr)
        return 2
    project, rid, checkout, base = argv
    if not os.path.isabs(project) or not os.path.isdir(project):
        print(f"gate-skip.py: PROJECT_DIR is not an absolute directory path: {project}", file=sys.stderr)
        return 2
    try:
        word, reason = decide(project, rid, checkout, base)
    except GateError as e:
        print(f"gate-skip.py: {e}", file=sys.stderr)
        return 2
    print(f"acceptance: {word} {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

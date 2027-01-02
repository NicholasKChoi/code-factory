#!/usr/bin/env python3
"""Applies the answered QUESTIONS.md items whose effect is fixed, so no manager session starts for them.
Stdlib only. drive-loop.py runs it before each pick under `passDriver: script`; run-pass.py imports it.

Usage: answers.py <PROJECT_DIR>      the caller holds the manager lock; FACTORY_DIR is the grandparent

An item is applied only when its answer is one of its own options, as the option's whole text
(`A) Done: checked`, what a tap on Discord records) or its bare letter (`A`). Any other answer is prose
for a manager. The option's label is its text before the first `:`, or else before the first ` (`, in
lower case. In order, the first that fits:
  `backlog: <digest>` (board.py add backlog=<line>): the one BACKLOG.md item with that digest, when it has
    no tag. Label `standalone bug`, `standalone chore`, `debug`, `milestone`, or `docs`: `(<label>)` goes at
    the item's start; after a standalone tag also `Priority: <p>.` when `recommendation:` names one as
    `Priority <p>` or `<p> priority`, unless the item states a `Priority:`. Label `drop`: the item goes.
  `criterion: <M1.2>`, label `done`: that MILESTONES.md row, one that is not of kind `code`, gets status `done`.
  neither field, kind `handoff`, label `done`: nothing but the deletion below. Only when `blocks` is empty or
    `none`, there is no `retro`, and the question names no exit criterion (`M1.2`).
Then the item is deleted, under the board lock the answer was read under, so a later reply is never lost.
An item that checkpoint.json, design-ahead.json, or a reports/*-rca.md names is left: that work resumes on
its answer. Everything left stays on the board as it was, for a manager (references/manage/questions.md,
Owner answers).

Stdout: `answer: <Q> -> <what it did>` per item applied, `issue: <text>` per failure; nothing with no board.
When it applied any, BACKLOG.md, MILESTONES.md, and QUESTIONS.md are committed, and pushed with REPO.md
`pushState: true`. Exit 0; 1 after an `issue:` line; 2 usage.
Importable: run(project) -> (lines, ok).
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
for _path in (HERE, os.path.join(os.path.dirname(HERE), "bot")):
    if _path not in sys.path:
        sys.path.insert(0, _path)
import backlog  # noqa: E402
import board  # noqa: E402
import mdtable  # noqa: E402
import newticket  # noqa: E402
import plugin  # noqa: E402
import sync  # noqa: E402

TAGS = ("standalone bug", "standalone chore", "debug", "milestone", "docs")
LEVEL = r"(blocker|high|medium|low)"
PRIORITY = re.compile(r"\bpriority:? %s\b|\b%s priority\b" % (LEVEL, LEVEL), re.I)
CRITERION = re.compile(r"\bM\d+\.\w+")


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def label(item):
    """The chosen option's label, or None when the answer is not exactly one of the options."""
    for letter, text in sync.options(item):
        if item.answer in (letter, f"{letter})", f"{letter}) {text}"):
            head = text.split(":", 1)[0] if ":" in text else text.split(" (", 1)[0]
            return head.strip().lower()
    return None


def tag_item(factory, item, choice):
    if choice != "drop" and choice not in TAGS:
        return None
    found = [text for _, text in backlog.blocks(factory)
             if backlog.tag(text) == "none" and board.digest(text) == item.fields["backlog"]]
    if len(found) != 1:
        return None
    old = found[0]
    if choice == "drop":
        return "dropped from BACKLOG.md" if newticket.replace(factory, old) else None
    mark = f"({choice}) "
    level = PRIORITY.search(item.fields.get("recommendation", ""))
    if choice.startswith("standalone") and level and "Priority:" not in old:
        mark += f"Priority: {(level.group(1) or level.group(2)).lower()}. "
    return f"BACKLOG.md item tagged {mark.strip().rstrip('.')}" if newticket.replace(
        factory, old, "- " + mark + old[2:].lstrip()) else None


def close_criterion(project, cid, choice):
    """Sets the row's status, by its column, leaving the rest of the line as it is."""
    if choice != "done":
        return None
    path, column, at = os.path.join(project, "MILESTONES.md"), None, []
    lines = read(path).split("\n")
    for n, line in enumerate(lines):
        if not line.startswith("|"):
            column = None
            continue
        cells = mdtable.split_row(line)
        if {"id", "kind", "status"} <= set(cells):
            column = cells.index("id"), cells.index("kind"), cells.index("status"), len(cells)
        elif column and len(cells) == column[3] and cells[column[0]] == cid:
            at.append((n, cells[column[1]], column[2] + 1))
    if len(at) != 1 or at[0][1] not in ("ops", "evidence"):
        return None
    n, _, cell = at[0]
    raw = re.split(r"(?<!\\)\|", lines[n])
    raw[cell] = " done "
    lines[n] = "|".join(raw)
    write(path, "\n".join(lines))
    return f"MILESTONES.md {cid} done"


def write(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".answers-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, os.stat(path).st_mode & 0o777)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def act(project, item):
    """Does what the answer says and returns it in words; None, with nothing changed, when a manager must."""
    choice, f = label(item), item.fields
    if choice is None:
        return None
    if f.get("backlog"):
        return tag_item(os.path.dirname(os.path.dirname(project)), item, choice)
    if f.get("criterion"):
        return close_criterion(project, f["criterion"], choice)
    if (f.get("kind") == "handoff" and choice == "done" and f.get("blocks", "").lower() in ("", "none")
            and not f.get("retro") and not CRITERION.search(item.question)):
        return "done, deleted"
    return None


def resumed(project):
    """The ids of the questions that recorded work resumes on."""
    paths = [os.path.join(project, n) for n in ("checkpoint.json", "design-ahead.json")]
    paths += glob.glob(os.path.join(glob.escape(project), "reports", "*-rca.md"))
    return {q for p in paths for q in re.findall(r"\bQ\d+\b", read(p))}


def apply_one(project, path, qid):
    def fn(b):
        item = b.get(qid)
        if item is None or not item.answer:
            return None
        did = act(project, item)
        if did:
            board.delete(b, qid)
        return did
    return board.update(path, fn)


def commit(project, lines):
    factory = os.path.dirname(os.path.dirname(project))
    paths = [p for p in (os.path.join(factory, "BACKLOG.md"), os.path.join(project, "MILESTONES.md"),
                         os.path.join(project, "QUESTIONS.md")) if os.path.exists(p)]
    done = ", ".join(line.split()[1] for line in lines)

    def git(*args):
        p = subprocess.run(["git", "-C", factory, *args], capture_output=True, text=True)
        if p.returncode != 0:
            raise OSError(f"git {args[0]}: {(p.stderr or p.stdout).strip()}")
    git("add", "--", *paths)
    git("commit", "-q", "-m", f"code-factory: apply owner answers {done}", "--", *paths)
    if re.search(r"(?m)^pushState: *true\b", read(os.path.join(factory, "REPO.md"))):
        p = subprocess.run(plugin.script_cmd("push", "--project", project, factory, "HEAD"),
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise OSError(f"state push failed (exit {p.returncode})")


def run(project):
    project = os.path.realpath(project)
    path, lines, issues = os.path.join(project, "QUESTIONS.md"), [], []
    try:
        ids = [i.id for i in board.parse(read(path)).items if i.answer]
        skip = resumed(project) if ids else set()
        for qid in ids:
            if qid not in skip:
                did = apply_one(project, path, qid)
                if did:
                    lines.append(f"answer: {qid} -> {did}")
    except (OSError, ValueError) as e:
        issues.append(f"issue: answers.py: {' '.join(str(e).split())}")
    if lines:
        try:
            commit(project, lines)
        except OSError as e:
            issues.append(f"issue: answers.py: {' '.join(str(e).split())}")
    return lines + issues, not issues


def main(argv):
    if len(argv) != 1 or not os.path.isdir(argv[0]):
        print("usage: answers.py <PROJECT_DIR>", file=sys.stderr)
        return 2
    lines, ok = run(argv[0])
    for line in lines:
        print(line)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

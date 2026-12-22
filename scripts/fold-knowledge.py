#!/usr/bin/env python3
"""Folds per-project knowledge files into the repo layer of a code-factory state dir.
Usage: fold-knowledge.py <FACTORY_DIR>
For each projects/<slug>/: INVARIANTS.md, spec-checklist.md, and LESSONS.md move to the state dir
root (appended under a `<!-- from project <slug> -->` marker when the root file exists). CONTEXT.md
is split: Component model, Key surfaces, and Design docs go to the root CONTEXT.md; every other
section (Purpose, Decisions, Open questions, Out of scope, ...) is appended to PROJECT.md.
Idempotent; stages and commits nothing. Prints each changed path, then the follow-ups to do by hand.
Exits 1 on a missing or empty argument, or a directory with no projects/.
"""
import os, re, sys

if len(sys.argv) < 2 or not sys.argv[1]:
    print("usage: fold-knowledge.py <FACTORY_DIR>", file=sys.stderr)
    sys.exit(1)
root = sys.argv[1]
if not os.path.isdir(os.path.join(root, "projects")):
    print(f"no projects/ under {root}", file=sys.stderr)
    sys.exit(1)

TITLES = {"INVARIANTS.md": "Invariants", "spec-checklist.md": "Spec-review checklist",
          "LESSONS.md": "Repo lessons", "CONTEXT.md": "Context"}
REPO_SECTIONS = {"component model", "key surfaces", "design docs"}
changed = []


def read(p):
    with open(p) as f:
        return f.read()


def body(text):
    """Text without its leading H1 line."""
    return re.sub(r"\A\s*# [^\n]*\n", "", text).strip()


def empty(text):
    """True when only headings and HTML comments remain."""
    t = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return not any(l.strip() and not l.lstrip().startswith("#") and not set(l.strip()) <= set("|-: ")
                   for l in t.splitlines())


def append_root(name, slug, text):
    if empty(text):
        return
    dest = os.path.join(root, name)
    if os.path.exists(dest):
        cur = read(dest).rstrip("\n")
        out = f"{cur}\n\n<!-- from project {slug} -->\n\n{text}\n"
    else:
        out = f"# {TITLES[name]}\n\n<!-- from project {slug} -->\n\n{text}\n"
    with open(dest, "w") as f:
        f.write(out)
    changed.append(dest)


for slug in sorted(os.listdir(os.path.join(root, "projects"))):
    pdir = os.path.join(root, "projects", slug)
    if not os.path.isdir(pdir):
        continue
    for name in ("INVARIANTS.md", "spec-checklist.md", "LESSONS.md"):
        src = os.path.join(pdir, name)
        if os.path.exists(src):
            append_root(name, slug, body(read(src)))
            os.unlink(src)
            changed.append(src)
    src = os.path.join(pdir, "CONTEXT.md")
    if os.path.exists(src):
        parts = re.split(r"(?m)^(?=## )", body(read(src)))
        repo, proj = [], []
        for part in parts:
            if not part.strip():
                continue
            head = part.splitlines()[0][3:].strip().lower() if part.startswith("## ") else ""
            (repo if head in REPO_SECTIONS else proj).append(part.strip())
        append_root("CONTEXT.md", slug, "\n\n".join(p for p in repo if not empty(p.split("\n", 1)[-1])))
        kept = [p for p in proj if not empty(p.split("\n", 1)[-1])]
        if kept:
            pm = os.path.join(pdir, "PROJECT.md")
            cur = read(pm).rstrip("\n") if os.path.exists(pm) else ""
            with open(pm, "w") as f:
                f.write(f"{cur}\n\n<!-- from CONTEXT.md -->\n\n" + "\n\n".join(kept) + "\n")
            changed.append(pm)
        os.unlink(src)
        changed.append(src)

if not changed:
    print("nothing to fold")
    sys.exit(0)
for p in dict.fromkeys(changed):
    print("changed:", os.path.relpath(p, root))
print("""
by hand:
- move repo-wide lines from PROJECT.md Out of scope to CONTEXT.md Out of scope
- add a `Paths:` line to each INVARIANTS.md, spec-checklist.md, and LESSONS.md entry tied to some code
- add a `Retire when:` line to each LESSONS.md entry
- merge duplicate headings and intros left at each `<!-- from project ... -->` marker""")

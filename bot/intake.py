"""Files owner-reported work from chat into a repo's BACKLOG.md, where its pipeline picks it up.

Used by the Discord slash commands (/bug, /chore, /docs). Each item is one tagged bullet
(manage.md Backlog intake); the manager commits it with its next state commit.
"""
import os
import re
import tempfile
import time

import board

KINDS = {
    "bug": ("standalone bug", "Something the owner sees is wrong and the cause is plain"),
    "chore": ("standalone chore", "Work that changes no behavior the owner sees"),
    "docs": ("docs", "A doc that is missing or no longer matches the code"),
}
HEADING = "# Backlog\n"


def factory_of(project):
    """The state dir that holds a project dir (<state dir>/projects/<slug>)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(project)))


def names(projects):
    """Picker names for project dirs: the slug, or <repo>/<slug> where two repos share a slug."""
    slugs = [os.path.basename(p) for p in projects]
    out = {}
    for p, slug in zip(projects, slugs):
        if slugs.count(slug) > 1:
            repo = os.path.basename(os.path.dirname(os.path.dirname(factory_of(p))))
            slug = f"{repo}/{slug}"
        out[slug] = p
    return out


def resolve(projects, name):
    """The project dir for a picker value; with one project, the name may be empty."""
    if not name:
        if len(projects) == 1:
            return next(iter(projects.values()))
        raise LookupError("more than one project: pick one (" + ", ".join(sorted(projects)) + ")")
    if name in projects:
        return projects[name]
    raise LookupError(f"no project {name!r}; choose from " + ", ".join(sorted(projects)))


def bullet(kind, text, now=None):
    tag = KINDS[kind][0]
    one_line = re.sub(r"\s+", " ", text).strip()
    if not one_line:
        raise ValueError("say what it is")
    stamp = time.strftime("%Y-%m-%d", time.localtime(now))
    return f"- ({tag}) {one_line} (owner via Discord, {stamp})\n"


def add(project, kind, text, now=None):
    """Appends the item to the project's repo BACKLOG.md; returns the line written."""
    line = bullet(kind, text, now)
    path = os.path.join(factory_of(project), "BACKLOG.md")
    with board.locked(path):
        try:
            with open(path) as f:
                current = f.read()
        except FileNotFoundError:
            current = HEADING
        if line.split(" (owner via Discord")[0] in current:
            return None  # already filed
        new = current + ("" if current.endswith("\n") else "\n") + line
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".backlog-")
        try:
            with os.fdopen(fd, "w") as f:
                f.write(new)
            if os.path.exists(path):
                os.chmod(tmp, os.stat(path).st_mode & 0o777)
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise
    return line

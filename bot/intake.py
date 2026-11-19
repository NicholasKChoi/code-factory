"""Files owner-reported work into a repo's BACKLOG.md, where its pipeline picks it up, and names the
per-user state paths a drive request and the bot heartbeat use.

scripts/control.py files the items; the bot uses the picker names and the state paths. Each item is one
tagged bullet (manage.md Backlog intake) labeled with where the owner filed it; the manager commits
it with its next state commit.
"""
import hashlib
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
SOURCES = ("Discord", "session")
OWNER_VIA = " (owner via "
ALIVE_STALE = 30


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


def bullet(kind, text, now=None, source="Discord"):
    tag = KINDS[kind][0]
    one_line = re.sub(r"\s+", " ", text).strip()
    if not one_line:
        raise ValueError("say what it is")
    stamp = time.strftime("%Y-%m-%d", time.localtime(now))
    return f"- ({tag}) {one_line}{OWNER_VIA}{source}, {stamp})\n"


def add(project, kind, text, now=None, source="Discord"):
    """Appends the item to the project's repo BACKLOG.md; returns the line written, or None when a
    bullet with the same tag and text, from any source, is already there."""
    line = bullet(kind, text, now, source)
    item = line.partition(OWNER_VIA)[0]
    path = os.path.join(factory_of(project), "BACKLOG.md")
    with board.locked(path):
        try:
            with open(path) as f:
                current = f.read()
        except FileNotFoundError:
            current = HEADING
        if any(old.partition(OWNER_VIA)[0] == item for old in current.splitlines()):
            return None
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


def drive_on_answer(project):
    try:
        with open(os.path.join(project, "PROJECT.md")) as f:
            return re.search(r"^driveOnAnswer:\s*true\b", f.read(), re.M) is not None
    except FileNotFoundError:
        return False


def state_dir():
    """The per-user state dir lock.sh and drive-loop.sh use; created when missing."""
    path = os.path.expanduser(os.path.join(os.environ.get("XDG_STATE_HOME") or "~/.local/state",
                                           "code-factory"))
    os.makedirs(path, exist_ok=True)
    return path


def drive_request_path(project):
    """Keyed like drive-loop.sh's own files, so both name one project the same way."""
    key = hashlib.sha1(os.path.realpath(project).encode()).hexdigest()[:16]
    return os.path.join(state_dir(), f"drive-{key}.request")


def alive_path():
    return os.path.join(state_dir(), "bot.alive")

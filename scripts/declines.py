"""Reads Auto-merge decline lines from a project's run logs and makes the two decisions on them
(manage.md, Auto-merge, Decline line). Stdlib only. Imported by merge.py decline and next.py, never
run as a command; merge.py puts this directory on sys.path first, and next.py runs from it.

latest(project, pr) -> Decline(cls, head) or None
  Reads <project>/reports/run-*.md in name order, lines in file order. A line holding
  `needs-you: #<pr> not auto-merged:` sets the latest decline; a later line holding
  `resolved: PR #<pr> <file> (merged)` or `(closed)` clears it (None). `cls` is the first token after
  `not auto-merged:` when it is one of CLASSES, else "" (unreadable). `head` is the 7 to 40 lowercase
  hex digits of a ` head <hex>` that ends the right-stripped line, else None; hex elsewhere in the
  line (`head moved from <a> to <b>`) never counts.

seen(project, pr) -> whether any run log line is a decline or `resolved:` line for the PR (the
  lines `latest` reads), so False means Auto-merge never considered it.

carried_head(text) -> the head a line ending in `text` would carry, or None (the rule above).

prints(latest, cls, head) -> whether a new decline of `cls` (head: hex or None) is logged.
  True when latest is None, its class differs, or its class is unreadable. For the same class:
  classes outside HEADED never print; HEADED classes print when `head` is given and the latest
  decline carries no head or one that is not the same commit as `head`.

fires(latest, recorded) -> whether the PR needs an Auto-merge retry (recorded: the checkpoint
  head, or None). True when the latest class is in RETRYABLE, or is HEADED with a carried head and a
  recorded head that is not the same commit. False otherwise, including for no latest decline, an
  unreadable class, and `no-head`. `checks-failed` is in both sets: a red check can turn green at
  the same head (a flaky job rerun, a transient gh error in the wait), which no new head would ever
  signal, so it is retried every pass and still logged once per head.

HEADED holds the final classes (`risk`, `gate`, `stale-body`) and `checks-failed`: a new head can
  change their outcome, so each is retried and logged once per head.

Two heads are the same commit when one is a prefix of the other.
"""
import glob
import os
import re
from collections import namedtuple

CLASSES = ("risk", "gate", "stale-body", "stack", "no-head", "checks-pending", "checks-failed",
           "merge-failed")
HEADED = frozenset({"risk", "gate", "stale-body", "checks-failed"})
RETRYABLE = frozenset({"checks-pending", "checks-failed", "merge-failed", "stack"})
_HEX = r"[0-9a-f]{7,40}"
HEX = re.compile(_HEX)
CARRIED = re.compile(rf" head ({_HEX})$")

Decline = namedtuple("Decline", "cls head")


def carried_head(text):
    m = CARRIED.search(text.rstrip())
    return m.group(1) if m else None


def latest(project, pr):
    decline = re.compile(r"needs-you: #%s not auto-merged:(.*)" % re.escape(pr))
    resolved = re.compile(r"resolved: PR #%s \S+ \((merged|closed)\)" % re.escape(pr))
    found = None
    for path in sorted(glob.glob(os.path.join(project, "reports", "run-*.md"))):
        with open(path, errors="replace") as f:
            for line in f:
                if resolved.search(line):
                    found = None
                elif m := decline.search(line):
                    tokens = m.group(1).split()
                    cls = tokens[0] if tokens and tokens[0] in CLASSES else ""
                    found = Decline(cls, carried_head(line))
    return found


def decline_lines(project, pr, cls, detail, head):
    """The lines `merge.py decline <project> <pr> <cls> <detail> <head>` prints."""
    out = []
    dropped = bool(detail) and carried_head(" " + detail) is not None
    if dropped:
        detail = ""
    if prints(latest(project, pr), cls, head):
        out.append("needs-you: #%s not auto-merged: %s" % (pr, " ".join(
            p for p in (cls, detail, head and "head " + head) if p)))
    if dropped:
        out.append("issue: #%s decline detail dropped: it ended in a head SHA, which only the head "
                   "argument may carry" % pr)
    return out


def seen(project, pr):
    line = re.compile(r"needs-you: #%s not auto-merged:|resolved: PR #%s \S+ \((merged|closed)\)"
                      % (re.escape(pr), re.escape(pr)))
    for path in glob.glob(os.path.join(project, "reports", "run-*.md")):
        with open(path, errors="replace") as f:
            if any(line.search(text) for text in f):
                return True
    return False


def same_commit(a, b):
    return a.startswith(b) or b.startswith(a)


def prints(last, cls, head):
    if last is None or last.cls != cls:
        return True
    if cls not in HEADED:
        return False
    return bool(head) and (last.head is None or not same_commit(head, last.head))


def fires(last, recorded):
    if last is None:
        return False
    if last.cls in RETRYABLE:
        return True
    return (last.cls in HEADED and last.head is not None and recorded is not None
            and not same_commit(last.head, recorded))

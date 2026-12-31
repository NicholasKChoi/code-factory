#!/usr/bin/env python3
"""One manager per project across machines: a lease kept on a branch of the code repo's origin. lock.py is
the lock within one machine; this one is what a laptop and a cloud session both see. Stdlib only.

  global-lock.py acquire <repo-dir> <name> <owner> <mode> [--force]
      `ACQUIRED until <time>` (exit 0), or `HELD <holder>` (exit 3) while another owner's lease is live.
      The owner of the lock gets a new lease. --force takes it from a live holder (only when the
      human owner says so).
  global-lock.py renew <repo-dir> <name> <owner>
      `RENEWED until <time>` (exit 0), or `LOST ...` (exit 3) when <owner> does not have the lock. A lapsed
      lease that nobody took is renewed.
  global-lock.py check <repo-dir> <name> <owner>
      For the moment before a merge or a push: `HELD until <time>` (exit 0) when <owner>'s lease has at
      least MARGIN seconds left, else `LOST ...` (exit 3). Writes nothing.
  global-lock.py release <repo-dir> <name> <owner>
      Marks the lock free; `RELEASED` (exit 0), also when <owner> does not have it.
  global-lock.py status <repo-dir> [<name>]
      One JSON line per live lock: name, owner, label, mode, expires (epoch seconds).

<repo-dir>: a checkout whose `origin` holds the lock. Its files, index, and local branches are not touched.
<name>: the project's slug. <owner>: 16 to 64 hex digits, random, made by the caller for one manager.

Lease: $CODE_FACTORY_GLOBAL_LEASE seconds (default 900) from each acquire or renew. The time is the
writer's clock, so another owner takes the lock only GRACE seconds after it ran out, which allows for
clocks that far apart.

Storage: recordbranch.py, on the branch BRANCH, one file per lock. A release writes a free record. The repo
may be public, so a record holds only the random owner, `cloud` or `local` (CLAUDE_CODE_REMOTE is `true` in a
cloud session), the mode, and the expiry.

Exit 1: origin could not be read or written, or the record is unreadable: one stderr line. A caller must
take that as not having the lock. Exit 2: usage.
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from recordbranch import Branch, Unknown  # noqa: E402

BRANCH = "code-factory-lock"
GRACE = 180
MARGIN = 60
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
OWNER = re.compile(r"[0-9a-f]{16,64}")
MODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,39}")
USAGE = """usage: global-lock.py acquire <repo-dir> <name> <owner> <mode> [--force]
       global-lock.py renew|check|release <repo-dir> <name> <owner>
       global-lock.py status <repo-dir> [<name>]"""


def when(epoch):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


def parse(record):
    return {**record, "expires": int(record["expires"]), "owner": str(record["owner"])}


class Lock:
    def __init__(self, repo, name, owner):
        self.branch, self.name, self.owner = Branch(repo, BRANCH, parse), name, owner
        self.lease = int(os.environ.get("CODE_FACTORY_GLOBAL_LEASE") or 900)

    def mine(self, record):
        return record is not None and record["owner"] == self.owner

    def change(self, decide):
        return self.branch.change(self.name, decide, lambda record: "held" if record["owner"] else "free")

    def held(self, mode):
        return {"owner": self.owner, "label": "cloud" if os.environ.get("CLAUDE_CODE_REMOTE") == "true" else "local",
                "mode": mode, "expires": int(time.time()) + self.lease}

    def lost(self, record):
        print("LOST " + ("the lease ran out" if self.mine(record) else describe(record)))
        return 3

    def acquire(self, mode, force):
        holder = []

        def decide(record):
            if live(record) and not self.mine(record) and not force:
                holder.append(record)
                return None
            return self.held(mode)

        new = self.change(decide)
        if new is None:
            print("HELD " + describe(holder[-1]))
            return 3
        print("ACQUIRED until " + when(new["expires"]))
        return 0

    def renew(self):
        seen = []

        def decide(record):
            seen.append(record)
            return self.held(record["mode"]) if self.mine(record) else None

        new = self.change(decide)
        if new is None:
            return self.lost(seen[-1])
        print("RENEWED until " + when(new["expires"]))
        return 0

    def check(self):
        record = self.branch.records(self.branch.tip()).get(self.name)
        if not self.mine(record) or record["expires"] - time.time() < MARGIN:
            return self.lost(record)
        print("HELD until " + when(record["expires"]))
        return 0

    def release(self):
        self.change(lambda record: {"owner": "", "label": "", "mode": "", "expires": 0} if self.mine(record) else None)
        print("RELEASED")
        return 0


def live(record):
    """Another owner must still leave this lock alone."""
    return record is not None and record["owner"] != "" and time.time() < record["expires"] + GRACE


def describe(record):
    if not live(record):
        return "nobody has the lock"
    return "%s manager, mode %s, until %s" % (record.get("label"), record.get("mode"), when(record["expires"]))


def status(repo, name):
    branch = Branch(repo, BRANCH, parse)
    for key, record in sorted(branch.records(branch.tip()).items()):
        if live(record) and name in ("", key):
            print(json.dumps({"name": key, **record}))
    return 0


def usage(message=""):
    print("\n".join(filter(None, [message and "global-lock.py: " + message, USAGE])), file=sys.stderr)
    return 2


def main(argv):
    cmd, args = (argv[0], argv[1:]) if argv else ("", [])
    force = cmd == "acquire" and args[-1:] == ["--force"]
    args = args[:-1] if force else args
    counts = {"acquire": (4,), "renew": (3,), "check": (3,), "release": (3,), "status": (1, 2)}
    if len(args) not in counts.get(cmd, ()):
        return usage()
    for value, form, what in zip(args[1:], (NAME, OWNER, MODE), ("name", "owner", "mode")):
        if not form.fullmatch(value):
            return usage("not a usable %s: %r" % (what, value))
    if not os.path.isdir(args[0]):
        return usage("no checkout at " + args[0])
    for var in ("CODE_FACTORY_GLOBAL_LEASE", "CODE_FACTORY_PUSH_TIMEOUT"):
        if not re.fullmatch(r"([1-9][0-9]*)?", os.environ.get(var, "")):
            return usage("%s must be a whole number of seconds" % var)
    try:
        if cmd == "status":
            return status(args[0], args[1] if len(args) == 2 else "")
        lock = Lock(*args[:3])
        return lock.acquire(args[3], force) if cmd == "acquire" else getattr(lock, cmd)()
    except (Unknown, OSError) as e:
        print("global-lock.py: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

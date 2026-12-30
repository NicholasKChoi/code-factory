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

Storage: the branch BRANCH holds one file per lock, <name>.json. Each change is a commit on top of the
branch tip that was read, pushed without force, so when two managers write at once origin rejects one,
and that one reads again (TRIES times in all). A release writes a free record: the branch is never
deleted, which a cloud session may not do. The repo may be public, so a record holds only the random
owner, `cloud` or `local` (CLAUDE_CODE_REMOTE is `true` in a cloud session), the mode, and the expiry;
the commits have a fixed author and `[skip ci]`.

Exit 1: origin could not be read or written, or the record is unreadable: one stderr line. A caller must
take that as not having the lock. Exit 2: usage. Each git call is ended after CODE_FACTORY_PUSH_TIMEOUT
seconds (default 30), and one that fails over SSH is tried once over HTTPS, as push.py does.
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402
import push  # noqa: E402

BRANCH = "code-factory-lock"
REF = "refs/heads/" + BRANCH
GRACE = 180
MARGIN = 60
TRIES = 5
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
OWNER = re.compile(r"[0-9a-f]{16,64}")
MODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,39}")
WHO = {"%s_%s" % (role, key): value for role in ("GIT_AUTHOR", "GIT_COMMITTER")
       for key, value in (("NAME", "code-factory"), ("EMAIL", "code-factory@users.noreply.github.com"))}
USAGE = """usage: global-lock.py acquire <repo-dir> <name> <owner> <mode> [--force]
       global-lock.py renew|check|release <repo-dir> <name> <owner>
       global-lock.py status <repo-dir> [<name>]"""


class Unknown(Exception):
    """Whether the lock is held cannot be told or changed."""


def last_line(text):
    return next((line.strip() for line in reversed(text.splitlines()) if line.strip()), "no message")


def when(epoch):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


class Branch:
    """The lock branch on origin, read and written through a checkout's object store."""

    def __init__(self, repo):
        self.repo = repo
        self.limit = os.environ.get("CODE_FACTORY_PUSH_TIMEOUT") or "30"

    def git(self, *args, text=None):
        done = subprocess.run(["git", "-C", self.repo, *args], input=text, capture_output=True, text=True,
                              env={**os.environ, **WHO})
        if done.returncode:
            raise Unknown("git %s: %s" % (args[0], last_line(done.stderr)))
        return done.stdout.strip()

    def remote(self, *args):
        """A git call that reads origin."""
        url = push.origin_url(self.repo)
        https = push.https_form(url)
        forms = [[]] + ([["-c", "url.%s.insteadOf=%s" % (https, url), "-c", "credential.helper=!gh auth git-credential"]]
                        if https else [])
        why = ""
        for form in forms:
            done = subprocess.run(["timeout", "--kill-after=5", self.limit, "git", "-C", self.repo, *form, *args],
                                  capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if done.returncode == 0:
                return done.stdout
            why = why or ("no answer in %s seconds" % self.limit if done.returncode in (124, 137, -9)
                          else last_line(done.stderr))
        raise Unknown("cannot read origin: " + why)

    def tip(self):
        """The branch's commit on origin, its objects fetched; "" when there is no branch."""
        out = self.remote("ls-remote", "origin", REF).split()
        if not out:
            return ""
        have = subprocess.run(["git", "-C", self.repo, "cat-file", "-e", out[0] + "^{commit}"], capture_output=True)
        if have.returncode:
            # Into no local ref: two managers in one checkout would fail on each other's update of it.
            self.remote("fetch", "-q", "--no-tags", "--no-write-fetch-head", "--refmap=", "origin", REF)
        return out[0]

    def records(self, tip):
        """{name: record} at commit `tip`."""
        out = {}
        for line in self.git("ls-tree", tip).splitlines() if tip else []:
            meta, path = line.split("\t", 1)
            if path.endswith(".json"):
                try:
                    record = json.loads(self.git("cat-file", "blob", meta.split()[2]))
                    record["expires"], record["owner"] = int(record["expires"]), str(record["owner"])
                except (ValueError, KeyError, TypeError):
                    raise Unknown("the record %s on %s is unreadable" % (path, BRANCH))
                out[path[:-len(".json")]] = record
        return out

    def write(self, tip, name, record):
        """Pushes one changed record on top of `tip`; origin's answer when it refuses, else None."""
        blob = self.git("hash-object", "-w", "--stdin", text=json.dumps(record, sort_keys=True) + "\n")
        path = name + ".json"
        kept = [line for line in (self.git("ls-tree", tip).splitlines() if tip else [])
                if line.split("\t", 1)[1] != path]
        tree = self.git("mktree", text="\n".join(kept + ["100644 blob %s\t%s" % (blob, path)]) + "\n")
        commit = self.git("commit-tree", tree, *(["-p", tip] if tip else []), "-m",
                          "%s: %s [skip ci]" % (name, "held" if record["owner"] else "free"))
        done = subprocess.run(plugin.script_cmd("push", self.repo, "-q", "--no-verify", "%s:%s" % (commit, REF)),
                              capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if done.returncode == 0:
            return None
        if done.returncode != 1:
            raise Unknown("cannot push to origin: " + last_line(done.stderr))
        refused = [line for line in done.stderr.splitlines() if "rejected" in line]
        return refused[-1].strip() if refused else last_line(done.stderr)


class Lock:
    def __init__(self, repo, name, owner):
        self.branch, self.name, self.owner = Branch(repo), name, owner
        self.lease = int(os.environ.get("CODE_FACTORY_GLOBAL_LEASE") or 900)

    def read(self):
        """(tip, this lock's record or None)."""
        tip = self.branch.tip()
        return tip, self.branch.records(tip).get(self.name)

    def mine(self, record):
        return record is not None and record["owner"] == self.owner

    def change(self, decide):
        """Pushes the record decide(current record) returns; None: nothing to push. Reads again when
        origin refuses it. Returns the record pushed."""
        refused = ""
        for left in reversed(range(TRIES)):
            tip, record = self.read()
            new = decide(record)
            if new is None:
                return None
            refused = self.branch.write(tip, self.name, new)
            if refused is None:
                return new
            if left:
                time.sleep(0.5)
        raise Unknown("origin refused the update %d times: %s" % (TRIES, refused))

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
        record = self.read()[1]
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
    branch = Branch(repo)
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

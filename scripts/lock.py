#!/usr/bin/env python3
"""One manager per project: a lock both interactive /code-factory:manage sessions and drive-loop.py
take, which also records the manager's current phase for the status display.

  lock.py acquire <PROJECT_DIR> <mode> [--force]
      Prints "ACQUIRED" (exit 0), or "HELD <holder summary>" (exit 3) when another live manager
      holds it. --force takes it over from a live holder (only when the owner says so).
      Re-acquiring a lock you already hold just updates the mode.
  lock.py acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]
      acquire that, from an interactive session (CODE_FACTORY_DRIVE_PASS not 1) refused by a live
      drive-loop holder (the "HELD drive ..." line), waits for the loop to hand the lock over.
      Against any other holder, or under a drive pass, it is plain acquire: "HELD ..." (exit 3)
      at once. Each attempt is a separate `lock.py acquire` run; nothing is held between them.
      While waiting it keeps a yield request (below) fresh, so the loop ends before its next pass.
      Exits: "ACQUIRED" (exit 0); on timeout, the last "HELD <holder summary>" line (exit 3);
      any other acquire exit stops the wait at once with that code and acquire's error output;
      bad arguments, or --wait with --force, print a usage line (exit 2). Stderr: one line on
      the first refusal naming the holder, then one every 60 seconds with the time waited.
      The timeout is whole seconds (default 3600); at the deadline one last attempt is made.
      The sleep between attempts is the smallest of $CODE_FACTORY_LOCK_POLL (positive integer
      seconds, default 5), the time left, and half of $CODE_FACTORY_LOCK_LEASE.
  lock.py yield-requested <PROJECT_DIR>
      Exit 0 when a live yield request exists for the project, 3 when none does; neither prints
      anything. Exit 2, with a usage line or error on stderr, on bad arguments or a
      $CODE_FACTORY_LOCK_LEASE that is not a positive integer. The request is
      drive-<hash>.yield beside the lock files; it is
      live while its mtime is less than $CODE_FACTORY_LOCK_LEASE seconds old, so a waiter killed
      without cleanup stops counting within a lease. A waiter removes it when it exits. Two
      waiters on one project share the file: the first to exit removes it until the other's
      next attempt writes it again.
  lock.py phase <PROJECT_DIR> <text>   Records the current phase. Exit 3 if you do not hold it.
  lock.py release <PROJECT_DIR>        Drops the lock if you hold it (or its lease ran out).
  lock.py status [<PROJECT_DIR>]       Prints one JSON line per live lock (all projects, or one).
  lock.py renew <owner>                Extends the lease on every lock <owner> holds.
  lock.py end <owner>                  Drops every lock <owner> holds.

Design lane: `lock.py acquire|phase|release|status --lane design <PROJECT_DIR> ...` works the same on
a second lock per project, held by a `design-ahead` session (pipelines/milestone.md, Design ahead)
beside the manager lock: the two never refuse each other, and two design-lane holders refuse each
other as two managers do. Its file is manager-<hash>-design.json and its JSON has "lane": "design"
(a manager lock has no "lane" key). Acquiring it is interactive-only: under a drive owner
($CODE_FACTORY_LOCK_OWNER) or CODE_FACTORY_DRIVE_PASS=1 it prints an error (exit 2), and --wait with
--lane prints the --wait usage line (exit 2). A lane other than `design`, or --lane before another
subcommand, prints a usage line (exit 2). `status <PROJECT_DIR>` prints only the manager lock and
`status --lane design <PROJECT_DIR>` only the lane lock; `status` with no project prints both kinds
for every project, and renew and end cover both.

The holder is an owner ID, not a process: $CODE_FACTORY_LOCK_OWNER (drive-loop.py sets its own, so
every pass shares the loop's lock), else $CLAUDE_CODE_SESSION_ID. A lock is a lease: it is live
while its owner renewed it in the last $CODE_FACTORY_LOCK_LEASE seconds (default 60). The plugin's
hooks module renews this session's locks every 10 seconds and ends them when the session ends;
drive-loop.py renews its own. No process check is involved, so a sandboxed Bash call (its own PID
namespace) and the session outside it agree on every lock. A lapsed lease that nobody took over
comes back on the owner's next renew or phase (a machine that slept).
A drive-loop pass (CODE_FACTORY_DRIVE_PASS=1) works under the loop's lock; its release leaves it to
the loop.

Across machines: with `globalLock: true` in the project's REPO.md (<PROJECT_DIR>/../..; absent is false) a
manager lock also holds global-lock.py's lease, which every machine sees. The design lane never does.
  acquire: after the local lock is taken. Another machine's lease gives `HELD on another machine: <holder>`
    (exit 3); a lease that cannot be read or written gives exit 1 (GitHub out of reach never counts as
    free). Either way the local lock is dropped again, unless a drive pass is under its loop's. An
    acquire of a lock you hold keeps a lease with over half its time left. A lapsed local lock that is
    taken over passes its lease on: its manager was on this machine. --force also takes the lease.
    With the lease taken, `state-sync.py pull` brings the state another machine pushed, before
    `ACQUIRED`. When that fails, exit 1 with its reason: the lock and the lease are dropped again (a drive
    pass keeps both), since a manager must not work from old state.
  renew: starts `lock.py renew-global <PROJECT_DIR> <lease owner>` in the background when the last renewal
    is RENEW_AFTER seconds old, at most once every RETRY_AFTER seconds, so a renew stays quick.
  phase: also `NOT HELD: <why>` (exit 3) once the lease is lost to another machine or ran out.
  recheck <PROJECT_DIR>: whether this machine still has the lease, asked of origin right before a merge or
    a push. `OK` (exit 0) when it has, or globalLock is off, which reads only REPO.md. With half its time
    or less left it is renewed, so a machine back from sleep goes on unless another one took over. `NOT
    HELD[: <who took it>]` (exit 3): no lock here, or lost, and phase then says so too. Exit 1: origin
    cannot be read or written, so the caller must not merge or push. It never checks who asks: a
    manager's subagents ask for it.
  release: frees the lease too; when that fails it says so on stderr, still exits 0, and the lease runs
    out by itself. end: the same, in the background.
Its lock file then has `global`: {"owner": the random lease owner, "until", "renewed", "tried" (epoch
seconds), "lost": who took it}.
Lock files: ${XDG_STATE_HOME:-~/.local/state}/code-factory/manager-<hash of PROJECT_DIR>.json
(hash: the first 16 hex digits of the SHA-1 of the project's real path, as drive-loop.py keys its
drive-<hash>.* files).
"""
import calendar
import fcntl
import hashlib
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

DIGITS = re.compile(r"[0-9]+")
LANE_COMMANDS = ("acquire", "phase", "release", "status")
LANE_USAGE = "usage: lock.py acquire|phase|release|status --lane design <PROJECT_DIR> ..."
WAIT_USAGE = "usage: lock.py acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]"
NOTE_EVERY_MS = 60000
RENEW_AFTER = 300
RETRY_AFTER = 60
HALF_LEASE = 450     # of global-lock.py's 900


def fail(message, code):
    print(message, file=sys.stderr)
    sys.exit(code)


def state_dir():
    base = os.environ.get("XDG_STATE_HOME")
    if not base:
        home = os.environ.get("HOME")
        if home is None:
            fail("lock.py: HOME is unset and XDG_STATE_HOME is empty; no state dir", 1)
        base = home + "/.local/state"
    state = base + "/code-factory"
    try:
        os.makedirs(state, exist_ok=True)
    except OSError as e:
        fail("lock.py: cannot create the state dir %s: %s" % (state, e.strerror), 1)
    return state


def positive_int(var, default):
    raw = os.environ.get(var, "")
    value = raw or default
    if not DIGITS.fullmatch(value) or int(value) < 1:
        fail("lock.py: %s must be a positive integer, got '%s'" % (var, raw), 2)
    return int(value)


def strict_realpath(path):
    """realpath(1) without options: every component but the last must exist."""
    head, tail = os.path.split(path)
    base = os.path.realpath(head or ".", strict=True)
    if not os.path.isdir(base):
        raise NotADirectoryError(20, "Not a directory", path)
    return os.path.realpath(os.path.join(base, tail))


def yield_file(state, project):
    try:
        real = strict_realpath(project)
    except OSError as e:
        # An unresolvable path hashes the empty string rather than failing the call.
        print("lock.py: cannot resolve %s: %s" % (project, e.strerror), file=sys.stderr)
        real = ""
    key = hashlib.sha1(os.fsencode(real.rstrip("\n"))).hexdigest()[:16]
    return os.path.join(state, "drive-%s.yield" % key)


def yield_requested(state, args):
    if len(args) != 1 or not args[0]:
        fail("usage: lock.py yield-requested <PROJECT_DIR>", 2)
    lease = positive_int("CODE_FACTORY_LOCK_LEASE", "60")
    try:
        mtime = int(os.lstat(yield_file(state, args[0])).st_mtime)
    except OSError:
        return 3
    return 0 if int(time.time()) - mtime < lease else 3


def exit_status(returncode):
    return 128 - returncode if returncode < 0 else returncode


class Wait:
    """acquire --wait: one `lock.py acquire` subprocess per attempt, so nothing is held between them."""

    def __init__(self, state, args):
        self.state = state
        self.project, self.mode = args[0], args[1]
        raw = args[3] if len(args) == 4 and args[3] else "3600"
        if not DIGITS.fullmatch(raw):
            fail(WAIT_USAGE, 2)
        self.timeout = int(raw)
        self.poll = positive_int("CODE_FACTORY_LOCK_POLL", "5")
        self.lease = positive_int("CODE_FACTORY_LOCK_LEASE", "60")
        self.yield_path = ""
        self.in_attempt = False
        self.pending = None

    def on_signal(self, code):
        def handler(signum, frame):
            # A signal during an attempt ends the wait once that attempt has returned.
            if self.in_attempt:
                self.pending = code
            else:
                sys.exit(code)
        return handler

    def attempt(self):
        self.in_attempt = True
        try:
            done = subprocess.run(plugin.script_cmd("lock", "acquire", self.project, self.mode),
                                  stdout=subprocess.PIPE, text=True)
        finally:
            self.in_attempt = False
        if self.pending is not None:
            sys.exit(self.pending)
        return exit_status(done.returncode), done.stdout.rstrip("\n")

    def request_yield(self):
        if not self.yield_path:
            self.yield_path = yield_file(self.state, self.project)
            for signum, code in ((signal.SIGHUP, 129), (signal.SIGINT, 130), (signal.SIGTERM, 143)):
                signal.signal(signum, self.on_signal(code))
        try:
            with open(self.yield_path, "a"):
                pass
            os.utime(self.yield_path)
        except OSError as e:
            fail("lock.py: cannot write the yield request %s: %s" % (self.yield_path, e.strerror), 1)

    def run(self):
        try:
            return self.loop()
        finally:
            if self.yield_path:
                try:
                    os.remove(self.yield_path)
                except OSError:
                    pass

    def loop(self):
        start = time.time_ns() // 1000000
        deadline = start + self.timeout * 1000
        note_at = 0
        while True:
            code, out = self.attempt()
            if code == 0:
                print(out)
                return 0
            if code != 3:
                return code
            if os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1" or not out.startswith("HELD drive "):
                print(out)
                return 3
            self.request_yield()
            now = time.time_ns() // 1000000
            holder = out[len("HELD "):]
            if note_at == 0:
                print("lock.py: waiting up to %ds for the manager lock; asked the drive loop to stop "
                      "after its current pass: %s" % (self.timeout, holder), file=sys.stderr)
                note_at = now + NOTE_EVERY_MS
            elif now >= note_at:
                print("lock.py: still waiting for the manager lock after %ds: %s"
                      % ((now - start) // 1000, holder), file=sys.stderr)
                note_at += NOTE_EVERY_MS
            left = deadline - now
            if left <= 0:
                print(out)
                return 3
            time.sleep(min(self.poll * 1000, left, self.lease * 500) / 1000)


def wait(state, args, lane):
    if lane or not (3 <= len(args) <= 4 and args[0] and args[1] and not args[1].startswith("--")
                    and args[2] == "--wait"):
        fail(WAIT_USAGE, 2)
    return Wait(state, args).run()


def code_repo(project):
    try:
        cmd = plugin.script_cmd("code-repo", project)
    except FileNotFoundError:
        fail("lock.py: no code-repo script beside lock.py", 2)
    done = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    if done.returncode != 0:
        sys.exit(exit_status(done.returncode))
    return done.stdout.rstrip("\n")


def take_mutex(state):
    """Serializes check-then-write across callers. flock(2), the lock flock(1) takes, so any flock(1)
    holder of the file and this script exclude each other; a POSIX lock (lockf) would not."""
    path = os.path.join(state, "manager.mutex")
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    except OSError as e:
        fail("lock.py: cannot open the mutex %s: %s" % (path, e.strerror), 1)
    fcntl.flock(fd, fcntl.LOCK_EX)
    return fd


def wants_global(project):
    """REPO.md's globalLock. A REPO.md that is missing or has no such field is false."""
    try:
        with open(os.path.join(os.path.realpath(project), "..", "..", "REPO.md"), encoding="utf-8", errors="replace") as f:
            line = next((line for line in f if line.startswith("globalLock:")), "globalLock: false")
    except OSError:
        return False
    value = re.fullmatch(r"globalLock:\s+(true|false)\s*(\s#.*)?", line.rstrip())
    if not value:
        fail("lock.py: REPO.md globalLock must be true or false, got '%s'" % line[len("globalLock:"):].strip(), 2)
    return value.group(1) == "true"


def global_lock(cmd, lock, *args):
    """(exit code, output line) of global-lock.py <cmd> for this lock's lease."""
    try:
        done = subprocess.run(plugin.script_cmd("global-lock", cmd, lock["repo"], lock["slug"], lock["global"]["owner"],
                                                *args), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    except (OSError, KeyError) as e:
        return 1, "global-lock.py: cannot run: %s" % e
    return exit_status(done.returncode), (done.stdout.strip() or done.stderr.strip())


def until(line):
    """The epoch second in an `... until <time>` line."""
    return calendar.timegm(time.strptime(line.rsplit(" ", 1)[1], "%Y-%m-%dT%H:%M:%SZ"))


def background(*args):
    subprocess.Popen([sys.executable, os.path.abspath(__file__), *args], stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


class Locks:
    """The read-modify-write of the lock files, run while the mutex is held."""

    def __init__(self, state, owner, kind, session, repo, lane, args, across=False):
        self.across = across    # take global-lock.py's lease too
        self.after = None       # what to do once the mutex is dropped: (method, lock)
        self.state, self.owner, self.kind = state, owner, kind
        self.session, self.repo, self.lane, self.args = session, repo, lane, args
        self.now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        self.epoch = int(time.time())
        raw = os.environ.get("CODE_FACTORY_LOCK_LEASE", "60")
        try:
            self.lease = int(raw)
        except ValueError:
            fail("lock.py: CODE_FACTORY_LOCK_LEASE must be an integer, got '%s'" % raw, 1)
        self.drive_pass = os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1"

    def path_for(self, project):
        project = os.path.realpath(project)
        key = hashlib.sha1(project.encode()).hexdigest()[:16] + ("-" + self.lane if self.lane else "")
        return project, os.path.join(self.state, "manager-%s.json" % key)

    def all_paths(self):
        return [os.path.join(self.state, n) for n in sorted(os.listdir(self.state))
                if n.startswith("manager-") and n.endswith(".json")]

    @staticmethod
    def load(path):
        try:
            with open(path) as f:
                lock = json.load(f)
        except (OSError, ValueError):
            return None
        return lock if isinstance(lock, dict) and lock.get("owner") else None   # ignores pre-lease locks

    def live(self, lock):
        return lock is not None and self.epoch - lock.get("renewedEpoch", 0) < self.lease

    def mine(self, lock):
        return lock is not None and lock["owner"] == self.owner

    def save(self, path, lock, phase_update=True):
        lock["renewedEpoch"] = self.epoch
        if phase_update:
            lock["updatedEpoch"] = self.epoch
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(lock, f)
        os.replace(tmp, path)

    @staticmethod
    def summary(lock):
        return "%s manager (owner %s), mode %s, phase %r, updated %s" % (
            lock.get("kind"), lock["owner"], lock.get("mode"), lock.get("phase"), lock.get("updated"))

    def need(self, n, usage, who=False):
        if len(self.args) < n:
            fail("usage: lock.py " + usage, 2)
        if who and not self.owner:
            fail("lock.py: no owner: CLAUDE_CODE_SESSION_ID is unset; run it from a Claude Code session", 2)

    def lapsed_warning(self, lock):
        if self.kind == "interactive" and not self.live(lock):
            print("lock.py: warning: this lock's lease lapsed (not renewed for %ds). The code-factory hooks "
                  "module renews it; check that the plugin's hooks are loaded."
                  % (self.epoch - lock.get("renewedEpoch", 0)), file=sys.stderr)

    def acquire(self):
        args = self.args
        self.need(2, "acquire <PROJECT_DIR> <mode> [--force]", who=True)
        project, path = self.path_for(args[0])
        lock = self.load(path)
        if self.live(lock) and not self.mine(lock) and "--force" not in args[2:]:
            print("HELD " + self.summary(lock))
            return 3
        if self.mine(lock):
            self.lapsed_warning(lock)
            lock.update(mode=args[1], updated=self.now)
        else:
            # A forced takeover of a live lock takes the lease too: its holder is on this machine.
            lease = (lock or {}).get("global")
            lock = dict(project=project, slug=os.path.basename(project), repo=self.repo,
                        owner=self.owner, kind=self.kind, session=self.session,
                        mode=args[1], phase="starting", started=self.now, updated=self.now)
            if self.lane:
                lock["lane"] = self.lane
            if lease and self.across:
                lock["global"] = dict(lease, until=0)
        if self.across:
            lease = lock.setdefault("global", {"owner": secrets.token_hex(16), "until": 0})
            if lease.get("lost") or lease["until"] - self.epoch <= HALF_LEASE:
                self.save(path, lock)
                self.after = (self.acquire_global, lock)
                return 0
        else:
            lock.pop("global", None)
        self.save(path, lock)
        print("ACQUIRED")
        return 0

    def phase(self):
        self.need(2, "phase <PROJECT_DIR> <text>", who=True)
        _, path = self.path_for(self.args[0])
        lock = self.load(path)
        if not self.mine(lock):
            print("NOT HELD" + (": " + self.summary(lock) if self.live(lock) else ""))
            return 3
        lease = lock.get("global")
        if lease and (lease.get("lost") or lease["until"] <= self.epoch):
            print("NOT HELD" + (": " + lease["lost"] if lease.get("lost") else ""))
            return 3
        self.lapsed_warning(lock)
        lock.update(phase=" ".join(self.args[1:]), updated=self.now)
        if self.session:
            lock["session"] = self.session
        self.save(path, lock)
        return 0

    def release(self):
        self.need(1, "release <PROJECT_DIR>", who=True)
        _, path = self.path_for(self.args[0])
        lock = self.load(path)
        if self.drive_pass and self.mine(lock):
            print("RELEASED (kept by the drive loop)")
            return 0
        if os.path.exists(path) and (lock is None or self.mine(lock) or not self.live(lock)):
            os.remove(path)
            if lock and lock.get("global"):
                self.after = (self.release_global, lock)
                return 0
        print("RELEASED")
        return 0

    def renew_or_end(self, cmd):
        self.need(1, cmd + " <owner>")
        for path in self.all_paths():
            lock = self.load(path)
            if lock is None or lock["owner"] != self.args[0]:
                continue
            lease = lock.get("global")
            if cmd == "end":
                os.remove(path)
                if lease:
                    background("release-global", lock["repo"], lock["slug"], lease["owner"])
            else:
                if (lease and not lease.get("lost") and self.epoch - lease.get("renewed", 0) >= RENEW_AFTER
                        and self.epoch - lease.get("tried", 0) >= RETRY_AFTER):
                    lease["tried"] = self.epoch
                    background("renew-global", lock["project"], lease["owner"])
                self.save(path, lock, phase_update=False)
        return 0

    # The lease, with the mutex dropped: these wait on the network --------------------------------

    def settle(self, lease_owner, change):
        """Runs change(path, lock) under the mutex if the lock file still has this lease; whether it did."""
        fd = take_mutex(self.state)
        try:
            _, path = self.path_for(self.args[0])
            lock = self.load(path)
            if lock is None or lock.get("global", {}).get("owner") != lease_owner:
                return False
            change(path, lock)
            return True
        finally:
            os.close(fd)

    def pull_state(self, lock):
        """Why the state could not be brought up to date with origin, or ""."""
        try:
            done = subprocess.run(plugin.script_cmd("state-sync", "pull", os.path.join(lock["project"], "..", "..")),
                                  capture_output=True, text=True, stdin=subprocess.DEVNULL)
        except OSError as e:
            return "lock.py: cannot run state-sync.py: %s" % e
        if done.returncode == 0:
            return ""
        return "lock.py: the state could not be updated from origin: " + (done.stderr.strip() or "exit %d" % done.returncode)

    def acquire_global(self, lock):
        lease = lock["global"]["owner"]
        code, line = global_lock("acquire", lock, self.args[1], *(["--force"] if "--force" in self.args[2:] else []))
        if code == 0:
            why = self.pull_state(lock)
            if why and not self.drive_pass:
                global_lock("release", lock)
                self.settle(lease, lambda path, now: os.remove(path))
                fail(why, 1)

            def held(path, now):
                now["global"] = {"owner": lease, "until": until(line), "renewed": self.epoch}
                self.save(path, now)
            if self.settle(lease, held):
                if why:
                    fail(why, 1)
                print("ACQUIRED")
                return 0
            global_lock("release", lock)
            print("HELD by another manager on this machine, which took the lock meanwhile")
            return 3
        if not self.drive_pass:
            self.settle(lease, lambda path, now: os.remove(path))
        if code == 3:
            print("HELD on another machine: " + line[len("HELD "):])
            return 3
        fail("lock.py: the lock across machines (REPO.md globalLock) could not be taken: " + line, 1)

    def release_global(self, lock):
        code, line = global_lock("release", lock)
        if code:
            print("lock.py: the lock across machines was not freed and runs out by itself: " + line, file=sys.stderr)
        print("RELEASED")
        return 0

    def renew_global(self):
        _, path = self.path_for(self.args[0])
        lock = self.load(path)
        if lock and lock.get("global", {}).get("owner") == self.args[1]:
            self.ask_global("renew", lock)
        return 0

    def recheck(self):
        _, path = self.path_for(self.args[0])
        lock = self.load(path)
        lease = (lock or {}).get("global")
        if not lease or lease.get("lost"):
            print("NOT HELD" + (": " + lease["lost"] if lease else ""))
            return 3
        code, line = self.ask_global("check" if lease["until"] - self.epoch > HALF_LEASE else "renew", lock)
        if code == 0:
            print("OK")
        elif code == 3:
            print("NOT HELD: " + line[len("LOST "):])
        else:
            fail("lock.py: the lock across machines (REPO.md globalLock) could not be checked: " + line, 1)
        return code

    def ask_global(self, cmd, lock):
        """global-lock.py's renew or check of this lock's lease, with the answer kept in the lock file."""
        code, line = global_lock(cmd, lock)

        def record(path, now):
            if code == 0 and cmd == "renew":
                now["global"].update(until=until(line), renewed=int(time.time()))
            elif code == 3:
                now["global"]["lost"] = line[len("LOST "):]
            with open(path + ".tmp", "w") as f:    # not save(): only the owner's renew extends the local lease
                json.dump(now, f)
            os.replace(path + ".tmp", path)

        if code == 3 or cmd == "renew":
            self.settle(lock["global"]["owner"], record)
        return code, line

    def status(self):
        for path in [self.path_for(self.args[0])[1]] if self.args else self.all_paths():
            lock = self.load(path)
            if self.live(lock):
                print(json.dumps(lock))
        return 0

    def run(self, cmd):
        if cmd in LANE_COMMANDS:
            return getattr(self, cmd)()
        if cmd in ("renew", "end"):
            return self.renew_or_end(cmd)
        fail("usage: lock.py acquire|phase|release|status|renew|end|yield-requested ...", 2)


def main(argv):
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    state = state_dir()
    owner = os.environ.get("CODE_FACTORY_LOCK_OWNER") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    kind = "drive" if os.environ.get("CODE_FACTORY_LOCK_OWNER") else "interactive"
    cmd, args = (argv[0], argv[1:]) if argv else ("", [])
    lane = ""
    if args[:1] == ["--lane"]:
        lane = args[1] if len(args) > 1 else ""
        if lane != "design" or cmd not in LANE_COMMANDS:
            fail(LANE_USAGE, 2)
        args = args[2:]
    if cmd == "yield-requested":
        return yield_requested(state, args)
    if cmd == "release-global" and len(args) == 3:
        return global_lock("release", {"repo": args[0], "slug": args[1], "global": {"owner": args[2]}})[0]
    if cmd == "recheck":
        if len(args) != 1:
            fail("usage: lock.py recheck <PROJECT_DIR>", 2)
        if not wants_global(args[0]):
            print("OK")
            return 0
        return Locks(state, owner, kind, "", "", "", args).recheck()
    if cmd == "renew-global" and len(args) == 2:
        return Locks(state, owner, kind, "", "", "", args).renew_global()
    if cmd == "acquire" and "--wait" in args:
        return wait(state, args, lane)
    if lane and cmd == "acquire" and (kind == "drive" or os.environ.get("CODE_FACTORY_DRIVE_PASS") == "1"):
        fail("lock.py: the design lane is interactive-only; a drive cannot take it", 2)
    repo = code_repo(args[0]) if cmd == "acquire" and args and args[0] else ""
    across = cmd == "acquire" and not lane and len(args) > 1 and wants_global(args[0])
    mutex = take_mutex(state)
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    locks = Locks(state, owner, kind, session, repo, lane, args, across)
    code = locks.run(cmd)
    if locks.after is None:
        return code
    os.close(mutex)
    method, lock = locks.after
    return method(lock)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

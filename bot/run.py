#!/usr/bin/env python3
"""Runs the Discord question bot for one or more QUESTIONS.md boards.

Usage: run.py <QUESTIONS.md>...

Reads DISCORD_TOKEN, DISCORD_CHANNEL_ID, and DISCORD_OWNER_ID from the environment, or from the file
named by CODE_FACTORY_DISCORD_ENV (default ~/.config/code-factory/discord.env). Optional
DISCORD_DELETE_CLOSED_HOURS sets how long a closed thread stays before the bot deletes it (default
24; 0 deletes it at once; never keeps it). Every board posts
into the same channel; each thread name starts with the board's project folder name. Thread state
lives under ~/.local/state/code-factory/ ($XDG_STATE_HOME), outside the repos.

Slash commands /bug, /chore, /docs, /feature, /drive, and /status run scripts/control.py on a served project
(bot/slash.py). The bot starts drive loops: at startup for each project with driveOnAnswer, on an
answer for such a project, and for each drive request control.py or drive-loop.py leaves. Every
REQUEST_CHECK seconds it rewrites its bot.alive heartbeat, which control.py reads to tell whether a
bot serves a project, and takes the served projects' drive requests; a request waits in place while
an interactive manager holds the project's manager lock or waits for it. A request is
renamed to <request>.<pid>.<identity>.taken while it is read, identity encoding the bot process's start time (<request>.<pid>.taken when the bot cannot read it).
A later sweep takes such a file again once no process holds its pid, or once the process holding
the pid has a different start time than the name records.
After each project's request, the same sweep reads the project's drive logs (reports/drive-*.md)
with scripts/drive-end.py and tells the owner, in a channel message mentioning them, when a drive
stopped (other than to yield to an interactive session, or to restart on a plugin update, which it
does from its drive request), paused, was interrupted, or ended with new items on the board. A drive
that was interrupted, or stopped for a stop or a cap, posts its own message at once. The rest are
held in drive-digest.json and posted together as one message when the check after each sweep of all
the served projects finds that none has joined them for DIGEST_QUIET seconds, or that DIGEST_HOLD
seconds have passed since the first joined. Logs last
written before the bot started are recorded without a post, and so is a log that reads running
while a newer drive log follows it. Each log's last seen state is kept in drive-notices.json beside
the thread state, and the held notices in drive-digest.json beside it.
scripts/question-bot.py runs it in the background.
"""
import asyncio
import fnmatch
import hashlib
import importlib.util
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import time

import discord

import board as boardlib
import intake
import slash
from discord_transport import TEXT_MAX, DiscordTransport, Router
from sync import Sync

ENV_DEFAULT = "~/.config/code-factory/discord.env"
STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME") or "~/.local/state", "code-factory")
log = logging.getLogger("code-factory-bot")
SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
DRIVE_END = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "drive-end.py")
REQUEST_CHECK = 5  # seconds between sweeps for drive requests
LOCK_READ_TIMEOUT = 30  # seconds; lock.py waits on a mutex other callers hold only briefly


def load_env(path):
    try:
        with open(os.path.expanduser(path)) as f:
            for line in f:
                key, sep, value = line.strip().partition("=")
                if sep and not key.startswith("#"):
                    os.environ.setdefault(key.strip(), value.strip())
    except FileNotFoundError:
        pass


def proxy_from(env):
    """The HTTPS proxy to reach Discord through, or None. aiohttp ignores proxy env vars by default,
    so a sandboxed session, whose egress goes through a proxy, needs it passed explicitly."""
    for key in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
        if env.get(key):
            return env[key]
    return None


def delete_after(env):
    """Seconds a closed thread stays before deletion, from DISCORD_DELETE_CLOSED_HOURS; None keeps it."""
    raw = env.get("DISCORD_DELETE_CLOSED_HOURS", "").strip().lower() or "24"
    if raw == "never":
        return None
    hours = float(raw)
    if hours < 0:
        raise ValueError(raw)
    return hours * 3600


def state_path(board):
    key = hashlib.sha1(os.path.realpath(board).encode()).hexdigest()[:16]
    os.makedirs(os.path.expanduser(STATE_DIR), exist_ok=True)
    return os.path.join(os.path.expanduser(STATE_DIR), f"threads-{key}.json")


def plugin_cmd(name, *args):
    """The argv that runs scripts/<name>.py under this interpreter, else scripts/<name>.sh under bash,
    checked at each call; FileNotFoundError(name) when neither is a file."""
    py = os.path.join(SCRIPTS_DIR, name + ".py")
    if os.path.isfile(py):
        return [sys.executable, py, *args]
    sh = os.path.join(SCRIPTS_DIR, name + ".sh")
    if os.path.isfile(sh):
        return ["bash", sh, *args]
    raise FileNotFoundError(name)


async def start_drive(project, why, *flags):
    """Starts drive-loop.py for the project, detached, logging why."""
    with open(os.path.join(os.path.expanduser(STATE_DIR), "drive-loop.log"), "a") as out:
        # Timestamped, so old lines are not read as current.
        out.write("%s %s: drive-loop %s\n"
                  % (time.strftime("%Y-%m-%d %H:%M:%S"), why, " ".join([*flags, project])))
        out.flush()
        # Detached, so a long loop outlives a bot restart; the loop serializes itself.
        await asyncio.create_subprocess_exec(*plugin_cmd("drive-loop", *flags, project),
                                             stdout=out, stderr=out, start_new_session=True)
    log.info("drive loop requested for %s (%s)", project, why)


def answered_in(board):
    """The Sync hook for one board: logs the answer and, if the project opted in, starts a pass."""
    project = os.path.dirname(board)

    async def answered(qid):
        log.info("answer recorded: %s", qid)
        if intake.drive_on_answer(project):
            await start_drive(project, f"answer {qid}", "--from-answer")
    return answered


async def start_boot_drives(boards):
    """Starts a pass for each opted-in project, once per project dir, so work left waiting across a
    restart resumes; returns the project dirs it started. Never raises: one failing project does not
    stop the others."""
    seen, started = set(), set()
    for b in boards:
        project = os.path.dirname(b)
        if project in seen:
            continue
        seen.add(project)
        try:
            if intake.drive_on_answer(project):
                await start_drive(project, "bot boot", "--from-answer")
                started.add(project)
        except Exception:
            log.exception("boot drive start failed for %s", project)
    return started


def served_projects(boards):
    """The boards' project dirs, unresolved, deduplicated, in board order."""
    return list(dict.fromkeys(os.path.dirname(b) for b in boards))


def write_alive(boards):
    """Replaces bot.alive with the resolved dir of each served project, one per line."""
    text = "".join(p + "\n" for p in dict.fromkeys(os.path.realpath(p) for p in served_projects(boards)))
    path = intake.alive_path()
    fd, tmp = tempfile.mkstemp(dir=intake.state_dir(), prefix=".bot-alive-")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def request_field(text, name):
    """The stripped value of the name= line of a drive request, or an empty string."""
    fields = dict(line.partition("=")[::2] for line in text.splitlines())
    return fields.get(name, "").strip()


def request_source(text):
    """The source= value of a drive request, or unknown, for the log line."""
    return request_field(text, "source") or "unknown"


async def lock_sh(*args):
    """Runs lock.py with args; returns its exit code, stdout, and stderr."""
    proc = await asyncio.create_subprocess_exec(*plugin_cmd("lock", *args), stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), LOCK_READ_TIMEOUT)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    return proc.returncode, out.decode(errors="replace"), err.decode(errors="replace").strip()


async def interactive_wait(project):
    """Why the project's drive must wait: a live interactive manager holds its manager lock, or a
    live yield request says an interactive session waits for it; None when neither holds. A read
    that fails is logged and does not make it wait, since drive-loop.py leaves the request again
    when it meets an interactive holder or yields."""
    try:
        code, out, err = await lock_sh("status", project)
        if code != 0:
            raise ValueError(err or f"exit {code}")
        locks = [json.loads(line) for line in out.splitlines() if line.strip()]
        if not all(isinstance(lock, dict) for lock in locks):
            raise ValueError(f"not a lock record: {out.strip()}")
        if locks and locks[0].get("kind") == "interactive":
            return "an interactive manager holds the lock"
    except (OSError, ValueError, asyncio.TimeoutError) as e:
        log.warning("lock.py status failed for %s (%s); the drive request is not held back", project, e)
    try:
        code, _, err = await lock_sh("yield-requested", project)
    except (OSError, asyncio.TimeoutError) as e:
        code, err = None, str(e)
    if code == 0:
        return "an interactive session waits for the lock"
    if code != 3:
        log.warning("lock.py yield-requested failed for %s (exit %s: %s); the drive request is not "
                    "held back", project, code, err)
    return None


TAKEN = ".taken"
PID_LIMIT = 2 ** 31  # os.kill raises OverflowError past a C int
IDENTITY = re.compile(r"[A-Za-z0-9]+")
PS_TIMEOUT = 5  # seconds


def proc_start(pid):
    """The process's start time in clock ticks from /proc/<pid>/stat, or None. It is the 20th field
    after the last ")": the comm field before it may itself hold spaces and ")"."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            _, sep, rest = f.read().rpartition(b")")
    except OSError:
        return None
    fields = rest.split()
    if not sep or len(fields) < 20 or not fields[19].isdigit():
        return None
    return fields[19].decode()


def ps_start(pid):
    """The process's start time as ps -o lstart prints it (one-second resolution), or None. The
    locale and time zone are pinned: lstart prints local time, so two bots with different ones
    would read different identities for one process."""
    try:
        done = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True,
                              timeout=PS_TIMEOUT, env=dict(os.environ, LC_ALL="C", TZ="UTC0"))
    except (OSError, subprocess.SubprocessError):
        return None
    out = done.stdout.strip()
    return out if done.returncode == 0 and out else None


START_SOURCE = proc_start if sys.platform.startswith("linux") else ps_start


def start_identity(pid, source=None):
    """The start identity of the process holding pid: its start time read by source (START_SOURCE
    by default), hex-encoded so it is one ASCII alphanumeric name segment; None when unreadable. It
    differs between a process and a later one given the same pid."""
    raw = (source or START_SOURCE)(pid)
    return raw.encode().hex() if raw else None


def pid_running(pid, identity=None):
    """Whether pid names a running process; one this user cannot signal counts as running. Given the
    identity of the process that took a file, a process now holding pid whose identity reads
    different reused the pid, so it does not count; an identity that cannot be read counts as
    running."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    if identity is None:
        return True
    now = start_identity(pid)
    return now is None or now == identity


def leftovers(path):
    """The taken files of the drive request at path whose taker is gone: requests a bot took and
    died before removing. A file named <request>.<pid>.<identity>.taken is gone once no process
    holds pid or the one holding it has another identity; one named <request>.<pid>.taken once no
    process holds pid. Any other name is skipped and logged."""
    folder, prefix = os.path.split(path)
    prefix += "."
    found = []
    for name in sorted(os.listdir(folder)):
        if not (name.startswith(prefix) and name.endswith(TAKEN)):
            continue
        pid, dot, identity = name[len(prefix):-len(TAKEN)].partition(".")
        if not (pid.isascii() and pid.isdigit() and 0 < int(pid) < PID_LIMIT) or (
                dot and not IDENTITY.fullmatch(identity)):
            log.warning("skipping %s: not named <request>.<pid>[.<identity>].taken", name)
            continue
        if not pid_running(int(pid), identity if dot else None):
            found.append(os.path.join(folder, name))
    return found


def take(path, taken):
    """Renames the request at path to taken, then reads and removes it; None when it is gone. One
    that cannot be read is put back at path, unless a file is there now, and the error raised."""
    try:
        os.rename(path, taken)
        with open(taken, errors="replace") as f:
            text = f.read()
        os.remove(taken)
    except FileNotFoundError:  # taken by another sweep or bot first
        return None
    except OSError:
        # Not os.rename, which would replace a request that landed at path meanwhile.
        try:
            os.link(taken, path)
            os.remove(taken)
        except OSError:
            log.exception("drive request not put back at %s; it stays at %s", path, taken)
        raise
    return text


def recover(leftover, taken):
    """Takes a leftover as take does; one that cannot be read is logged and skipped."""
    if not os.path.isfile(leftover):
        if os.path.lexists(leftover):
            log.error("drive request leftover is not a regular file: %s", leftover)
        return None
    try:
        text = take(leftover, taken)
    except OSError:
        log.exception("drive request leftover not read: %s", leftover)
        return None
    if text is not None:
        log.info("recovered drive request %s", leftover)
    return text


async def take_request(project, covered):
    """Unless an interactive manager holds or waits for the project's lock, removes the project's
    drive request, if any, and each taken file of it whose taker is gone (leftovers), then starts one
    drive for them unless covered."""
    path = intake.drive_request_path(project)
    dead = leftovers(path)
    if not dead and not os.path.lexists(path):
        return
    if os.path.lexists(path) and not os.path.isfile(path):
        raise OSError(f"drive request is not a regular file: {path}")
    wait = await interactive_wait(project)
    if wait:
        log.debug("drive request for %s waits: %s", project, wait)
        return
    # Renamed before the read: a request replaced by name after a read would be removed unread.
    # A leftover is renamed to this process's name too, so two bots recovering it cannot both read it.
    own = start_identity(os.getpid())
    taker = f"{os.getpid()}.{own}" if own else str(os.getpid())
    taken = f"{path}.{taker}{TAKEN}"
    try:
        texts = [take(path, taken)]
    except OSError:
        log.exception("drive request not read: %s", path)
        texts = []
    texts += [recover(leftover, taken) for leftover in dead]
    texts = [t for t in texts if t is not None]
    if not texts:
        return
    source = request_source(texts[0])
    if covered:
        log.info("drive request for %s (via %s) covered by boot drive", project, source)
        return
    await start_drive(project, f"drive request via {source}", "--from-answer")


def load_drive_end():
    spec = importlib.util.spec_from_file_location("drive_end", DRIVE_END)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


drive_end = load_drive_end()
UNSEEN = {"ended": False, "interrupted": False, "pauses": 0}


def notices_path():
    return os.path.join(os.path.expanduser(STATE_DIR), "drive-notices.json")


def valid_entry(entry):
    return (isinstance(entry, dict) and set(entry) == set(UNSEEN)
            and isinstance(entry["ended"], bool) and isinstance(entry["interrupted"], bool)
            and type(entry["pauses"]) is int and entry["pauses"] >= 0)


class NoticeRecord:
    """What the owner was last told of each drive log, by absolute log path, kept in path. The file
    is read once; a missing or unreadable one is an empty record. A change is kept in memory even
    when its write fails, so a failed write never makes the sweep post again."""

    def __init__(self, path):
        self.path = path
        self.entries = self.load()

    def load(self):
        try:
            with open(self.path) as f:
                entries = json.load(f)
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as e:
            log.warning("drive notice record %s unreadable (%s); starting empty", self.path, e)
            return {}
        if not (isinstance(entries, dict) and all(valid_entry(v) for v in entries.values())):
            log.warning("drive notice record %s is not a map of log states; starting empty", self.path)
            return {}
        return entries

    def get(self, path):
        return self.entries.get(path)

    def set(self, path, state):
        if self.entries.get(path) != state:
            self.entries[path] = state
            self.save()

    def drop_missing(self, folder, present):
        gone = [p for p in self.entries if os.path.dirname(p) == folder and p not in present]
        for p in gone:
            del self.entries[p]
        if gone:
            self.save()

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path), prefix=".drive-notices-")
            try:
                with os.fdopen(fd, "w") as f:
                    json.dump(self.entries, f, indent=1, sort_keys=True)
                os.replace(tmp, self.path)
            except BaseException:
                os.unlink(tmp)
                raise
        except OSError:
            log.exception("drive notice record not written to %s", self.path)


DIGEST_QUIET = 900  # seconds since the last held notice before the digest posts
DIGEST_HOLD = 3600  # seconds since the first held notice after which the digest posts anyway
HELD = {"project": str, "end": str, "cls": str, "reason": str, "passes": int, "cost": str, "new": list,
        "pauses": int}
DRIVE_LINE_ROOM = 64  # room a digest's drive line leaves for the "…and <k> more" lines


def digest_path():
    return os.path.join(os.path.expanduser(STATE_DIR), "drive-digest.json")


def valid_held(entry):
    return (isinstance(entry, dict) and set(entry) == set(HELD)
            and all(type(entry[k]) is t for k, t in HELD.items())
            and entry["passes"] >= 0 and entry["pauses"] >= 0
            and all(isinstance(q, str) for q in entry["new"]))


def valid_digest(data):
    return (isinstance(data, dict) and set(data) == {"first", "last", "logs"}
            and all(type(data[k]) in (int, float) for k in ("first", "last"))
            and isinstance(data["logs"], dict) and all(valid_held(v) for v in data["logs"].values()))


class DriveDigest:
    """Drive-end notices held for one message, by absolute log path in the order they were first
    held, kept in path with first and last, the wall-clock times (clock, time.time by default) of the
    first add since the digest was empty and of the latest add. Loaded and saved as NoticeRecord is:
    a missing or unreadable file is empty, and a change whose write fails is kept in memory."""

    def __init__(self, path, clock=time.time):
        self.path, self.clock = path, clock
        data = self.load()
        self.first, self.last, self.logs = data["first"], data["last"], data["logs"]

    def load(self):
        empty = {"first": 0, "last": 0, "logs": {}}
        try:
            with open(self.path) as f:
                data = json.load(f)
        except FileNotFoundError:
            return empty
        except (OSError, ValueError) as e:
            log.warning("drive digest %s unreadable (%s); starting empty", self.path, e)
            return empty
        if not valid_digest(data):
            log.warning("drive digest %s is not in the digest layout; starting empty", self.path)
            return empty
        return data

    def add(self, path, project, end):
        """Holds end under path, replacing an older entry for it."""
        now = self.clock()
        if not self.logs:
            self.first = now
        self.logs[path] = {"project": os.path.abspath(project), "end": end.end, "cls": end.cls,
                           "reason": end.reason, "passes": end.passes, "cost": end.cost,
                           "new": list(end.new), "pauses": end.pauses}
        self.last = now
        self.save()

    def drop(self, path):
        if self.logs.pop(path, None) is not None:
            self.save()

    def remove(self, posted, since):
        """Removes the entries of posted that are still held unchanged. An entry held again since the
        post began (at since) stays, and the hold window of what is left starts at since."""
        for path, entry in posted.items():
            if self.logs.get(path) is entry:
                del self.logs[path]
        if self.logs:
            self.first = since
        self.save()

    def due(self, now):
        return bool(self.logs) and (now - self.last >= DIGEST_QUIET or now - self.first >= DIGEST_HOLD)

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(self.path), prefix=".drive-digest-")
            try:
                with os.fdopen(fd, "w") as f:
                    # Not sort_keys: the order of logs is the order the message lists the drives in.
                    json.dump({"first": self.first, "last": self.last, "logs": self.logs}, f, indent=1)
                os.replace(tmp, self.path)
            except BaseException:
                os.unlink(tmp)
                raise
        except OSError:
            log.exception("drive digest not written to %s", self.path)


def urgent(end):
    return end.end == "interrupted" or (end.end == "ended" and end.cls in ("stop", "cap"))


def state_of(end, seen, superseded):
    interrupted = end.end == "interrupted" or superseded or seen["interrupted"]
    return {"ended": end.end == "ended", "interrupted": interrupted, "pauses": end.pauses}


def news_for_owner(seen, end):
    """Whether end is news the owner must hear, against what the record says they were told."""
    turned = ((end.end == "ended" and not seen["ended"])
              or (end.end == "interrupted" and not seen["interrupted"])
              or end.pauses > seen["pauses"])
    return end.notify and turned


def board_title(text, project):
    m = re.search(r"^# (.+): Questions[ \t]*$", text, re.M)
    return m.group(1).strip() if m else os.path.basename(project)


def what_happened(end):
    if end.end == "ended":
        return "stopped" if end.cls in ("stop", "cap") else "ended"
    if end.end == "interrupted":
        return "interrupted"
    return "paused"


def notice_reason(end):
    if end.end == "running":
        m = re.search(r"paused until (.+)$", end.reason)
        return f"paused until {m.group(1)} (usage limit)" if m else end.reason
    return "" if end.reason == "-" else end.reason


def notice_head(title, what, reason, tail, budget):
    """The first two notice lines within budget: the reason is cut first, then the title, each
    ending in "…"."""
    def build(t, r):
        return f"**{t}: drive {what}**" + (f": {r}" if r else "") + f"\n{tail}"
    text = build(title, reason)
    if len(text) <= budget:
        return text
    if reason:
        keep = len(reason) - (len(text) - budget) - 1
        if keep >= 0:
            return build(title, reason[:keep] + "…")
        reason = "…"
    text = build(title, reason)
    keep = max(len(title) - (len(text) - budget) - 1, 0)
    return build(title[:keep] + "…", reason)


def waiting_items(items, new):
    """The items waiting on the owner: the new ones (open first, then answered), then each open
    handoff not among them."""
    by_id = {i.id: i for i in items}
    found = [by_id[q] for q in new if q in by_id]
    return (sorted(found, key=lambda i: not boardlib.is_open(i))
            + [i for i in items if i.id not in new and i.fields.get("kind") == "handoff"
               and boardlib.is_open(i)])


async def waiting_line(item, transport, prefix=""):
    words = [f"- {prefix}{item.id} {item.question}"] + ([] if boardlib.is_open(item) else ["(answered)"])
    if item.fields.get("thread"):
        words.append(await transport.thread_url(item.fields["thread"]))
    return " ".join(words)


def read_board(board):
    try:
        with open(board, encoding="utf-8", errors="replace") as f:
            return boardlib.parse(f.read())
    except OSError as e:
        log.warning("board %s not read for the drive notice (%s)", board, e)
        return boardlib.parse("")


def notice_tail(end):
    count = f"{end.passes} pass{'' if end.passes == 1 else 'es'}"
    cost = "" if end.cost == "-" else ", " + (end.cost if end.cost.startswith("$") else f"${end.cost}")
    return count + cost


async def drive_notice(project, board, transport, end):
    """The channel notice for end, at most TEXT_MAX characters with the transport's owner mention.
    Items that do not fit are counted in a closing "…and <k> more" line."""
    parsed = read_board(board)
    budget = TEXT_MAX - len(transport.mention)
    head = notice_head(board_title(parsed.preamble, project), what_happened(end), notice_reason(end),
                       notice_tail(end), budget)
    lines = [await waiting_line(i, transport) for i in waiting_items(parsed.items, end.new)]
    for n in range(len(lines), -1, -1):
        more = [f"…and {len(lines) - n} more"] if n < len(lines) else []
        body = "\n".join([head, "Waiting on you:", *lines[:n], *more]) if lines else head
        if len(body) <= budget:
            return body
    return head


async def drive_end_sweep(project, board, transport, started, record, digest=None):
    """Tells the owner what they must hear of each of the project's drive logs (reports/drive-*.md,
    in name order) and records it. Without a digest each such log posts its own notice at once. Given
    a digest (DriveDigest), only a log that is interrupted, or ended with class stop or cap, posts at
    once, after any entry the digest holds for it is dropped and the pending file saved; any other
    news is held in the digest, and its pending file saved, before the record is set, and
    flush_digest posts it later. A log the record lacks is recorded without a post when it was last
    written by started (epoch seconds), else compared from UNSEEN. A log recorded as ended is not
    read again. A log recorded interrupted stays recorded so: drive-end reads a log without an
    ended line as running while any drive of the project holds the lock, so a later drive would
    otherwise make an old crash post again. A log followed by a newer drive log is
    superseded (a project runs one drive at a time and logs sort in start order); one that reads
    running posts nothing and is recorded interrupted. A failed read or post leaves the log's entry
    as it was, so the next sweep retries, and the other logs still run. The lock is read at most once
    per call, and only when a log needs it; a failed or timed-out read fails every log that needed it. Entries of this project's
    logs that are gone are dropped, unless reports/ cannot be listed."""
    folder = os.path.abspath(os.path.join(project, "reports"))
    try:
        names = sorted(n for n in os.listdir(folder) if fnmatch.fnmatch(n, "drive-*.md"))
    except FileNotFoundError:
        return
    except OSError as e:
        log.warning("drive logs of %s not listed (%s)", project, e)
        return
    paths = [os.path.join(folder, n) for n in names]
    locks = drive_end.LockReader()
    for path in paths:
        seen = record.get(path)
        if seen and seen["ended"]:
            continue
        try:
            quiet = seen is None and os.stat(path).st_mtime <= started
            # A thread: summarize runs lock.py, which must not stall the event loop.
            end = await asyncio.to_thread(drive_end.summarize, path, board, locks)
        except Exception:
            log.exception("drive log %s not read", path)
            continue
        superseded = end.end == "running" and path != paths[-1]
        if not (quiet or superseded) and news_for_owner(seen or UNSEEN, end):
            if digest is not None and not urgent(end):
                digest.add(path, project, end)
                log.info("drive notice held for %s", path)
            else:
                if digest is not None:
                    # Saved before the post: a stop after the post must not leave it for a digest.
                    digest.drop(path)
                try:
                    await transport.post_message(await drive_notice(project, board, transport, end))
                except Exception:
                    log.exception("drive notice for %s not posted", path)
                    continue
                log.info("drive notice posted for %s", path)
        record.set(path, state_of(end, seen or UNSEEN, superseded))
    record.drop_missing(folder, set(paths))


def board_of(boards, project):
    return next(b for b in boards if os.path.dirname(b) == project)


def held_end(entry):
    return drive_end.End(end=entry["end"], cls=entry["cls"], reason=entry["reason"],
                         passes=entry["passes"], cost=entry["cost"], new=entry["new"], notify=True,
                         pauses=entry["pauses"])


def held_board(boards, project):
    """The board of a held entry's project: its served board, else <project>/QUESTIONS.md."""
    served = [b for b in boards if os.path.abspath(os.path.dirname(b)) == project]
    return served[0] if served else os.path.join(project, "QUESTIONS.md")


def digest_text(drives, waits, cut_waits, cut_drives):
    lines = [*drives, *([f"…and {cut_drives} more drives"] if cut_drives else [])]
    if waits or cut_waits:
        lines += ["Waiting on you:", *waits, *([f"…and {cut_waits} more"] if cut_waits else [])]
    return "\n".join(lines)


async def digest_notice(entries, boards, transport):
    """One message for the held entries, at most TEXT_MAX characters with the owner mention: a line per
    drive, then the union of their waiting lines read from the boards now, one per (project, Q id),
    each prefixed by its project's title when the entries span projects. Waiting lines that do not
    fit are cut first, then drive lines. A single entry gets drive_notice's text."""
    if len(entries) == 1:
        (entry,) = entries.values()
        return await drive_notice(entry["project"], held_board(boards, entry["project"]), transport,
                                  held_end(entry))
    budget = TEXT_MAX - len(transport.mention)
    several = len({e["project"] for e in entries.values()}) > 1
    drives, waits, listed = [], [], set()
    for entry in entries.values():
        project, end = entry["project"], held_end(entry)
        parsed = read_board(held_board(boards, project))
        title = board_title(parsed.preamble, project)
        head = notice_head(title, what_happened(end), notice_reason(end), notice_tail(end),
                           budget - DRIVE_LINE_ROOM - 1)
        drives.append(head.replace("\n", ", ", 1))
        for item in waiting_items(parsed.items, end.new):
            if (project, item.id) not in listed:
                listed.add((project, item.id))
                waits.append(await waiting_line(item, transport, f"{title}: " if several else ""))
    for k in range(len(waits), -1, -1):
        text = digest_text(drives, waits[:k], len(waits) - k, 0)
        if len(text) <= budget:
            return text
    for d in range(len(drives) - 1, 0, -1):
        text = digest_text(drives[:d], [], len(waits), len(drives) - d)
        if len(text) <= budget:
            return text
    return digest_text(drives[:1], [], len(waits), len(drives) - 1)


async def flush_digest(digest, boards, transports):
    """Posts the held notices as one message once the digest is due: DIGEST_QUIET seconds after the
    latest add, or DIGEST_HOLD seconds after the first. It goes through the transport of the first
    served project that has one; with none, or when the post fails, the digest stays for the next
    call. After a post the posted entries are removed."""
    now = digest.clock()
    if not digest.due(now):
        return
    transport = next((transports[p] for p in served_projects(boards) if transports.get(p) is not None),
                     None)
    if transport is None:
        log.warning("drive digest not posted: no served project has a transport")
        return
    posted = dict(digest.logs)
    try:
        await transport.post_message(await digest_notice(posted, boards, transport))
    except Exception:
        log.exception("drive digest of %d notices not posted", len(posted))
        return
    log.info("drive digest posted for %s", ", ".join(posted))
    digest.remove(posted, now)


async def request_loop(boards, booted, interval=REQUEST_CHECK, transports=None, started=None,
                       record=None, digest=None):
    """Forever: rewrites bot.alive, takes each served project's drive request, then sleeps interval.
    A request stays in place while an interactive manager holds or waits for the project's manager
    lock; once taken, it is removed before its drive starts, so it starts at most once and a failed
    start drops it. A request a bot took but did not remove before it died is taken with it once
    leftovers finds its taker gone, and the two start one drive. booted (the dirs
    start_boot_drives started) applies to the first sweep only. Given a record, after each
    project's request it runs drive_end_sweep with the project's first board, its transport from
    transports (keyed by served_projects entry), started, and digest; a failure there is logged and
    the sweep goes on. Without a digest each notice posts in its own project's sweep. Given a record
    and a digest, quiet notices are held in the digest's pending file (drive-digest.json) and, once
    per sweep of all the served projects, flush_digest posts them when due."""
    first = True
    while True:
        try:
            write_alive(boards)
        except Exception:
            log.exception("bot.alive not written")
        for project in served_projects(boards):
            try:
                await take_request(project, first and project in booted)
            except Exception:
                log.exception("drive request failed for %s", project)
            if record is None:
                continue
            try:
                await drive_end_sweep(project, board_of(boards, project), transports[project], started,
                                      record, digest)
            except Exception:
                log.exception("drive-end sweep failed for %s", project)
        if record is not None and digest is not None:
            try:
                await flush_digest(digest, boards, transports)
            except Exception:
                log.exception("drive digest flush failed")
        first = False
        await asyncio.sleep(interval)


async def start_up(boards, sync_slash, start_board, tasks):
    """The bot's startup, once per process, in this order: the start time; the heartbeat, so
    control.py sees the bot while the rest starts; the slash commands; each board's sync; the boot
    drives; then the request loop, appended to tasks, given each served project's transport (from
    its first board's start_board), the start time, the drive notice record, and the drive digest
    loaded from its pending file. The boot drives come before the first request sweep, so a request
    they cover starts no second drive."""
    started = time.time()
    try:
        write_alive(boards)
    except Exception:
        log.exception("bot.alive not written")
    try:
        await sync_slash()
    except Exception:  # missing applications.commands scope: boards still sync
        log.exception("slash commands not registered; reinstall the bot with applications.commands")
    transports = {}
    for b in boards:
        transports.setdefault(os.path.dirname(b), await start_board(b))
    booted = await start_boot_drives(boards)
    tasks.append(asyncio.create_task(request_loop(boards, booted, transports=transports,
                                                  started=started, record=NoticeRecord(notices_path()),
                                                  digest=DriveDigest(digest_path()))))


def main(argv):
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 1
    load_env(os.environ.get("CODE_FACTORY_DISCORD_ENV", ENV_DEFAULT))
    missing = [k for k in ("DISCORD_TOKEN", "DISCORD_CHANNEL_ID", "DISCORD_OWNER_ID")
               if not os.environ.get(k)]
    if missing:
        print(f"missing settings: {', '.join(missing)}", file=sys.stderr)
        return 1
    try:
        keep = delete_after(os.environ)
    except ValueError:
        print("DISCORD_DELETE_CLOSED_HOURS must be a number of hours or never", file=sys.stderr)
        return 1
    boards = [os.path.abspath(b) for b in argv]
    for b in boards:
        if not os.path.isfile(b):
            print(f"no such board: {b}", file=sys.stderr)
            return 1
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    intents = discord.Intents.default()
    intents.message_content = True
    proxy = proxy_from(os.environ)
    if proxy:
        log.info("reaching Discord through the proxy in the environment")
    # discord.py uses the proxy for REST and the gateway websocket; unset leaves the client as before.
    client = discord.Client(intents=intents, **({"proxy": proxy} if proxy else {}))
    channel, owner = os.environ["DISCORD_CHANNEL_ID"], os.environ["DISCORD_OWNER_ID"]
    router = Router(channel, owner)
    tasks = []  # keeps the watchers referenced
    tree = slash.install(client, owner, intake.names([os.path.dirname(b) for b in boards]))

    async def watch(sync):
        while True:  # a Discord error in one reconcile must not stop the board from syncing
            try:
                await sync.watch()
            except Exception:
                log.exception("sync failed for %s; retrying", sync.path)
                await asyncio.sleep(10)

    async def start_board(b):
        label = os.path.basename(os.path.dirname(b))
        transport = DiscordTransport(client, channel, label, owner)
        sync = Sync(b, transport, owner, state_path(b), answered_in(b), keep)
        router.syncs.append(sync)
        await sync.start()
        tasks.append(asyncio.create_task(watch(sync)))
        log.info("watching %s as %s", b, label)
        return transport

    @client.event
    async def on_ready():
        log.info("logged in as %s", client.user)  # question-bot.py start waits for this line
        if router.syncs:  # on_ready fires again after every reconnect
            return
        await start_up(boards, lambda: slash.sync(client, tree, channel), start_board, tasks)

    client.event(router.on_message)
    client.event(router.on_interaction)
    client.run(os.environ["DISCORD_TOKEN"], log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

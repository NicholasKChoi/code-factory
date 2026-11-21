#!/usr/bin/env python3
"""Runs the Discord question bot for one or more QUESTIONS.md boards.

Usage: run.py <QUESTIONS.md>...

Reads DISCORD_TOKEN, DISCORD_CHANNEL_ID, and DISCORD_OWNER_ID from the environment, or from the file
named by CODE_FACTORY_DISCORD_ENV (default ~/.config/code-factory/discord.env). Optional
DISCORD_DELETE_CLOSED_HOURS sets how long a closed thread stays before the bot deletes it (default
24; 0 deletes it at once; never keeps it). Every board posts
into the same channel; each thread name starts with the board's project folder name. Thread state
lives under ~/.local/state/code-factory/ ($XDG_STATE_HOME), outside the repos.

Slash commands /bug, /chore, /docs, /drive, and /status run scripts/control.py on a served project
(bot/slash.py). The bot starts drive loops: at startup for each project with driveOnAnswer, on an
answer for such a project, when a discovery scanner is due, and for each drive request control.py
leaves. Every REQUEST_CHECK seconds it rewrites its bot.alive heartbeat, which control.py reads to
tell whether a bot serves a project, and takes the served projects' drive requests.
scripts/question-bot.sh runs it in the background.
"""
import asyncio
import hashlib
import logging
import os
import sys
import tempfile
import time

import discord

import intake
import slash
from discord_transport import DiscordTransport, Router
from sync import Sync

ENV_DEFAULT = "~/.config/code-factory/discord.env"
STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME") or "~/.local/state", "code-factory")
log = logging.getLogger("code-factory-bot")
DRIVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "drive-loop.sh")
DISCOVERY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "discovery.sh")
DISCOVERY_CHECK = 3600  # seconds between checks for due discovery scanners
REQUEST_CHECK = 5  # seconds between sweeps for drive requests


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


async def start_drive(project, why, *flags):
    """Starts drive-loop.sh for the project, detached, logging why."""
    with open(os.path.join(os.path.expanduser(STATE_DIR), "drive-loop.log"), "a") as out:
        # Timestamped, so old lines are not read as current.
        out.write("%s %s: drive-loop %s\n"
                  % (time.strftime("%Y-%m-%d %H:%M:%S"), why, " ".join([*flags, project])))
        out.flush()
        # Detached, so a long loop outlives a bot restart; the loop serializes itself.
        await asyncio.create_subprocess_exec("bash", DRIVE, *flags, project,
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


def discovery_projects(boards):
    """One opted-in project per state dir: the boards whose project has driveOnAnswer, first per repo."""
    seen, out = set(), []
    for b in boards:
        project = os.path.dirname(b)
        factory = os.path.dirname(os.path.dirname(project))
        if factory not in seen and intake.drive_on_answer(project):
            seen.add(factory)
            out.append((factory, project))
    return out


async def discovery_loop(boards, interval=DISCOVERY_CHECK):
    """Starts a drive loop for a repo whose discovery scanners are due, so discovery runs on its
    schedule with no answer to trigger it. The pass's own `next` pick runs the scanners."""
    while True:
        for factory, project in discovery_projects(boards):
            try:
                proc = await asyncio.create_subprocess_exec(
                    "bash", DISCOVERY, "due", factory,
                    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
                due = (await proc.communicate())[0].decode().split()
                if proc.returncode != 0 or not due:
                    continue
                await start_drive(project, "discovery due (%s)" % " ".join(due))
            except Exception:
                log.exception("discovery check failed for %s", factory)
        await asyncio.sleep(interval)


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


def request_source(text):
    """The source= value of a drive request, or unknown; the request's content is only logged."""
    fields = dict(line.partition("=")[::2] for line in text.splitlines())
    return fields.get("source", "").strip() or "unknown"


async def take_request(project, covered):
    """Removes the project's drive request, if any, then starts a drive for it unless covered."""
    path = intake.drive_request_path(project)
    if not os.path.lexists(path):
        return
    if not os.path.isfile(path):
        raise OSError(f"drive request is not a regular file: {path}")
    try:
        with open(path, errors="replace") as f:
            source = request_source(f.read())
        os.remove(path)
    except FileNotFoundError:  # taken between the check and the read or remove
        return
    if covered:
        log.info("drive request for %s (via %s) covered by boot drive", project, source)
        return
    await start_drive(project, f"drive request via {source}", "--from-answer")


async def request_loop(boards, booted, interval=REQUEST_CHECK):
    """Forever: rewrites bot.alive, takes each served project's drive request, then sleeps interval.
    A request is removed before its drive starts, so it starts at most once and a failed start drops
    it. booted (the dirs start_boot_drives started) applies to the first sweep only."""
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
        first = False
        await asyncio.sleep(interval)


async def start_up(boards, sync_slash, start_board, tasks):
    """The bot's startup, once per process, in this order: the heartbeat, so control.py sees the bot
    while the rest starts; the slash commands; each board's sync; the boot drives; then the discovery
    and request loops, appended to tasks. The boot drives come before the first request sweep, so a
    request they cover starts no second drive."""
    try:
        write_alive(boards)
    except Exception:
        log.exception("bot.alive not written")
    try:
        await sync_slash()
    except Exception:  # missing applications.commands scope: boards still sync
        log.exception("slash commands not registered; reinstall the bot with applications.commands")
    for b in boards:
        await start_board(b)
    booted = await start_boot_drives(boards)
    tasks.append(asyncio.create_task(discovery_loop(boards)))
    tasks.append(asyncio.create_task(request_loop(boards, booted)))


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
        sync = Sync(b, DiscordTransport(client, channel, label, owner), owner, state_path(b),
                    answered_in(b), keep)
        router.syncs.append(sync)
        await sync.start()
        tasks.append(asyncio.create_task(watch(sync)))
        log.info("watching %s as %s", b, label)

    @client.event
    async def on_ready():
        log.info("logged in as %s", client.user)  # question-bot.sh start waits for this line
        if router.syncs:  # on_ready fires again after every reconnect
            return
        await start_up(boards, lambda: slash.sync(client, tree, channel), start_board, tasks)

    client.event(router.on_message)
    client.event(router.on_interaction)
    client.run(os.environ["DISCORD_TOKEN"], log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

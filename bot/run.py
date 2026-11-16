#!/usr/bin/env python3
"""Runs the Discord question bot for one or more QUESTIONS.md boards.

Usage: run.py <QUESTIONS.md>...

Reads DISCORD_TOKEN, DISCORD_CHANNEL_ID, and DISCORD_OWNER_ID from the environment, or from the file
named by CODE_FACTORY_DISCORD_ENV (default ~/.config/code-factory/discord.env). Optional
Slash commands /bug, /chore, and /docs file a tagged BACKLOG.md item for a served project (bot/slash.py).
DISCORD_DELETE_CLOSED_HOURS sets how long a closed thread stays before the bot deletes it (default
24; 0 deletes it at once; never keeps it). Every board posts
into the same channel; each thread name starts with the board's project folder name. Thread state
lives under ~/.local/state/code-factory/ ($XDG_STATE_HOME), outside the repos.
At startup the bot also starts a drive pass for each project with driveOnAnswer.
scripts/question-bot.sh runs it in the background.
"""
import asyncio
import hashlib
import logging
import os
import re
import sys
import time

import discord

import intake
import slash
from discord_transport import DiscordTransport, Router
from sync import Sync

ENV_DEFAULT = "~/.config/code-factory/discord.env"
STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME", "~/.local/state"), "code-factory")
log = logging.getLogger("code-factory-bot")
DRIVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "drive-loop.sh")
DISCOVERY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "discovery.sh")
DISCOVERY_CHECK = 3600  # seconds between checks for due discovery scanners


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


def drive_on_answer(project):
    try:
        with open(os.path.join(project, "PROJECT.md")) as f:
            return re.search(r"^driveOnAnswer:\s*true\b", f.read(), re.M) is not None
    except FileNotFoundError:
        return False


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
        if drive_on_answer(project):
            await start_drive(project, f"answer {qid}", "--from-answer")
    return answered


async def filed(project, kind, line):
    """The slash-command hook: starts a drive when the project opted in; returns the reply note."""
    log.info("filed %s for %s: %s", kind, project, line.strip())
    if drive_on_answer(project):
        await start_drive(project, f"/{kind} filed", "--from-answer")
        return "A drive starts in about a minute and picks it up."
    return "The next manager run picks it up (this project has no driveOnAnswer)."


def discovery_projects(boards):
    """One opted-in project per state dir: the boards whose project has driveOnAnswer, first per repo."""
    seen, out = set(), []
    for b in boards:
        project = os.path.dirname(b)
        factory = os.path.dirname(os.path.dirname(project))
        if factory not in seen and drive_on_answer(project):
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
    restart resumes. Never raises: one failing project does not stop the others."""
    seen = set()
    for b in boards:
        project = os.path.dirname(b)
        if project in seen:
            continue
        seen.add(project)
        try:
            if drive_on_answer(project):
                await start_drive(project, "bot boot", "--from-answer")
        except Exception:
            log.exception("boot drive start failed for %s", project)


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
    tree = slash.install(client, owner, intake.names([os.path.dirname(b) for b in boards]), filed)

    async def watch(sync):
        while True:  # a Discord error in one reconcile must not stop the board from syncing
            try:
                await sync.watch()
            except Exception:
                log.exception("sync failed for %s; retrying", sync.path)
                await asyncio.sleep(10)

    @client.event
    async def on_ready():
        log.info("logged in as %s", client.user)  # question-bot.sh start waits for this line
        if router.syncs:  # on_ready fires again after every reconnect
            return
        try:
            await slash.sync(client, tree, channel)
        except Exception:  # missing applications.commands scope: boards still sync
            log.exception("slash commands not registered; reinstall the bot with applications.commands")
        for b in boards:
            label = os.path.basename(os.path.dirname(b))
            sync = Sync(b, DiscordTransport(client, channel, label, owner), owner, state_path(b),
                        answered_in(b), keep)
            router.syncs.append(sync)
            await sync.start()
            tasks.append(asyncio.create_task(watch(sync)))
            log.info("watching %s as %s", b, label)
        await start_boot_drives(boards)
        tasks.append(asyncio.create_task(discovery_loop(boards)))

    client.event(router.on_message)
    client.event(router.on_interaction)
    client.run(os.environ["DISCORD_TOKEN"], log_handler=None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

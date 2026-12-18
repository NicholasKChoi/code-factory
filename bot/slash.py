"""Discord slash commands, owner only: /bug, /chore, /docs, and /feature file a tagged BACKLOG.md item, /drive
asks for a drive, and /status shows where the project stands. Each one runs scripts/control.py and
posts its reply in the channel.

Commands are synced to the question channel's server, so they appear at once.
"""
import asyncio
import logging
import os
import sys

import discord
from discord import app_commands

import intake

log = logging.getLogger("code-factory-bot")
CONTROL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "control.py")
CONTROL_TIMEOUT = 30  # seconds
REPLY_MAX = 2000  # Discord's message limit


async def run_control(project, *args):
    """Runs control.py on the project; returns (returncode, stdout, stderr)."""
    proc = await asyncio.create_subprocess_exec(sys.executable, CONTROL, project, *args,
                                                stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), CONTROL_TIMEOUT)
    except asyncio.TimeoutError:
        try:
            proc.kill()
        except ProcessLookupError:  # exited just as the timeout fired
            pass
        await proc.wait()
        return 124, "", "control.py timed out"
    return proc.returncode, out.decode(errors="replace"), err.decode(errors="replace")


def install(client, owner, projects):
    """Adds the commands to client. projects: picker name -> project dir."""
    tree = app_commands.CommandTree(client)

    async def pick(interaction, current):
        return [app_commands.Choice(name=n, value=n)
                for n in sorted(projects) if current.lower() in n.lower()][:25]

    async def answer(interaction, project, *args):
        # Refusals come before the defer: only an undeferred response can be ephemeral.
        if str(interaction.user.id) != str(owner):
            await interaction.response.send_message("Only the owner can use these commands.",
                                                    ephemeral=True)
            return
        try:
            pdir = intake.resolve(projects, project)
        except LookupError as e:
            await interaction.response.send_message(str(e), ephemeral=True)
            return
        await interaction.response.defer(thinking=True)
        code, out, err = await run_control(pdir, *args)
        log.info("control.py %s for %s: exit %s", args[0], pdir, code)
        reply = out.strip() or err.strip() or f"control.py exited {code} with no output"
        await interaction.followup.send(reply[:REPLY_MAX])

    def filing(kind, help_text):
        @app_commands.command(name=kind, description=help_text)
        @app_commands.describe(summary="What it is and where you saw it; one line",
                               project="Which project (optional with one)")
        @app_commands.autocomplete(project=pick)
        async def run(interaction: discord.Interaction, summary: str, project: str = ""):
            await answer(interaction, project, "file", kind, summary, "--source", "Discord")
        return run

    @app_commands.command(name="drive", description="Start a drive, or queue one more pass on a running one")
    @app_commands.describe(project="Which project (optional with one)")
    @app_commands.autocomplete(project=pick)
    async def drive(interaction: discord.Interaction, project: str = ""):
        await answer(interaction, project, "drive", "--source", "Discord")

    @app_commands.command(name="status", description="Manager, tasks, open questions, and the last drive")
    @app_commands.describe(project="Which project (optional with one)")
    @app_commands.autocomplete(project=pick)
    async def status(interaction: discord.Interaction, project: str = ""):
        await answer(interaction, project, "status")

    for kind, (_, help_text) in intake.KINDS.items():
        tree.add_command(filing(kind, help_text))
    tree.add_command(drive)
    tree.add_command(status)
    return tree


async def sync(client, tree, channel_id):
    """Registers the commands in the question channel's server."""
    channel = client.get_channel(int(channel_id)) or await client.fetch_channel(int(channel_id))
    guild = channel.guild
    tree.copy_global_to(guild=guild)
    await tree.sync(guild=guild)
    log.info("slash commands ready in %s", guild.name)

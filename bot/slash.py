"""Discord slash commands /bug, /chore, and /docs: file a tagged BACKLOG.md item for a project and,
when the project has driveOnAnswer, start a drive that picks it up. Owner only.

Commands are synced to the question channel's server, so they appear at once.
"""
import logging

import discord
from discord import app_commands

import intake

log = logging.getLogger("code-factory-bot")


def install(client, owner, projects, on_filed):
    """Adds the commands to client. projects: picker name -> project dir. on_filed(project, kind,
    line) is awaited after a write and returns a short note for the reply."""
    tree = app_commands.CommandTree(client)

    async def pick(interaction, current):
        return [app_commands.Choice(name=n, value=n)
                for n in sorted(projects) if current.lower() in n.lower()][:25]

    def command(kind, help_text):
        @app_commands.command(name=kind, description=help_text)
        @app_commands.describe(summary="What it is and where you saw it; one line",
                               project="Which project (optional with one)")
        @app_commands.autocomplete(project=pick)
        async def run(interaction: discord.Interaction, summary: str, project: str = ""):
            if str(interaction.user.id) != str(owner):
                await interaction.response.send_message("Only the owner can file work.", ephemeral=True)
                return
            try:
                pdir = intake.resolve(projects, project)
                line = intake.add(pdir, kind, summary)
            except (LookupError, ValueError) as e:
                await interaction.response.send_message(str(e), ephemeral=True)
                return
            if line is None:
                await interaction.response.send_message("Already in the backlog.", ephemeral=True)
                return
            note = await on_filed(pdir, kind, line)
            await interaction.response.send_message(f"Filed: `{line.strip()}`\n{note}")
        return run

    for kind, (_, help_text) in intake.KINDS.items():
        tree.add_command(command(kind, help_text))
    return tree


async def sync(client, tree, channel_id):
    """Registers the commands in the question channel's server."""
    channel = client.get_channel(int(channel_id)) or await client.fetch_channel(int(channel_id))
    guild = channel.guild
    tree.copy_global_to(guild=guild)
    await tree.sync(guild=guild)
    log.info("slash commands ready in %s", guild.name)

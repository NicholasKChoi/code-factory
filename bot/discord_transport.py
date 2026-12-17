"""Discord side of the question bot: one thread per board item in one channel, and channel messages
(post_message) for notices that belong to no item, such as a drive's end.

DiscordTransport implements sync.Transport for one board. Several boards can share a channel and a
client; Router sends each owner message or button press to the board that owns its thread.
"""
import logging
from datetime import datetime, timezone

import discord

from sync import Answer, options

BUTTON = "cfq:"  # custom_id prefix; "<question id>:<option letter>" follows
TEXT_MAX = 1900  # Discord caps a message at 2000 characters
FILE_MAX = 8 * 1024 * 1024  # larger attachments are noted, not saved
log = logging.getLogger("code-factory-bot")


async def answer_from(msg, thread, owner):
    """An Answer from a thread message; downloads attachments only from the owner."""
    text, files = msg.content, []
    if str(msg.author.id) == str(owner):
        for a in getattr(msg, "attachments", None) or []:
            if a.size > FILE_MAX:
                text += f"\n(not saved, over {FILE_MAX // 2**20} MB: {a.filename})"
            else:
                files.append((a.filename, await a.read()))
    return Answer(thread, text.strip(), str(msg.author.id), files=files)


CUT_MARKER = "… (cut; see research)"


def render(item, label):
    head = [f"**{label} {item.id}: {item.question}**"]
    for key in ("blocks", "recommendation", "research"):
        if item.fields.get(key):
            head.append(f"{key}: {item.fields[key]}")
    urls = item.fields.get("links", "").split()
    body = item.body.strip().splitlines()
    tail = ["", *(f"{k}) {v}" for k, v in options(item))] if options(item) else []
    tail += ["", "Tap an option or reply in this thread."]

    def build(n_body, n_urls):
        lines = head + (["links:", *urls[:n_urls]] if n_urls else [])
        if n_body == len(body):
            lines += ["", *body] if body else []
        else:
            lines += ["", *body[:n_body], CUT_MARKER]
        return "\n".join(lines + tail)

    # Shed whole body lines first, then whole links; a header, option, or footer line is never cut.
    for n_body in range(len(body), -1, -1):
        if len(text := build(n_body, len(urls))) <= TEXT_MAX:
            return text
    for n_urls in range(len(urls) - 1, -1, -1):
        if len(text := build(0, n_urls)) <= TEXT_MAX:
            return text
    return text


def buttons(item):
    view = discord.ui.View(timeout=None)
    rec = item.fields.get("recommendation", "")[:1]
    for k, v in options(item)[:25]:
        style = discord.ButtonStyle.primary if k == rec else discord.ButtonStyle.secondary
        view.add_item(discord.ui.Button(label=f"{k}) {v}"[:80], style=style,
                                        custom_id=f"{BUTTON}{item.id}:{k}"))
    return view


class DiscordTransport:
    def __init__(self, client, channel_id, label, owner):
        self.client = client
        self.channel_id = int(channel_id)
        self.label = label  # prefixes each question id, so boards sharing a channel stay apart
        self.owner = int(owner)
        self.mention = f"<@{self.owner}> "

    def owner_only(self):
        return discord.AllowedMentions(everyone=False, roles=False, users=[discord.Object(id=self.owner)])

    async def channel(self, cid):
        return self.client.get_channel(int(cid)) or await self.client.fetch_channel(int(cid))

    async def post(self, item):
        parent = await self.channel(self.channel_id)
        thread = await parent.create_thread(name=f"{self.label} {item.id}: {item.question}"[:100],
                                            type=discord.ChannelType.public_thread,
                                            auto_archive_duration=10080)
        await self.ask(thread, item)
        return str(thread.id)

    async def post_into(self, thread, item):
        try:
            t = await self.channel(thread)
        except discord.NotFound:
            return False
        if t.archived:
            await t.edit(archived=False)
        await self.ask(t, item)
        return True

    async def ask(self, thread, item):
        # A new thread notifies nobody: only its members hear of its messages. Mentioning the owner
        # adds them to the thread and pings them, whatever their channel notification settings.
        await thread.send(self.mention + render(item, self.label),
                          view=buttons(item) if options(item) else None, allowed_mentions=self.owner_only())

    async def post_message(self, text):
        """Sends text to the channel the threads live in, pinging only the owner."""
        await (await self.channel(self.channel_id)).send(self.mention + text,
                                                         allowed_mentions=self.owner_only())

    async def thread_url(self, thread):
        parent = await self.channel(self.channel_id)
        return f"https://discord.com/channels/{parent.guild.id}/{thread}"

    async def reply(self, thread, text):
        await (await self.channel(thread)).send(text)

    async def close(self, thread, text):
        try:
            t = await self.channel(thread)
        except discord.NotFound:
            return
        await t.send(text)
        await t.edit(archived=True)

    async def delete(self, thread):
        try:
            await (await self.channel(thread)).delete()
        except discord.NotFound:
            pass
        except discord.Forbidden:  # left archived; logged, not retried
            log.warning("cannot delete thread %s: the bot needs Manage Threads", thread)

    async def missed(self, threads):
        """Owner messages after the bot's last message in each thread, oldest first.

        The bot replies to every message it handles, so anything after its last one went unseen.
        Button presses made while the bot was down expire on Discord's side and are lost.
        """
        out = []
        me = self.client.user.id
        for thread in threads:
            try:
                t = await self.channel(thread)
            except discord.NotFound:
                continue
            pending = []
            async for msg in t.history(limit=50):  # newest first
                if msg.author.id == me:
                    break
                pending.append(await answer_from(msg, thread, self.owner))
            out += reversed(pending)
        return out


class Router:
    """Sends Discord events to the Sync that owns the thread."""

    def __init__(self, channel_id, owner):
        self.channel_id = int(channel_id)
        self.owner = str(owner)
        self.syncs = []

    def owner_of(self, thread):
        return next((s for s in self.syncs if thread in s.threads), None)

    def ours(self, channel):
        return getattr(channel, "parent_id", None) == self.channel_id  # threads only

    async def on_message(self, msg):
        if msg.author.bot or not self.ours(msg.channel):
            return
        if not msg.content.strip() and not getattr(msg, "attachments", None):
            return
        answer = await answer_from(msg, str(msg.channel.id), self.owner)
        sync = self.owner_of(answer.thread)
        if sync:
            await sync.handle(answer)
        elif answer.author == self.owner and self.syncs:
            await self.syncs[0].handle(answer)  # tells the owner the thread has no open question

    async def on_interaction(self, interaction):
        cid = (interaction.data or {}).get("custom_id", "")
        if not cid.startswith(BUTTON) or not self.ours(interaction.channel):
            return
        # Discord drops a press not acknowledged within 3 seconds; log how late this one arrived.
        created = getattr(interaction, "created_at", None)
        late = (datetime.now(timezone.utc) - created).total_seconds() if created else 0.0
        if late > 2:
            log.warning("button press reached the bot %.1fs after it was made", late)
        try:
            await interaction.response.defer()
        except discord.NotFound:  # expired: Discord shows "didn't respond", but the answer still counts
            log.warning("button press expired before it was acknowledged; recording it anyway")
        question, _, letter = cid[len(BUTTON):].rpartition(":")  # older buttons carry no id
        if sync := self.owner_of(str(interaction.channel.id)):
            await sync.handle(Answer(str(interaction.channel.id), "", str(interaction.user.id),
                                     option=letter, question=question or None))

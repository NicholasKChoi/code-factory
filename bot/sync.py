"""Keeps a QUESTIONS.md board and a chat transport in step.

The board is the source of truth. Each item without a thread gets posted; each thread no live item
holds gets closed; each owner reply or button press becomes the answer of the item that owns its
thread, through board.set_answer, except a press on a button an earlier item left in the thread,
which is refused. An item with `followup: Q<n>` is posted into the thread Q<n> owns, when it owns an
open one, and takes that thread over, so deleting Q<n> does not close it; a thread closes once no
live item holds it. A transport only moves messages: Discord in production, FakeTransport in tests and
the terminal driver (fake.py). An item answered outside Discord (in the terminal, or by editing the
board) has its thread archived with the answer quoted, so the owner's phone does not show it as
still waiting; the thread stays mapped until the manager deletes the item or a follow-up takes it. A closed thread is deleted once delete_after seconds have passed
(None keeps it); the close times live in the state file, so a restart does not reset the delay. Files the owner attaches are saved under reports/attachments/ next to
the board and cited in the answer. A queued item (over PROJECT.md maxOpenQuestions, board.py) is not
posted until board.py promotes it.
"""
import asyncio
import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Awaitable, Callable, Protocol

import board

OPTION = re.compile(r"^\s*([A-Z])\)\s*(.+?)\s*$")
UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")
ANSWER_MAX = 1500  # quoted answer in a closing message; Discord caps a message at 2000


@dataclass
class Answer:
    thread: str
    text: str
    author: str
    option: str | None = None  # option letter when the owner pressed a button
    question: str | None = None  # item id a pressed button carries; None on buttons without one
    files: list = field(default_factory=list)  # (filename, bytes) the owner attached


class Transport(Protocol):
    async def post(self, item: board.Item) -> str:
        """Opens a thread for the item and returns its id."""

    async def post_into(self, thread: str, item: board.Item) -> bool:
        """Posts the item's question into an existing thread, reopening it when archived; False when
        the thread is gone."""

    async def reply(self, thread: str, text: str) -> None: ...

    async def close(self, thread: str, text: str) -> None:
        """Posts text, then archives the thread."""

    async def delete(self, thread: str) -> None:
        """Deletes the thread; a thread that is already gone is not an error."""

    async def missed(self, threads: dict[str, str]) -> list[Answer]:
        """Returns owner replies sent to these threads while the bot was not running."""


def options(item):
    """Splits "A) x | B) y" into [("A", "x"), ("B", "y")]."""
    out = []
    for part in item.fields.get("options", "").split(" | "):
        if m := OPTION.match(part):
            out.append((m.group(1), m.group(2)))
    return out


class Sync:
    def __init__(self, board_path, transport: Transport, owner: str, state_path,
                 on_answer: Callable[[str], Awaitable[None]] | None = None,
                 delete_after: float | None = None, clock: Callable[[], float] = time.time):
        self.path = board_path
        self.transport = transport
        self.owner = owner
        self.state_path = state_path
        self.on_answer = on_answer
        self.delete_after = delete_after
        self.clock = clock
        self.threads = {}  # thread id -> question id, for every thread the bot has open
        self.closed = {}  # thread id -> when it was closed, for threads not yet deleted
        self.settled = {}  # thread id -> the outside answer already announced in it
        self.lock = asyncio.Lock()
        try:
            with open(state_path) as f:
                state = json.load(f)
        except FileNotFoundError:
            state = {}
        if "open" in state:
            self.threads, self.closed = state["open"], state.get("closed", {})
            self.settled = state.get("settled", {})
        else:  # the older format: a flat map of open threads
            self.threads = state

    def save(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"open": self.threads, "closed": self.closed, "settled": self.settled}, f,
                      indent=1, sort_keys=True)
        os.replace(tmp, self.state_path)

    async def close(self, thread, text):
        await self.transport.close(thread, text)
        if self.delete_after is not None:
            self.closed[thread] = self.clock()

    async def settle(self, thread, item):
        """Archives the thread of an item answered outside Discord, quoting the answer once."""
        source = item.fields.get("answered", "").rpartition(" ")[2]
        if not item.answer or source == "discord" or self.settled.get(thread) == item.answer:
            return
        quoted = "\n".join("> " + line for line in item.answer.splitlines())
        if len(quoted) > ANSWER_MAX:
            quoted = quoted[:ANSWER_MAX - 1] + "…"
        await self.transport.close(thread, f"{item.id} was answered outside Discord:\n{quoted}")
        self.settled[thread] = item.answer

    async def purge(self):
        """Deletes closed threads older than delete_after."""
        if self.delete_after is None or not self.closed:
            return
        async with self.lock:
            now = self.clock()
            due = [t for t, at in self.closed.items() if now - at >= self.delete_after]
            for thread in due:
                await self.transport.delete(thread)
                del self.closed[thread]
            if due:
                self.save()

    def read(self):
        with open(self.path) as f:
            return board.parse(f.read())

    def own(self, items):
        """Maps each thread on the board to its owner: of the items carrying it, the one no other
        names in followup. When that leaves none or several, the current owner stays if it is one of
        them, else the first. A changed owner drops the thread's settled mark."""
        holders = {}
        for item in items:
            if thread := item.fields.get("thread"):
                holders.setdefault(thread, []).append(item)
        for thread, held in holders.items():
            named = {i.fields.get("followup") for i in held}
            free = [i.id for i in held if i.id not in named]
            current = self.threads.get(thread)
            if len(free) == 1:
                owner = free[0]
            elif current in {i.id for i in held}:
                owner = current
            else:
                owner = free[0] if free else held[0].id
            if owner != current:
                self.threads[thread] = owner
                self.settled.pop(thread, None)

    def followed(self, item):
        """The open thread the item named in followup owns, or None."""
        named = item.fields.get("followup")
        return next((t for t, q in self.threads.items() if q == named), None) if named else None

    async def post(self, item):
        thread = self.followed(item)
        reused = bool(thread) and await self.transport.post_into(thread, item)
        if not reused:
            thread = await self.transport.post(item)
        try:
            board.update(self.path, lambda b: board.set_fields(b, item.id, {"thread": thread}))
        except KeyError:  # deleted while posting
            if not reused:
                await self.close(thread, f"{item.id} was withdrawn.")
            else:  # the thread stays with its owner
                notice = self.transport.close if thread in self.settled else self.transport.reply
                await notice(thread, f"{item.id} was withdrawn.")
            return
        self.threads[thread] = item.id
        if reused:
            self.settled.pop(thread, None)

    async def reconcile(self):
        async with self.lock:
            items = self.read().items
            self.own(items)
            for item in items:
                thread = item.fields.get("thread")
                if thread:
                    if self.threads.get(thread) == item.id:
                        await self.settle(thread, item)
                    continue
                if item.answer:  # answered before it was ever posted: nothing to ask
                    continue
                if item.fields.get("queued"):  # over the cap: posts once board.py promotes it
                    continue
                await self.post(item)
            live = {i.fields.get("thread") for i in self.read().items}
            for thread, qid in list(self.threads.items()):
                if thread not in live:
                    await self.close(thread, f"{qid} is closed.")
                    del self.threads[thread]
                    self.settled.pop(thread, None)
            self.save()
        await self.purge()

    def attach(self, qid, files):
        """Saves files under reports/attachments/ beside the board; returns paths relative to it."""
        root = os.path.dirname(os.path.abspath(self.path))
        folder = os.path.join(root, "reports", "attachments")
        os.makedirs(folder, exist_ok=True)
        out = []
        for name, data in files:
            base = UNSAFE.sub("_", os.path.basename(name)).lstrip(".") or "file"
            stem, ext = os.path.splitext(base)
            path, n = os.path.join(folder, f"{qid}-{base}"), 1
            while os.path.exists(path):
                n += 1
                path = os.path.join(folder, f"{qid}-{stem}-{n}{ext}")
            with open(path, "wb") as f:
                f.write(data)
            out.append(os.path.relpath(path, root))
        return out

    async def handle(self, answer: Answer):
        if answer.author != self.owner:
            return
        async with self.lock:
            qid = self.threads.get(answer.thread)
            if qid is None:
                await self.transport.reply(answer.thread, "This thread has no open question.")
                return
            if answer.question and answer.question != qid:  # a button left from an earlier item
                await self.transport.reply(
                    answer.thread, f"{answer.question} is closed; tap an option on {qid} instead.")
                return
            text = answer.text
            item = self.read().get(qid)
            if answer.option and item:
                text = next((f"{k}) {v}" for k, v in options(item) if k == answer.option), text)
            if answer.files and item:
                cited = [f"Attached: {p}" for p in self.attach(qid, answer.files)]
                text = "\n".join([text, *cited]).strip()
            outcome = board.update(
                self.path, lambda b: board.set_answer(b, qid, text, "discord", answer.thread))
        if outcome == "set":
            await self.transport.reply(answer.thread, f"Recorded for {qid}.")
            if self.on_answer:
                await self.on_answer(qid)
        elif outcome == "unchanged":
            await self.transport.reply(answer.thread, f"{qid} already has this answer.")
        else:
            await self.transport.reply(answer.thread, f"{qid} is closed; this answer was not recorded.")

    async def start(self):
        """Catches up after downtime: posts and closes threads, then applies missed replies."""
        await self.reconcile()
        for answer in await self.transport.missed(dict(self.threads)):
            await self.handle(answer)

    async def watch(self, interval=2.0):
        """Reconciles whenever the board file changes, and deletes closed threads when due."""
        seen = None
        while True:
            try:
                st = os.stat(self.path)
                stamp = (st.st_mtime_ns, st.st_size, st.st_ino)
            except FileNotFoundError:
                stamp = None
            if stamp and stamp != seen:
                seen = stamp
                await self.reconcile()
            else:
                await self.purge()
            await asyncio.sleep(interval)

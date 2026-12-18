#!/usr/bin/env python3
"""A terminal stand-in for Discord, to try the bot without a server.

Usage: fake.py <QUESTIONS.md> [state.json]

Prints each post, reply, close, delete, and channel message the bot makes, and reads owner
actions from stdin:
  reply <thread|Q-id> <text>     a free-text reply from the owner
  tap <thread|Q-id> <letter>     a button press
  attach <thread|Q-id> <path>    an owner reply carrying that file
  stranger <thread|Q-id> <text>  a reply from someone else (ignored by the bot)
  threads                        list open threads
  quit
Edit the board in another terminal (board.py add/delete) and watch the bot react.
"""
import asyncio
import itertools
import os
import sys
import tempfile

from sync import Answer, Sync, options

OWNER = "owner"


class FakeTransport:
    def __init__(self, out=None):
        self.out = out or (lambda line: None)
        self.ids = itertools.count(1001)
        self.posts = {}      # thread id -> item question
        self.into = []       # (thread id, item id) for each question posted into an existing thread
        self.replies = []    # (thread id, text)
        self.closed = []     # (thread id, text)
        self.deleted = []    # thread ids
        self.pending = []    # answers sent while the bot was "down", for missed()
        self.messages = []   # channel messages, owner mention included
        self.mention = f"<@{OWNER}> "

    async def post(self, item):
        thread = str(next(self.ids))
        self.posts[thread] = item.question
        self.show(thread, item)
        return thread

    async def post_into(self, thread, item):
        if thread in self.deleted:
            return False
        self.into.append((thread, item.id))
        self.show(thread, item)
        return True

    def show(self, thread, item):
        buttons = " ".join(f"[{k}]" for k, _ in options(item))
        self.out(f"post {thread}: {item.id}: {item.question} | blocks: "
                 f"{item.fields.get('blocks', '')} {buttons}")

    async def reply(self, thread, text):
        self.replies.append((thread, text))
        self.out(f"reply {thread}: {text}")

    async def close(self, thread, text):
        self.closed.append((thread, text))
        self.out(f"close {thread}: {text}")

    async def delete(self, thread):
        self.deleted.append(thread)
        self.out(f"delete {thread}")

    async def post_message(self, text):
        self.messages.append(self.mention + text)
        self.out(f"message: {self.mention + text}")

    async def thread_url(self, thread):
        return f"https://discord.test/channels/fake/{thread}"

    async def missed(self, threads):
        out = [a for a in self.pending if a.thread in threads]
        self.pending = [a for a in self.pending if a.thread not in threads]
        return out


async def main(argv):
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 1
    path = argv[0]
    state = argv[1] if len(argv) > 1 else os.path.join(tempfile.mkdtemp(), "threads.json")
    transport = FakeTransport(lambda line: print(line, flush=True))

    async def answered(qid):
        print(f"notify manager: {qid} answered", flush=True)

    sync = Sync(path, transport, OWNER, state, answered)
    await sync.start()
    watcher = asyncio.create_task(sync.watch(0.5))
    loop = asyncio.get_running_loop()
    while line := await loop.run_in_executor(None, sys.stdin.readline):
        cmd, _, rest = line.strip().partition(" ")
        target, _, text = rest.partition(" ")
        thread = next((t for t, q in sync.threads.items() if q == target), target)
        if cmd == "quit":
            break
        elif cmd == "threads":
            for t, q in sorted(sync.threads.items()):
                print(f"{t}\t{q}", flush=True)
        elif cmd in ("reply", "stranger") and text:
            await sync.handle(Answer(thread, text, OWNER if cmd == "reply" else "stranger"))
        elif cmd == "attach" and text:
            with open(text.strip(), "rb") as f:
                files = [(os.path.basename(text.strip()), f.read())]
            await sync.handle(Answer(thread, "", OWNER, files=files))
        elif cmd == "tap" and text:
            await sync.handle(Answer(thread, text, OWNER, option=text.strip().upper()))
        elif cmd:
            print(f"unknown: {line.strip()}", flush=True)
    watcher.cancel()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))

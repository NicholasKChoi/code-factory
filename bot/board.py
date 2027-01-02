#!/usr/bin/env python3
"""Reads and edits a project's QUESTIONS.md board (format: templates/QUESTIONS.md).

Usage:
  board.py <QUESTIONS.md> list                      id, kind, state, blocks, question; tab-separated
  board.py <QUESTIONS.md> get <id>                  fields as key=value lines, then body and answer
  board.py <QUESTIONS.md> add question=<q> key=value ...
                                                    append an item, body from stdin; prints the id
  board.py <QUESTIONS.md> set <id> key=value ...    change fields of one item (empty value deletes)

add and set gloss each bare id in blocks with its title from TASK-GRAPH.md, ARCHIVE.md, or
MILESTONES.md beside the board: "SGS-014" becomes "SGS-014 (gather-rate data file)".
  board.py <QUESTIONS.md> answer <id> <source> [thread]
                                                    record the answer from stdin; prints set,
                                                    unchanged, or gone
  board.py <QUESTIONS.md> delete <id> [--unanswered]
                                                    remove an item once its answer is routed; with
                                                    --unanswered, an item answered when the write
                                                    lock is taken is refused: the board is left
                                                    unchanged, the reason goes to stderr, and the
                                                    exit is 3
  board.py <QUESTIONS.md> free                      open slots under the cap: a number, or `none`
                                                    when there is no cap

Cap: PROJECT.md `maxOpenQuestions` beside the board (missing, 0, or none: no cap). An open item has
no answer and no `queued` field. add files a decision or confirmation past the cap as queued
(`queued: yes`, listed as `queued`, not posted by the bot) and says so on stderr; a handoff or repro
item, which blocks work only the owner can unblock, is always open. After every write, queued items
are promoted while there is room, by `priority` (high, standard, low; default standard), then
oldest id first.

Every write holds a lock in the per-user state dir (${XDG_STATE_HOME:-~/.local/state}/code-factory,
whatever TMPDIR is) and replaces the file atomically, so the bot and the manager's scripts never
interleave. When the lock cannot be taken the write fails; it never runs unlocked. Field values may
not contain newlines. A `links` value is up to 5 distinct space-separated https:// URLs; add and set
refuse any other form, and keep a repeated URL once, in first-seen order.

Two fields let scripts/answers.py apply a tapped answer with no manager session (its header says how):
`backlog=<line>`, the 1-based line of the one untagged BACKLOG.md item a triage question is about, stored as a
digest of the item's text so the item is still found once lines move; any other line is refused.
`criterion=<M1.2>`, the exit criterion that the option `Done` closes.

One field belongs to the triage digest item: `digest=<d>=<tag>[/<priority>] ...`, 1 to DIGEST_MAX backlog
entries (`d` a digest, tag bug, chore, debug, docs, milestone, or drop, priority blocker, high, medium, or
low and only on bug or chore). `auto=<YYYY-MM-DDTHH:MMZ>` or `auto=off` is an item's auto-accept deadline.
"""
import hashlib
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import mdtable  # noqa: E402
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone

HEADING = re.compile(r"^## (Q\d+): (.*)$", re.M)
FIELD = re.compile(r"^([a-z]+): ?(.*)$")
ANSWER = re.compile(r"^### Answer[ \t]*\n?", re.M)
NEXT = re.compile(r"^next: Q(\d+)[ \t]*$", re.M)
GLOSS_MAX = 60
FIELD_ORDER = ["kind", "blocks", "options", "recommendation", "research", "links", "priority",
               "queued", "followup", "backlog", "criterion", "digest", "auto", "thread", "answered"]
LINKS_MAX = 5
QID = re.compile(r"Q\d+")
CRITERION = re.compile(r"M\d+\.\w+")
DIGEST_MAX = 6
DIGEST_ENTRY = re.compile(r"([0-9a-f]{12})=(bug|chore|debug|docs|milestone|drop)(?:/(blocker|high|medium|low))?")
AUTO = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", re.ASCII)
BLOCKERS = ("handoff", "repro")
PRIORITY = {"high": 0, "standard": 1, "low": 2}


@dataclass
class Item:
    id: str
    question: str
    fields: dict = field(default_factory=dict)
    body: str = "\n"
    answer_raw: str | None = None
    raw: str | None = None  # source text; None once edited, so render rebuilds it

    @property
    def answer(self):
        return (self.answer_raw or "").strip()

    def render(self):
        if self.raw is not None:
            return self.raw
        out = f"## {self.id}: {self.question}\n"
        out += "".join(f"{k}: {v}\n" for k, v in self.fields.items())
        out += self.body if self.body.strip() else "\n"
        out += "### Answer\n" + (self.answer_raw or "")
        return out.rstrip("\n") + "\n\n"


@dataclass
class Board:
    preamble: str
    items: list

    def get(self, qid):
        return next((i for i in self.items if i.id == qid), None)

    def render(self):
        text = self.preamble + "".join(i.render() for i in self.items)
        return text.rstrip("\n") + "\n"


def parse(text):
    heads = list(HEADING.finditer(text))
    if not heads:
        return Board(text, [])
    items = []
    for n, m in enumerate(heads):
        end = heads[n + 1].start() if n + 1 < len(heads) else len(text)
        items.append(parse_item(m.group(1), m.group(2), text[m.start():end]))
    return Board(text[:heads[0].start()], items)


def parse_item(qid, question, chunk):
    lines = chunk.splitlines(keepends=True)[1:]
    fields = {}
    while lines and (m := FIELD.match(lines[0].rstrip("\n"))):
        fields[m.group(1)] = m.group(2).strip()
        lines.pop(0)
    rest = "".join(lines)
    m = ANSWER.search(rest)
    body, answer_raw = (rest[:m.start()], rest[m.end():]) if m else (rest, None)
    return Item(qid, question.strip(), fields, body, answer_raw, raw=chunk)


def check_value(v):
    if "\n" in v or "\r" in v:
        raise ValueError(f"value may not contain a newline: {v!r}")


def check_digest(value):
    entries = value.split(" ")
    if len(entries) > DIGEST_MAX:
        raise ValueError(f"digest takes at most {DIGEST_MAX} entries: {value}")
    seen = set()
    for entry in entries:
        m = DIGEST_ENTRY.fullmatch(entry)
        if not m:
            raise ValueError(f"digest entries are <d>=<tag> or <d>=<tag>/<priority>: {entry!r}")
        if m.group(3) and m.group(2) not in ("bug", "chore"):
            raise ValueError(f"digest priority only goes with tag bug or chore: {entry}")
        if m.group(1) in seen:
            raise ValueError(f"digest repeats an entry: {m.group(1)}")
        seen.add(m.group(1))


def valid_auto(value):
    if value == "off":
        return True
    try:
        return bool(AUTO.fullmatch(value)) and bool(datetime.strptime(value, "%Y-%m-%dT%H:%MZ"))
    except ValueError:
        return False


def check_fields(fields):
    """Validates field values; returns the fields with `links` deduplicated in first-seen order."""
    for v in fields.values():
        check_value(v)
    if fields.get("followup") and not QID.fullmatch(fields["followup"]):
        raise ValueError(f"followup must be one question id like Q12: {fields['followup']}")
    if fields.get("criterion") and not CRITERION.fullmatch(fields["criterion"]):
        raise ValueError(f"criterion must be one exit criterion id like M1.2: {fields['criterion']}")
    if fields.get("digest"):
        check_digest(fields["digest"])
    if fields.get("auto") and not valid_auto(fields["auto"]):
        raise ValueError(f"auto must be off or a UTC time like 2027-01-31T09:30Z: {fields['auto']}")
    if not fields.get("links"):
        return fields
    urls = list(dict.fromkeys(fields["links"].split()))
    if bad := [u for u in urls if not u.startswith("https://")]:
        raise ValueError(f"links must be https:// URLs separated by spaces: {bad[0]}")
    if len(urls) > LINKS_MAX:
        raise ValueError(f"links takes at most {LINKS_MAX} distinct URLs, got {len(urls)}")
    return dict(fields, links=" ".join(urls))


def digest(text):
    """Names a BACKLOG.md item by its text, whitespace aside."""
    return hashlib.sha1(" ".join(text.split()).encode()).hexdigest()[:12]


def backlog_digest(project_dir, line):
    """The digest of the untagged BACKLOG.md item that starts on the line."""
    import backlog
    factory = os.path.dirname(os.path.dirname(project_dir))
    text = next((t for n, t in backlog.blocks(factory) if str(n) == line), None)
    if text is None or backlog.tag(text) != "none":
        raise ValueError(f"backlog must be the line of an untagged BACKLOG.md item: {line}")
    return digest(text)


def ordered(fields):
    known = [k for k in FIELD_ORDER if k in fields]
    return {k: fields[k] for k in known + [k for k in fields if k not in FIELD_ORDER]}


def load_names(project_dir):
    """Maps task, milestone, and criterion ids to their titles from the project files."""
    names = {}
    for name in ("ARCHIVE.md", "TASK-GRAPH.md", "MILESTONES.md"):
        try:
            with open(os.path.join(project_dir, name)) as f:
                text = f.read()
        except FileNotFoundError:
            continue
        for m in re.finditer(r"^## (M\d+): (.+)$", text, re.M):
            names[m.group(1)] = m.group(2).strip()
        # Glosses only: a malformed row is skipped, never an error.
        for row in mdtable.rows(text, {"id"}, strict=False):
            title = row.get("title") or row.get("criterion")
            if row.get("id") and title:
                names[row["id"]] = title
    return names


def gloss(value, names):
    out = []
    for token in (t.strip() for t in value.split(",")):
        title = names.get(token)
        if title and "(" not in token:
            if len(title) > GLOSS_MAX:
                title = title[:GLOSS_MAX - 1].rstrip() + "…"
            token = f"{token} ({title})"
        out.append(token)
    return ", ".join(t for t in out if t)


def is_open(item):
    return not item.answer and not item.fields.get("queued")


def open_count(board):
    return sum(1 for i in board.items if is_open(i))


def load_cap(project_dir):
    """PROJECT.md maxOpenQuestions as an int, or None for no cap."""
    try:
        with open(os.path.join(project_dir, "PROJECT.md")) as f:
            m = re.search(r"^maxOpenQuestions:\s*([^\s#]*)", f.read(), re.M)
    except FileNotFoundError:
        return None
    if not m or m.group(1) in ("", "none", "0", '""'):
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None


def promote(board, cap):
    """Opens queued items, best priority then oldest first, while fewer than cap are open."""
    queued = [i for i in board.items if i.fields.get("queued") and not i.answer]
    room = len(queued) if cap is None else cap - open_count(board)
    queued.sort(key=lambda i: (PRIORITY.get(i.fields.get("priority", "standard"), 1), int(i.id[1:])))
    for item in queued[:max(room, 0)]:
        set_fields(board, item.id, {"queued": ""})


def add(board, question, fields, body="", names=None, cap=None):
    check_value(question)
    if fields.get("priority", "standard") not in PRIORITY:
        raise ValueError(f"priority must be high, standard, or low: {fields['priority']}")
    fields = {k: v for k, v in fields.items() if k != "queued"}
    if cap is not None and fields.get("kind") not in BLOCKERS and open_count(board) >= cap:
        fields["queued"] = "yes"
    fields = check_fields(fields)
    if fields.get("blocks") and names:
        fields = dict(fields, blocks=gloss(fields["blocks"], names))
    m = NEXT.search(board.preamble)
    used = [int(i.id[1:]) for i in board.items]
    n = max([int(m.group(1)) if m else 1] + [u + 1 for u in used])
    qid = f"Q{n}"
    if m:
        board.preamble = board.preamble[:m.start()] + f"next: Q{n + 1}" + board.preamble[m.end():]
    else:
        board.preamble = board.preamble.rstrip("\n") + f"\n\nnext: Q{n + 1}\n"
    if not board.preamble.endswith("\n\n"):
        board.preamble = board.preamble.rstrip("\n") + "\n\n"
    body = body.strip("\n")
    item = Item(qid, question.strip(), ordered({k: v for k, v in fields.items() if v}),
                f"\n{body}\n\n" if body else "\n", "", raw=None)
    if board.items and board.items[-1].raw is not None:
        board.items[-1].raw = board.items[-1].raw.rstrip("\n") + "\n\n"
    board.items.append(item)
    return qid


def set_fields(board, qid, fields, names=None):
    item = board.get(qid)
    if item is None:
        raise KeyError(qid)
    fields = check_fields(fields)
    if fields.get("blocks") and names:
        fields = dict(fields, blocks=gloss(fields["blocks"], names))
    new = dict(item.fields)
    for k, v in fields.items():
        if v:
            new[k] = v
        else:
            new.pop(k, None)
    if new != item.fields:
        item.fields = ordered(new)
        item.raw = None


def escape_answer(text):
    # A reply line starting with "#" could read as the next item's heading; "\#" renders the same.
    return "\n".join("\\" + l if l.lstrip().startswith("#") else l for l in text.strip().splitlines())


def set_answer(board, qid, text, source, thread=None, now=None):
    """Records the owner's answer. Returns "set", "unchanged", or "gone".

    "gone" means the item was deleted, or its id now belongs to a different thread, so a late
    reply in an old thread never answers a newer question.
    """
    item = board.get(qid)
    if item is None or (thread and item.fields.get("thread") not in (None, "", thread)):
        return "gone"
    text = escape_answer(text)
    check_value(source)
    if item.answer == text:
        return "unchanged"
    when = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%MZ")
    fields = dict(item.fields, answered=f"{when} {source}")
    if thread:
        fields["thread"] = thread
    item.fields = ordered(fields)
    item.answer_raw = text + "\n"
    item.raw = None
    return "set"


class Answered(Exception):
    pass


def delete(board, qid, unanswered=False):
    item = board.get(qid)
    if item is None:
        raise KeyError(qid)
    if unanswered and item.answer:
        raise Answered(qid)
    board.items.remove(item)


def state_dir():
    """The per-user state dir lock.py and drive-loop.py use; created when missing."""
    path = os.path.expanduser(os.path.join(os.environ.get("XDG_STATE_HOME") or "~/.local/state",
                                           "code-factory"))
    os.makedirs(path, exist_ok=True)
    return path


@contextmanager
def locked(path):
    """Holds an exclusive lock on path, keyed in state_dir() so every process of the user takes the
    same lock whatever its TMPDIR. Raises OSError when the lock cannot be taken."""
    import fcntl
    key = hashlib.sha1(os.path.realpath(path).encode()).hexdigest()[:16]
    with open(os.path.join(state_dir(), f"board-{key}.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def update(path, fn):
    """Applies fn(board) under the lock, promotes queued items while the cap allows, and writes only
    when the text changed. Returns fn's result."""
    cap = load_cap(os.path.dirname(os.path.abspath(path)))
    with locked(path):
        with open(path) as f:
            text = f.read()
        board = parse(text)
        result = fn(board)
        promote(board, cap)
        new = board.render()
        if new != text:
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), prefix=".board-")
            try:
                with os.fdopen(fd, "w") as f:
                    f.write(new)
                os.chmod(tmp, os.stat(path).st_mode & 0o777)
                os.replace(tmp, path)
            except BaseException:
                os.unlink(tmp)
                raise
        return result


def pairs(args):
    out = {}
    for a in args:
        k, sep, v = a.partition("=")
        if not sep:
            raise ValueError(f"expected key=value: {a}")
        out[k] = v
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 1
    path, cmd, args = argv[0], argv[1], argv[2:]
    if not os.path.isfile(path):
        print(f"no such file: {path}", file=sys.stderr)
        return 1
    try:
        if cmd == "list":
            with open(path) as f:
                for i in parse(f.read()).items:
                    state = "answered" if i.answer else "queued" if i.fields.get("queued") else "open"
                    print("\t".join([i.id, i.fields.get("kind", ""), state,
                                     i.fields.get("blocks", ""), i.question]))
        elif cmd == "get" and len(args) == 1:
            with open(path) as f:
                item = parse(f.read()).get(args[0])
            if item is None:
                raise KeyError(args[0])
            print(f"question={item.question}")
            for k, v in item.fields.items():
                print(f"{k}={v}")
            print(f"--- body\n{item.body.strip()}\n--- answer\n{item.answer}")
        elif cmd == "add" and args:
            kv = pairs(args)
            question = kv.pop("question", "")
            if not question:
                raise ValueError("add needs question=<text>")
            body = "" if sys.stdin.isatty() else sys.stdin.read()
            project = os.path.dirname(os.path.abspath(path))
            names, cap = load_names(project), load_cap(project)
            if kv.get("backlog"):
                kv["backlog"] = backlog_digest(project, kv["backlog"])
            qid = update(path, lambda b: add(b, question, kv, body, names, cap))
            with open(path) as f:
                item = parse(f.read()).get(qid)
            if item is not None and item.fields.get("queued"):
                print(f"{qid} queued: {cap} of {cap} open questions; it posts when one is answered",
                      file=sys.stderr)
            print(qid)
        elif cmd == "set" and len(args) >= 2:
            names = load_names(os.path.dirname(os.path.abspath(path)))
            update(path, lambda b: set_fields(b, args[0], pairs(args[1:]), names))
        elif cmd == "answer" and len(args) in (2, 3):
            text = sys.stdin.read()
            if not text.strip():
                raise ValueError("answer text on stdin is empty")
            thread = args[2] if len(args) == 3 else None
            print(update(path, lambda b: set_answer(b, args[0], text, args[1], thread)))
        elif cmd == "delete" and args and args[1:] in ([], ["--unanswered"]):
            update(path, lambda b: delete(b, args[0], unanswered=len(args) == 2))
        elif cmd == "free" and not args:
            cap = load_cap(os.path.dirname(os.path.abspath(path)))
            with open(path) as f:
                n = open_count(parse(f.read()))
            print("none" if cap is None else max(cap - n, 0))
        else:
            print(f"unknown command or wrong arguments: {cmd}", file=sys.stderr)
            return 1
    except Answered as e:
        print(f"not deleted: {e.args[0]} is answered", file=sys.stderr)
        return 3
    except KeyError as e:
        print(f"no such item: {e.args[0]}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    except OSError as e:
        print(f"{cmd} failed: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

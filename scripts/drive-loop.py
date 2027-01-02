#!/usr/bin/env python3
"""Runs manager passes (`drive once`: the next stage of whichever pipeline has work, stopping at its
terminal stages) until a pass changes nothing, one loop per project at a time. A pass is a fresh
headless session, or the pass driver (below). Each pass reads its state from the files, so no
conversation carries over.
Usage: drive-loop.py [--from-answer] <PROJECT_DIR>
  --from-answer  started by the question bot: wait CODE_FACTORY_DRIVE_DEBOUNCE seconds (default
                 60) so answers sent together share a pass; if a loop is already running, ask it
                 for one more pass instead; if an interactive manager holds the manager lock,
                 leave a drive request (below) and exit 0.
Env: CODE_FACTORY_DRIVE_MODEL (default sonnet), CODE_FACTORY_DRIVE_MAX (default 20 passes),
     CODE_FACTORY_DRIVE_RETRY_WAIT (default 60 seconds before retrying a failed pass),
     CODE_FACTORY_DRIVE_LIMIT_WAIT (default 21600: longest wait for a usage-limit reset),
     CODE_FACTORY_DRIVE_CONTEXT_CAP (default 400000 tokens; 0 turns the cap off; any other value
     below 100000, or a value that is not a decimal integer of at most 18 significant digits,
     exits 2 before any lock is taken),
     CODE_FACTORY_DRIVE_USAGE_CAP (default 0.9: the share of a plan usage window a drive may reach;
     off or 0 turns it off; any other value that usage-cap.py rejects exits 2 before any lock is
     taken; see Usage cap below),
     CLAUDE_BIN (default claude). Each pass is logged to <PROJECT_DIR>/reports/drive-<time>.md
     (<time> is YYYYMMDD-HHMMSS, plus _NN when that name is taken) with its cost, the running total of pass costs (USD, 4 decimal places at most), and
     `context=<peak|->`, the largest top-level context (input plus cache tokens) in its stream; the
     log ends with the loop total. Its first line is `HH:MM board: Q<n> <QUESTIONS.md path>` (the
     board's `next:` id when the loop started), or `HH:MM board: none` when the board has no such line.
Every session starts in run_claude, without the loop's lock descriptor: with --plugin-dir when
code-factory is not an installed plugin, --strict-mcp-config with an empty --mcp-config, every
other enabled plugin disabled and the agent-cap-guard, agent-foreground-guard, and agent-phase
PreToolUse hooks registered for the Agent tool (each hook command names the guard's .py or .sh as
plugin.py resolves it at that session's start), all through one --settings value, and
env CODE_FACTORY_DRIVE_PASS=1, CODE_FACTORY_DRIVE_STREAM (the stream file),
CODE_FACTORY_DRIVE_CONTEXT_CAP (the cap, 0 when off), CODE_FACTORY_DRIVE_USAGE_CAP (the usage cap,
`off` when off), CODE_FACTORY_DRIVE_PROJECT (the project dir), CODE_FACTORY_DRIVE_PHASE (`drive-loop
pass <n> of <max>`, or `drive-loop discovery`: agent-phase.py's phase prefix), and
ENABLE_CLAUDEAI_MCP_SERVERS=false. A
session whose init event still lists a plugin other than code-factory and builtins, or an MCP
server, gets an `issue:` line. Before each session the loop removes the cap marker <stream>.cap
(a path there that is not a regular file is left alone, logged as an `issue:`, and not read).
When the session leaves the marker (pass-context.py check over the cap), the loop logs a `cap:`
line; after an ok pass the pass counts as changed, and two such passes in a row that leave the
state unchanged stop the loop with exit 1. A pass with no marker whose peak reached the cap gets an
`issue:` line. A failed pass (CLI error, error result, or manage command not loaded) never counts as
a pass that changed nothing: it is retried once, and the loop stops with exit 1 on a second failure
in a row, or at once when the plugin did not load or the text of the pass's last result event holds
ERR_PROXY_TUNNEL (the sandbox proxy refused the model API; the stop line names python3 allow.py
--with-network). Each pass runs with CODE_FACTORY_DRIVE_PASS=1,
so its own lock release leaves the loop's lock in place; the loop never exports it, so its own
release does release. Before each pass the loop runs CODE_FACTORY_DRIVE_PASS=1 next.py, which
then never picks `discover`; a pass that changes nothing while next.py reported a `forced: yes` pick (including any pick made while an answered board item exists) skipped visible
work, so it is rerun once, and a second such pass stops the loop with exit 1. A pass whose stream
shows an agent launched in the background with no completion notification by its result event gets
an `issue:` line in the log; when the pass succeeded it also counts as a pass that changed something,
so the next pass runs at once (within the pass cap). An answer queued after the last pass
(while the loop was ending) starts the loop again: the loop resolves drive-loop (.py or .sh, through
plugin.py) by its absolute path and execs it with the same project; with neither form
present it prints a stderr line naming drive-loop, leaves a drive request, and exits 1. A
`pick: wait` from next.py (nothing can move until the owner answers) ends the loop before the pass
with exit 0 and no claude session started, logged as `pass <n> not run: next.py pick wait (<why>)`.
Loop-start discovery: after the locks, the debounce, and a yield check, and before pass 1, the
loop takes a non-blocking flock on <state>/discovery-<fkey>.lock (fkey: the first 16 hex digits of
the SHA-1 of the factory dir's real path, the project dir's grandparent), created when absent, and
holds it through `discovery.py due` and the session it starts; it is released before pass 1. Held
by another loop: `discovery: skipped (another loop of this repo holds the discovery lock)`. The
path cannot be opened or locked: `issue: discovery lock unusable (<path>); discovery skipped`.
`due` exit 1: `discovery: not due`; any exit but 0 or 1: `issue: discovery.py due exited <rc>;
discovery skipped`. Exit 0: one `/code-factory:manage <slug> discover` session through
run_claude, which inherits neither this flock's descriptor nor the loop's own lock descriptor, logged as
`discovery: <ok|error|noplugin> due=<scanner,...> total=<shown> session=... cost=... turns=...
context=...[ error=...] | <headline>`, then the pass's extras and cap-peak `issue:` lines with
`discovery` in place of `pass <n>`; its cap marker is not read. It is not a pass: it counts toward
no pass cap, retry, or fingerprint, and its cost is in the loop total. An error session goes on to
pass 1 with no retry; a noplugin one logs `stopped: discovery session failed (noplugin); answers
are still waiting`, queues a pass for the next start, runs no pass, and exits 1.
A live yield request (`lock.py yield-requested`: an interactive `lock.py acquire --wait` is waiting
for this loop's lock) ends the loop before its next pass, or before its first, with exit 0; the
running pass and any retry or usage-limit sleep finish first. The loop does not restart for a
queued answer; it leaves a drive request instead.
Plugin check: the loop checks that every plugin script it calls exists, its own file included (the
literal-path files in plugin_files, and lock and the three guards, either form, in plugin_resolved),
always under the plugin root's absolute path. Each lock call resolves the lock script at that call.
At start, before code-repo.py and any lock, a missing script stops the loop: it writes a log
holding `stopped: the plugin install is incomplete: <name> is missing from <dir>`, `total cost: 0`,
and `ended`, prints the log path, prints one stderr line naming the script, and exits 1, with no lock
taken, no session, and no drive request. After the locks, the debounce, and the log (before the
yield check and discovery), and again at the top of every pass iteration (so before every session
and usage probe), a missing script ends the loop like a yield: it logs `plugin-updated: <name> is
missing from <dir>; ...`, ends with the usual total, releases its locks, and leaves a drive request,
so the bot starts it again on the updated plugin; exit 0, or 1 when the request write fails. When
the missing script is lock or plugin.py, the release fails. A plugin-updated end whose release
fails goes on: with its renewer stopped, it waits CODE_FACTORY_LOCK_LEASE seconds (a positive
integer, else 60) before it writes the request, so the lease has lapsed by then; an end whose
release succeeds writes it at once.
Drive request: the file control.py leaves (<state>/drive-<key>.request, here with source=drive-loop),
from which the question bot starts the loop again once no interactive manager holds or waits for the
lock. It replaces any request already there atomically. The loop
writes it only after it has released its flock and, at a yield or plugin-updated stop, the manager
lock (a plugin-updated stop that cannot release it waits out the lease instead), so no start
after the write finds this loop's flock or manager lock held. A write that fails prints a stderr
line naming the request path and exits 1.
Pass driver: the loop reads `passDriver` once, at start, from the front matter of the factory's
REPO.md (a trailing `# comment` and surrounding whitespace dropped). With the value `script`, a pass
whose next.py pick is `run` runs `python3 scripts/run-pass.py <PROJECT_DIR>`
instead of a session; any other value, a missing field or file, every other pick,
and loop-start discovery run sessions. Before each pick the loop then also runs answers.py, which applies the answered
board items whose effect is fixed (its header is the contract), and logs each line it prints; what it applied is
not a pass and not that pass's change. A pick of `continue` or `run` that answered items are all that needs a
manager for runs as an answers session instead of `drive once`: `/code-factory:manage <slug> answers`, which applies
the answers and ends, so the next pick gives the work they freed to the driver. That is a `continue` pick whose `why:` names
an answered item, and a driver exit 10 whose reason is only answered items. After a pass that changed nothing
despite a forced pick, it is `drive once` again. The driver runs from the code repo without the loop's lock
descriptor, its stdout and stderr in the stream file, with env CODE_FACTORY_DRIVE_PASS=1, the loop's
CODE_FACTORY_LOCK_OWNER, ENABLE_CLAUDEAI_MCP_SERVERS=false, and CODE_FACTORY_DRIVE_CLAUDE_ARGS, a JSON
array of the plugin and MCP flags run_claude gives a session, plus its --settings flag when another
plugin is enabled, holding only the map that disables it, never the hook (only the driver gets it).
On every driver exit the loop first logs each `agent: ...` line the driver printed as
`HH:MM agent: ...`, in its order, and adds the driver's `cost:` (`-` when missing or not a number) to
the total. Exit 10 (needs-manager) then logs `driver: needs-manager (<reason>), cost <usd>; ...` and
runs the usual `drive once` session as the same pass, which decides the pass as any session does,
its changed= judged against the fingerprint taken before the driver ran. Any other exit logs a pass
line `session=driver cost=<usd> turns=- context=-[ error=<reason> (exit <rc>|signal <n>)] |
<headline>`, `ok` on exit 0, else `error`, changed= from the fingerprint (never the driver's
`changed:`). The stream checks of a session (context peak, cap marker, extras, unfinished agents)
do not apply to it. Exit 0 is an ok pass; exit 1 with `reason: usage-limit` takes the usage-limit
wait, its reset the `limit:` epoch when that is in the future, else an hour from now; any other
exit is a failed pass.
Usage cap: no pass starts while a plan usage window is at or over the cap. After next.py's pick and
before the pass, the loop runs usage-cap.py on the latest usage reading: the last session's stream,
or, when that holds no current reading (a driver pass, a loop start, a window that has reset since),
the usage probe's. The probe is one `claude -p` turn on haiku (--max-turns 1, the sessions' MCP and
plugin flags, no hook, stream-json into <state>/drive-<key>.usage); its cost is in the loop total,
and it is not a pass. It runs at most once between two sessions or waits. An over reading logs
`usage cap before pass <n>: <window> at <pct>% of <cap>%; paused until HH:MM`, sleeps until two
minutes after the window's reset (at most CODE_FACTORY_DRIVE_LIMIT_WAIT), then probes again and
redoes the pick. A fourth over reading in a row with no pass between logs `stopped: usage cap before
pass <n>: <window> at <pct>% of <cap>% after 3 waits` and exits 1. In a pass, agent-cap-guard.py denies new units of work at the cap; an ok
pass whose stream ends at or over the cap counts as changed, so the next pass resumes it after the
wait. The cap leaves the 100% usage-limit handling below as it is.
"""
import calendar
import fcntl
import glob
import hashlib
import importlib.util
import json
import math
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from decimal import Decimal

NAME = "drive-loop.py"
USAGE = "usage: drive-loop.py [--from-answer] <PROJECT_DIR>"

# The scripts this loop calls by literal path, and those it reaches through plugin.py's script_cmd
# (either form serves). A port that changes a call line edits these lists with it.
plugin_files = ["drive-loop.py", "code-repo.py", "next.py", "discovery.py", "usage-cap.py", "run-pass.py", "answers.py",
                "plugin.py"]
guards = ["agent-cap-guard", "agent-foreground-guard", "agent-phase"]   # in hook order
plugin_resolved = ["lock", *guards]

# A driver `reason:` that names only answered board items, and a next.py `why:` that names one.
ONLY_ANSWERS = re.compile(r"answered board item Q\d+( names no task)?(; answered board item Q\d+( names no task)?)*")
ANSWERED = re.compile(r"\banswered Q\d+")

RENEW_EVERY = 20  # seconds between lease renewals


class Signalled(Exception):
    def __init__(self, signum):
        super().__init__(signum)
        self.signum = signum


class Stop(Exception):
    """Ends the loop with an exit code."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


# A SIGINT that reaches the loop while it waits on a child (a session, a lock call, a sleep) is held
# until the child ends, and dropped unless the child itself died of it, as bash treats a script's
# foreground child: a SIGINT sent to the loop alone does not cut a pass short.
_waiting = 0
_pending_int = False


def _on_signal(signum, frame):
    global _pending_int
    if signum == signal.SIGINT and _waiting:
        _pending_int = True
        return
    raise Signalled(signum)


def _main_thread():
    return threading.current_thread() is threading.main_thread()


class _Wait:
    def __enter__(self):
        global _waiting
        if _main_thread():
            _waiting += 1

    def __exit__(self, *exc):
        global _waiting
        if _main_thread():
            _waiting -= 1
        return False


def _after_child(rc):
    global _pending_int
    if _main_thread() and _pending_int and not _waiting:
        _pending_int = False
        if rc == -signal.SIGINT:
            raise Signalled(signal.SIGINT)


def child(cmd, capture=False, stdout=None, stderr=None, env=None):
    """Runs cmd to its end and returns (exit status, 128 + n for a death by signal n; stdout text when
    capture). A signal that ends the loop leaves the child running."""
    try:
        with _Wait():
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE if capture else stdout, stderr=stderr, env=env)
            out, _ = proc.communicate()
    except OSError as e:
        # A command that cannot start reports where its stderr would have gone, as a shell does.
        target = stdout if stderr == subprocess.STDOUT else stderr
        message = "%s: %s: %s\n" % (NAME, cmd[0], e.strerror or e)
        if target is None:
            sys.stderr.write(message)
            sys.stderr.flush()
        elif hasattr(target, "write"):
            target.write(message)
        _after_child(0)
        return (127 if isinstance(e, FileNotFoundError) else 126), ""
    _after_child(proc.returncode)
    rc = 128 - proc.returncode if proc.returncode < 0 else proc.returncode
    text = out.decode(errors="surrogateescape") if capture else ""
    return rc, text.rstrip("\n")


def pause(seconds):
    with _Wait():
        time.sleep(max(seconds, 0))   # a reset still past after limit_reset's one-day roll
    _after_child(0)


def hm():
    return time.strftime("%H:%M")


def sha_key(text):
    return hashlib.sha1(os.fsencode(text)).hexdigest()[:16]


def touch(path):
    try:
        with open(path, "a"):
            pass
        os.utime(path, None)
    except OSError as e:
        print("touch: cannot touch '%s': %s" % (path, e.strerror), file=sys.stderr, flush=True)
        raise Stop(1)


def makedirs(path):
    try:
        os.makedirs(path, exist_ok=True)
    except OSError as e:
        print("mkdir: cannot create directory '%s': %s" % (path, e.strerror), file=sys.stderr, flush=True)
        raise Stop(1)


def read_words(line, count):
    """The fields `read -r a b ... rest` gives for one line under the default IFS."""
    rest = line.lstrip(" \t\n")
    words = []
    while len(words) < count - 1 and rest:
        word = re.match(r"[^ \t\n]*", rest).group(0)
        words.append(word)
        rest = rest[len(word):].lstrip(" \t\n")
    words.append(rest.rstrip(" \t\n"))
    return words + [""] * (count - len(words))


def sed_values(text, prefix):
    """What `sed -n 's/^<prefix>//p'` prints for text, newline-joined."""
    return "\n".join(line[len(prefix):] for line in text.split("\n") if line.startswith(prefix))


def read_pass_driver(repo_md):
    try:
        with open(repo_md, errors="replace") as f:
            lines = f.read().split("\n")
    except OSError:
        return ""
    for n, line in enumerate(lines, 1):
        if n == 1 and line != "---":
            return ""
        if n > 1 and line == "---":
            return ""
        m = re.match(r"passDriver[ \t]*:", line)
        if m:
            value = re.sub(r"#.*", "", line[m.end():])
            return value.strip(" \t")
    return ""


# The three stream summaries. Each returns its report as text, which the caller splits into fields.

def summarize_driver(path, rc):
    """For one driver run's output and exit code, "<status> <cost> <reset> <pass-line tail>", the
    `reason:` value (empty when none), then each `agent: ` line verbatim. Status is ok (exit 0), handoff
    (exit 10), or error; cost is the `cost:` value when it is a finite number, else "-"; reset, only for
    exit 1 with `reason: usage-limit` (else "-"), is the `limit:` epoch when it is in the future, else an
    hour from now."""
    fields, agents = {}, []
    for line in open(path, errors="replace", newline="").read().split("\n"):
        if line.startswith("agent: "):
            agents.append(line)
        m = re.match(r"(result|cost|headline|reason|limit): ?(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2)
    cost = fields.get("cost", "").strip()
    if not re.fullmatch(r"-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", cost):
        cost = "-"
    reason = fields.get("reason", "").strip()
    status = {0: "ok", 10: "handoff"}.get(rc, "error")
    reset = "-"
    if rc == 1 and reason == "usage-limit":
        now = int(time.time())
        limit = fields.get("limit", "").strip()
        reset = int(limit) if limit.isdigit() and int(limit) > now else now + 3600
    code = "signal %d" % (rc - 128) if rc > 128 else "exit %d" % rc
    why = " error=%s (%s)" % (reason or "no reason", code) if status == "error" else ""
    out = ["%s %s %s session=driver cost=%s turns=- context=-%s | %s" % (
        status, cost, reset, cost, why, fields.get("headline", "").strip()), reason]
    return "\n".join(out + agents) + "\n"


def summarize(path, rc):
    """Three lines for one pass's stream. First "<status> <cost> <peak> <summary>": status is ok,
    error, or noplugin; cost is the result's total_cost_usd when that is a finite number, else "-";
    peak is the largest top-level context, "-" when no top-level assistant event carries usage. Second,
    empty when the init event lists nothing beyond code-factory and builtin plugins:
    "plugins <names|none>; mcp <names|none>". Third, "proxy-refused" when the last result event's text
    holds ERR_PROXY_TUNNEL, else empty."""
    init = result = peak = None

    def count(v):
        return v if isinstance(v, int) and not isinstance(v, bool) else 0

    def names(entries, keep):
        if not isinstance(entries, list):
            return []
        return [" ".join(e["name"].split()) for e in entries
                if isinstance(e, dict) and isinstance(e.get("name"), str) and keep(e)]

    try:
        stream = open(path, errors="replace")
    except OSError:
        stream = []
    for line in stream:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict):
            continue
        if r.get("type") == "system" and r.get("subtype") == "init":
            init = r
        elif r.get("type") == "result":
            result = r
        elif r.get("type") == "assistant" and r.get("parent_tool_use_id") is None:
            message = r.get("message")
            usage = message.get("usage") if isinstance(message, dict) else None
            if isinstance(usage, dict):
                tokens = sum(count(usage.get(k)) for k in
                             ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
                peak = tokens if peak is None else max(peak, tokens)
    if init is not None and "code-factory:manage" not in init.get("slash_commands", []):
        status, why = "noplugin", "code-factory:manage not loaded"
    elif result is None:
        status, why = "error", "no result (exit %d)" % rc
    elif rc != 0 or result.get("is_error"):
        status, why = "error", "%s (exit %d)" % (result.get("subtype"), rc)
    else:
        status, why = "ok", ""
    r = result or {}
    cost = r.get("total_cost_usd")
    if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost):
        cost = "-"
    head = (r.get("result") or "").strip().splitlines()
    peak = "-" if peak is None else peak
    out = ["%s %s %s session=%s cost=%s turns=%s context=%s%s | %s" % (
        status, cost, peak, r.get("session_id"), cost, r.get("num_turns"), peak,
        " error=" + why if why else "", head[0][:120] if head else "")]
    init = init or {}
    plugins = names(init.get("plugins"), lambda e: e["name"] != "code-factory"
                    and not (isinstance(e.get("source"), str) and e["source"].endswith("@builtin")))
    mcp = names(init.get("mcp_servers"), lambda e: True)
    out.append("plugins %s; mcp %s" % (", ".join(plugins) or "none", ", ".join(mcp) or "none")
               if plugins or mcp else "")
    text = r.get("result")
    out.append("proxy-refused" if isinstance(text, str) and "ERR_PROXY_TUNNEL" in text else "")
    return "\n".join(out) + "\n"


NOTE = re.compile(r"<task-notification>.*?</task-notification>", re.S)
NOTE_ID = re.compile(r"<tool-use-id>\s*([^<\s]+)\s*</tool-use-id>")


def unfinished_agents(path):
    """"<count> <descriptions>" for one pass's stream: count is how many agents the manager launched
    in the background whose completion notification had not arrived by the last result event, matched
    to the launch by tool_use_id; descriptions are their launch descriptions, comma-separated. A stream
    without a result event prints 0."""
    def texts(node):
        if isinstance(node, str):
            yield node
        elif isinstance(node, list):
            for item in node:
                yield from texts(item)
        elif isinstance(node, dict):
            for value in node.values():
                yield from texts(value)

    launched, done, at_result = {}, set(), None
    for line in open(path, errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict):
            continue
        kind = r.get("type")
        message = r.get("message")
        top = r.get("parent_tool_use_id") is None and isinstance(message, dict)
        if kind == "assistant" and top and isinstance(message.get("content"), list):
            for block in message["content"]:
                if (isinstance(block, dict) and block.get("type") == "tool_use"
                        and block.get("name") in ("Agent", "Task") and isinstance(block.get("id"), str)
                        and isinstance(block.get("input"), dict) and block["input"].get("run_in_background") is True):
                    launched[block["id"]] = str(block["input"].get("description") or "")
        elif kind == "user" and top:
            for text in texts(message.get("content")):
                for note in NOTE.findall(text):
                    done.update(NOTE_ID.findall(note))
        elif kind == "system" and r.get("subtype") == "task_notification" and isinstance(r.get("tool_use_id"), str):
            done.add(r["tool_use_id"])
        elif kind == "result":
            at_result = [d for i, d in launched.items() if i not in done]
    if not at_result:
        return "0\n"
    return "%d %s\n" % (len(at_result), ", ".join(" ".join(d.split())[:80] or "(no description)" for d in at_result))


def add_cost(total, cost):
    """The exact sum of the running total and one pass's cost ("-" adds nothing), then the sum
    rounded to 4 decimal places without trailing zeros."""
    total = Decimal(total)
    if cost != "-":
        total += Decimal(cost)
    shown = format(total.quantize(Decimal("0.0001")), "f").rstrip("0").rstrip(".")
    return str(total), shown or "0"


# The reset time of a usage-limit message, in a subset of the forms GNU `date -d` reads: a date (a month
# name or its 3-letter form and a day, an optional year after a space, or after a comma with whitespace
# before or after it; a numeric month/day; a year-month-day), a clock time (12-hour with am/pm, or
# 24-hour), or both in either order; a weekday (full or 3-letter) or today, tomorrow or yesterday with a
# clock time; and a four-digit HHMM alone, after a weekday, beside today, tomorrow or yesterday, beside a
# year-month-day, or before a month/day. A form with a clock time may end in a ZONE_HOURS name. Any other
# zone word, even one date -d reads, falls back to an hour from now.
MONTHS = {name: n for n, names in enumerate(
    [("january", "jan"), ("february", "feb"), ("march", "mar"), ("april", "apr"), ("may",), ("june", "jun"),
     ("july", "jul"), ("august", "aug"), ("september", "sep", "sept"), ("october", "oct"),
     ("november", "nov"), ("december", "dec")], 1) for name in names}
WEEKDAYS = {name: n for n, day in enumerate(
    ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]) for name in (day, day[:3])}
RELATIVE_DAYS = {"yesterday": -1, "today": 0, "tomorrow": 1}
# Hours east of UTC, the same on every date.
ZONE_HOURS = {"utc": 0, "gmt": 0, "est": -5, "edt": -4, "cst": -6, "cdt": -5, "mst": -7, "mdt": -6,
              "pst": -8, "pdt": -7}
_DATE = r"(?P<month>[a-z]+)\.?\s*(?P<day>\d{1,2})(?:(?:\s*,\s+|\s+,?\s*)(?P<year>\d{4}))?"
_MD = r"(?P<month>\d{1,2})/(?P<day>\d{1,2})"
_YMD = r"(?P<year>\d{4})-(?P<month>\d{1,2})-(?P<day>\d{1,2})"
_TIME = (r"(?P<hour>\d{1,2})(?:\s*:\s*(?P<minute>\d{1,2})(?:\s*:\s*(?P<second>\d{1,2}))?)?"
         r"\s*(?P<meridian>a\.?m\.?|p\.?m\.?)?")
_HHMM = r"(?P<hour>\d\d)(?P<minute>\d\d)"
_WEEKDAY = r"(?P<weekday>%s)\.?" % "|".join(WEEKDAYS)
_RELATIVE = r"(?P<relative>%s)" % "|".join(RELATIVE_DAYS)
_RESET_FORMS = [re.compile(form) for form in [
    *(r"%s(?:\s*,)?\s+%s" % (_WEEKDAY, clock) for clock in (_TIME, _HHMM)),
    # date -d reads bare digits before a weekday as "the Nth such weekday", not as a time.
    r"(?=\d{1,2}\s*[:ap])%s\s+%s" % (_TIME, _WEEKDAY),
    *(r"%s\s+%s" % pair for clock in (_TIME, _HHMM) for pair in ((_RELATIVE, clock), (clock, _RELATIVE))),
    *(r"%s\s+%s" % pair for date in (_DATE, _MD, _YMD) for pair in ((date, _TIME), (_TIME, date))),
    # After a month-day or month/day, date -d reads four digits as the year.
    r"%s\s+%s" % (_YMD, _HHMM), *(r"%s\s+%s" % (_HHMM, date) for date in (_YMD, _MD)),
    _TIME, _HHMM, _DATE, _MD, _YMD]]


def parse_reset(when):
    """Epoch seconds of `when`, in local time unless it names a zone, or None when it is not a form above."""
    text = when.strip().lower()
    offset = None
    words = text.rsplit(None, 1)
    if len(words) == 2 and words[1] in ZONE_HOURS:
        text, offset = words[0], ZONE_HOURS[words[1]]
    for form in _RESET_FORMS:
        m = form.fullmatch(text)
        if m:
            break
    else:
        return None
    g = m.groupdict()
    if offset is not None and g.get("hour") is None:
        return None
    today = time.localtime(time.time())
    year, month, day = today.tm_year, today.tm_mon, today.tm_mday
    if g.get("month") is not None:
        month = int(g["month"]) if g["month"].isdigit() else MONTHS.get(g["month"], 0)
        day = int(g["day"])
        if g.get("year"):
            year = int(g["year"])
        if not (year >= 1 and 1 <= month <= 12 and 1 <= day <= calendar.monthrange(year, month)[1]):
            return None
    elif g.get("weekday") is not None:
        day += (WEEKDAYS[g["weekday"]] - today.tm_wday) % 7
    elif g.get("relative") is not None:
        day += RELATIVE_DAYS[g["relative"]]
    hour = minute = second = 0
    if g.get("hour") is not None:
        hour, minute, second = int(g["hour"]), int(g.get("minute") or 0), int(g.get("second") or 0)
        if g.get("meridian"):
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + (12 if g["meridian"].startswith("p") else 0)
        if hour > 23 or minute > 59 or second > 59:
            return None
    if offset is not None:
        return calendar.timegm((year, month, day, hour, minute, second)) - offset * 3600
    return int(time.mktime((year, month, day, hour, minute, second, 0, 0, -1)))


def limit_reset(path):
    """Epoch seconds when a pass that hit the plan usage limit can resume; None when the pass did not
    hit it. An unparseable reset time means an hour from now."""
    try:
        with open(path, errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    if not re.search(r'hit your [^"\n]*limit', text, re.I):
        return None
    found = re.findall(r'resets [^"(\\\n]*', text, re.I)
    when = found[-1][len("resets "):].rstrip(" \t\n\r\f\v") if found else ""
    now = int(time.time())
    t = parse_reset(when) if when else None
    if t is None:
        t = now + 3600
    if t <= now:
        t += 86400
    return t


def load_plugin(scripts):
    """plugin.py of the scripts dir, loaded afresh, so each call sees the files as they are now."""
    spec = importlib.util.spec_from_file_location("_drive_loop_plugin", os.path.join(scripts, "plugin.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Renewer:
    """Renews the loop's manager lock every RENEW_EVERY seconds beside the main flow; a renew that
    fails is ignored. After stop() returns no renew runs."""

    def __init__(self, loop):
        self.loop = loop
        self.lock = threading.Lock()
        self.stopped = False
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        while True:
            time.sleep(RENEW_EVERY)
            with self.lock:
                if self.stopped:
                    return
                try:
                    self.loop.lock_cmd("renew", self.loop.owner, quiet=True)
                except Exception:
                    pass

    def stop(self):
        with self.lock:
            self.stopped = True


class Loop:
    def __init__(self, argv):
        self.from_answer = False
        while argv and argv[0].startswith("--"):
            if argv[0] == "--from-answer":
                self.from_answer = True
            else:
                print("%s: unknown option: %s" % (NAME, argv[0]), file=sys.stderr, flush=True)
                raise Stop(2)
            argv = argv[1:]
        if not argv or not argv[0]:
            print(USAGE, file=sys.stderr, flush=True)
            raise Stop(1)
        project = os.path.abspath(argv[0])
        if not os.path.isdir(os.path.dirname(project)):
            print("realpath: %s: No such file or directory" % argv[0], file=sys.stderr, flush=True)
            raise Stop(1)
        self.project = os.path.realpath(project)
        if not os.path.isfile(os.path.join(self.project, "TASK-GRAPH.md")):
            print("not a project dir: %s" % self.project, file=sys.stderr, flush=True)
            raise Stop(1)
        self.slug = os.path.basename(self.project)
        self.factory = os.path.dirname(os.path.dirname(self.project))
        self.plugin_root = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        self.scripts = os.path.join(self.plugin_root, "scripts")
        self.release_at_exit = False
        self.renewer = None
        self.flock_fd = None
        self.log = None

    def script(self, name):
        return os.path.join(self.scripts, name)

    def py(self, name, *args):
        return [sys.executable, self.script(name), *args]

    def write(self, text):
        with open(self.log, "a") as f:
            f.write(text)

    def note(self, text):
        self.write("%s %s\n" % (hm(), text))

    def plugin_missing(self):
        """The first plugin script the loop calls that is missing, or None when none is. The literal
        files, plugin.py among them, are checked before plugin.py resolves the rest; a resolver that
        fails for another reason gives plugin.py."""
        for f in plugin_files:
            if not os.path.isfile(self.script(f)):
                return f
        try:
            plugin = load_plugin(self.scripts)
            for name in plugin_resolved:
                try:
                    plugin.script_cmd(name)
                except FileNotFoundError:
                    return name + " (.py or .sh)"
        except Exception:
            return "plugin.py"
        return None

    def new_log(self):
        """Creates this run's log, drive-<time>.md (_NN when taken)."""
        reports = os.path.join(self.project, "reports")
        makedirs(reports)
        # Created exclusively so a second loop starting in the same second never writes into this
        # one's log. A taken name gets a two-digit counter suffix: "_" sorts after "." so the suffixed
        # names follow the plain one in counter order, and before the next second's name.
        stamp = time.strftime("%Y%m%d-%H%M%S")
        log = os.path.join(reports, "drive-%s.md" % stamp)
        suffix = 0
        while True:
            try:
                open(log, "x").close()
                break
            except OSError:
                suffix += 1
                if suffix > 99:
                    print("%s: no free log name for %s under %s/reports" % (NAME, stamp, self.project),
                          file=sys.stderr, flush=True)
                    raise Stop(1)
                log = os.path.join(reports, "drive-%s_%02d.md" % (stamp, suffix))
        self.log = log

    def lock_cmd(self, *args, capture=False, quiet=False, stdout=None):
        """Runs lock, resolved to whichever form exists at this call."""
        sink = subprocess.DEVNULL if quiet else None
        try:
            plugin = load_plugin(self.scripts)
        except Exception as e:
            if not quiet:
                print("%s: cannot load %s: %s" % (NAME, self.script("plugin.py"), e), file=sys.stderr, flush=True)
            return 2, ""
        try:
            cmd = plugin.script_cmd("lock", *args)
        except FileNotFoundError:
            if not quiet:
                print("%s: no script named lock" % NAME, file=sys.stderr, flush=True)
            return 127, ""
        return child(cmd, capture=capture, stdout=sink if stdout is None else stdout, stderr=sink)

    def phase(self, text):
        self.lock_cmd("phase", self.project, text, stdout=subprocess.DEVNULL)

    def leave_request(self):
        request = os.path.join(self.state, "drive-%s.request" % self.key)
        tmp = None
        try:
            fd, tmp = tempfile.mkstemp(prefix=".drive-request-", dir=self.state)
            with os.fdopen(fd, "w") as f:
                f.write("at=%s\nsource=drive-loop\n" % time.strftime("%Y-%m-%dT%H:%M:%S%z"))
            os.replace(tmp, request)
            return True
        except OSError:
            if tmp is not None and os.path.lexists(tmp):
                os.remove(tmp)
        print("%s: could not write the drive request %s; the drive will not resume from it" % (NAME, request),
              file=sys.stderr, flush=True)
        return False

    def close_flock(self):
        if self.flock_fd is not None:
            os.close(self.flock_fd)
            self.flock_fd = None

    def release_on_exit(self):
        """Run at every exit while the loop holds the manager lock: stops the renewer and releases it."""
        if self.release_at_exit:
            self.release_at_exit = False
            if self.renewer:
                self.renewer.stop()
            self.lock_cmd("release", self.project, stdout=subprocess.DEVNULL)

    def fingerprint(self):
        """A pass changed something when the graph, the board, the milestone step record, the backlog, a
        ticket, an RCA, a saved stale PR body, or the discovery schedule moved."""
        p, f = self.project, self.factory
        paths = [os.path.join(p, "TASK-GRAPH.md"), os.path.join(p, "QUESTIONS.md"),
                 os.path.join(f, "BACKLOG.md"), os.path.join(f, "discovery.json")]
        for pattern in ("reports/*-rca.md", "reports/pr-*-stale-body-*.md", "tickets/*.md"):
            paths += sorted(glob.glob(os.path.join(glob.escape(p), pattern)))
        digest = hashlib.sha1()
        for path in paths:
            try:
                with open(path, "rb") as fh:
                    digest.update(fh.read())
            except OSError:
                pass
        try:
            with open(os.path.join(p, "checkpoint.json")) as fh:
                digest.update((json.dumps(json.load(fh).get("milestone")) + "\n").encode())
        except Exception:
            pass
        return digest.hexdigest()

    def setup(self):
        missing = self.plugin_missing()
        if missing:
            self.new_log()
            self.note("stopped: the plugin install is incomplete: %s is missing from %s/scripts"
                      % (missing, self.plugin_root))
            self.write("%s total cost: 0\n%s ended\n" % (hm(), hm()))
            print(self.log, flush=True)
            print("%s: the plugin install is incomplete: %s is missing from %s/scripts"
                  % (NAME, missing, self.plugin_root), file=sys.stderr, flush=True)
            raise Stop(1)

        rc, self.repo = child(self.py("code-repo.py", self.project), capture=True)
        if rc:
            raise Stop(rc)
        env = os.environ
        self.model = env.get("CODE_FACTORY_DRIVE_MODEL") or "sonnet"
        self.max = int(env.get("CODE_FACTORY_DRIVE_MAX") or "20")
        self.retry_wait = env.get("CODE_FACTORY_DRIVE_RETRY_WAIT") or "60"
        self.limit_cap = int(env.get("CODE_FACTORY_DRIVE_LIMIT_WAIT") or "21600")
        self.claude = env.get("CLAUDE_BIN") or "claude"
        self.pass_driver = read_pass_driver(os.path.join(self.factory, "REPO.md"))
        cap = env.get("CODE_FACTORY_DRIVE_CONTEXT_CAP") or "400000"
        m = re.fullmatch(r"0*([0-9]{1,18})", cap)
        if not (m and (int(m.group(1)) == 0 or int(m.group(1)) >= 100000)):
            print("%s: CODE_FACTORY_DRIVE_CONTEXT_CAP must be 0 or at least 100000: %s" % (NAME, cap),
                  file=sys.stderr, flush=True)
            raise Stop(2)
        self.cap = int(m.group(1))
        self.cap_shown = "off" if self.cap == 0 else str(self.cap)
        self.usage_cap = env.get("CODE_FACTORY_DRIVE_USAGE_CAP") or "0.9"
        rc, usage_out = child(self.py("usage-cap.py", "/dev/null", self.usage_cap), capture=True,
                              stderr=subprocess.DEVNULL)
        if rc:
            print("%s: CODE_FACTORY_DRIVE_USAGE_CAP must be off, 0, or a fraction in (0, 1]: %s"
                  % (NAME, self.usage_cap), file=sys.stderr, flush=True)
            raise Stop(2)
        if usage_out == "off":
            self.usage_cap = "off"

        self.state = os.path.join(env.get("XDG_STATE_HOME") or os.path.join(env.get("HOME", ""), ".local/state"),
                                  "code-factory")
        makedirs(self.state)
        self.key = sha_key(self.project)
        base = os.path.join(self.state, "drive-%s" % self.key)
        self.lock = base + ".lock"
        self.rerun = base + ".rerun"     # set by a --from-answer start that found the loop running
        self.stream = base + ".out"      # the current pass's stream-json output
        self.marker = self.stream + ".cap"   # written by pass-context.py check when the session reached the cap
        self.probe = base + ".usage"     # the usage probe's stream-json output
        self.usage_src = self.stream     # the latest usage reading: the last session's stream, or the probe's
        self.pass_phase = "drive-loop"   # agent-phase.py's prefix for the next session
        self.usage_waits = 0             # Usage cap waits in a row with no session between

    def take_locks(self):
        try:
            self.flock_fd = os.open(self.lock, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
        except OSError as e:
            print("%s: %s: %s" % (NAME, self.lock, e.strerror), file=sys.stderr, flush=True)
            raise Stop(1)
        try:
            fcntl.flock(self.flock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            if self.from_answer:
                touch(self.rerun)
                print("loop already running for %s; queued one more pass" % self.slug, flush=True)
                raise Stop(0)
            print("loop already running for %s" % self.slug, file=sys.stderr, flush=True)
            raise Stop(1)
        # The manager lock (lock.py) also excludes interactive /code-factory:manage sessions. Every pass
        # inherits CODE_FACTORY_LOCK_OWNER, so it re-enters this loop's lock instead of conflicting with it.
        self.owner = "drive-%s-%d-%d" % (socket.gethostname(), os.getpid(), int(time.time()))
        os.environ["CODE_FACTORY_LOCK_OWNER"] = self.owner
        rc, held = self.lock_cmd("acquire", self.project, "drive-loop", capture=True)
        if rc:
            if rc != 3:
                print("%s: cannot take the manager lock for %s" % (NAME, self.slug), file=sys.stderr, flush=True)
                raise Stop(1)
            holder = held[len("HELD "):] if held.startswith("HELD ") else held
            if self.from_answer and held.startswith("HELD interactive "):
                self.close_flock()
                if not self.leave_request():
                    raise Stop(1)
                print("an interactive manager holds %s; the drive is deferred until it releases the lock: %s"
                      % (self.slug, holder), flush=True)
                raise Stop(0)
            if self.from_answer:
                print("a manager is already running for %s; it routes the answer before it ends: %s"
                      % (self.slug, holder), flush=True)
                raise Stop(0)
            print("a manager is already running for %s: %s" % (self.slug, holder), file=sys.stderr, flush=True)
            raise Stop(1)
        self.renewer = Renewer(self)
        self.release_at_exit = True
        for signum in (signal.SIGTERM, signal.SIGHUP):
            if signal.getsignal(signum) != signal.SIG_IGN:
                signal.signal(signum, _on_signal)

    def plugin_settings(self):
        # An installed, enabled code-factory (any scope visible from the repo) serves the command itself.
        # A session needs no MCP server and no other plugin. Their tool lists and injected skills would be
        # re-read on every model call, so run_claude disables every other enabled plugin through --settings.
        plugins = ""
        rc, out = child([self.claude, "plugin", "list", "--json"], capture=True, stderr=subprocess.DEVNULL)
        if rc == 0:
            try:
                ps = [p for p in json.loads(out) if p.get("enabled") and p.get("id")]
                plugins = "\n".join([
                    "installed" if any(p["id"].startswith("code-factory@") for p in ps) else "dir",
                    json.dumps({"enabledPlugins": {p["id"]: False for p in ps
                                                   if not p["id"].startswith("code-factory@")}})])
            except Exception:
                plugins = ""
        lines = plugins.split("\n")
        self.plugin_args = [] if lines[0] == "installed" else ["--plugin-dir", self.plugin_root]
        other = lines[1] if len(lines) > 1 else ""
        self.settings_args = ["--settings", other] if other and other != '{"enabledPlugins": {}}' else []
        self.mcp_args = ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']
        self.driver_args = json.dumps([*self.plugin_args, *self.mcp_args, *self.settings_args])

    def session_settings(self):
        """The --settings value of a session starting now: the other-plugin map plus the guard hooks,
        each the command for the guard's current form."""
        plugin = load_plugin(self.scripts)
        settings = json.loads(self.settings_args[1] if self.settings_args else "{}")
        commands = [plugin.printed(name) for name in guards]
        settings["hooks"] = {"PreToolUse": [{"matcher": "Agent",
                                             "hooks": [{"type": "command", "command": g} for g in commands]}]}
        return json.dumps(settings)

    def child_env(self, **extra):
        return {**os.environ, **extra}

    def run_claude(self, prompt):
        """Starts one claude session on prompt, its output in the stream file, and returns its exit
        code. Sets marker_unread when the marker path held something other than a regular file, which
        is never removed or followed."""
        self.marker_unread = False
        if os.path.islink(self.marker) or (os.path.exists(self.marker) and not os.path.isfile(self.marker)):
            self.note("issue: cap marker %s is not a regular file; cap not read" % self.marker)
            self.marker_unread = True
        else:
            try:
                os.remove(self.marker)
            except FileNotFoundError:
                pass
        self.usage_src = self.stream
        self.usage_waits = 0
        # A guard gone since the last check: no unguarded session; the failed pass's retry hits the check.
        try:
            settings = self.session_settings()
        except Exception as e:
            with open(self.stream, "w") as f:
                f.write("%s: cannot build the session settings: %s\n" % (NAME, e))
            return 1
        env = self.child_env(
            CODE_FACTORY_DRIVE_PASS="1", CODE_FACTORY_DRIVE_STREAM=self.stream,
            CODE_FACTORY_DRIVE_CONTEXT_CAP=str(self.cap), CODE_FACTORY_DRIVE_USAGE_CAP=self.usage_cap,
            CODE_FACTORY_DRIVE_PROJECT=self.project, CODE_FACTORY_DRIVE_PHASE=self.pass_phase,
            ENABLE_CLAUDEAI_MCP_SERVERS="false")
        with open(self.stream, "w") as out:
            rc, _ = child([self.claude, "-p", prompt, "--model", self.model, *self.plugin_args, *self.mcp_args,
                           "--settings", settings, "--output-format", "stream-json", "--verbose"],
                          stdout=out, stderr=subprocess.STDOUT, env=env)
        return rc

    def run_driver(self):
        """Runs the pass driver, its output in the stream file, and returns its exit code."""
        self.usage_src = self.stream
        self.usage_waits = 0
        env = self.child_env(CODE_FACTORY_DRIVE_PASS="1", ENABLE_CLAUDEAI_MCP_SERVERS="false",
                             CODE_FACTORY_DRIVE_CLAUDE_ARGS=self.driver_args)
        with open(self.stream, "w") as out:
            rc, _ = child(self.py("run-pass.py", self.project), stdout=out, stderr=subprocess.STDOUT, env=env)
        return rc

    def cap_hit(self, peak):
        """"<tokens> <cap>" when the last session left a regular-file marker; content that is not two
        integers gives the given peak and the loop's cap instead. None when the session hit no cap."""
        if self.marker_unread or not os.path.isfile(self.marker) or os.path.islink(self.marker):
            return None
        try:
            with open(self.marker, errors="replace") as f:
                content = f.read().rstrip("\n")
        except OSError:
            content = ""
        if re.fullmatch(r"[0-9]+ [0-9]+", content):
            return content
        return "%s %s" % (peak, self.cap_shown)

    def usage_cap_out(self, path):
        _, out = child(self.py("usage-cap.py", path, self.usage_cap), capture=True, stderr=subprocess.DEVNULL)
        return out

    def probe_usage(self):
        """Runs the usage probe (Usage cap, above) and adds its cost to the total."""
        with open(self.probe, "w") as out:
            child([self.claude, "-p", "Reply with the single word ok.", "--model", "haiku", "--max-turns", "1",
                   *self.mcp_args, *self.settings_args, "--output-format", "stream-json", "--verbose"],
                  stdout=out, stderr=subprocess.STDOUT, env=self.child_env(ENABLE_CLAUDEAI_MCP_SERVERS="false"))
        self.usage_src = self.probe
        probe_cost = read_words(summarize(self.probe, 0).split("\n")[0], 3)[1]
        self.total, self.shown = add_cost(self.total, probe_cost)

    def reset_wait(self, reset):
        """(seconds to sleep, HH:MM it ends) for a window that resets at epoch `reset`: two minutes past
        it, at most CODE_FACTORY_DRIVE_LIMIT_WAIT."""
        wait_s = min(int(reset) - int(time.time()) + 120, self.limit_cap)
        return wait_s, time.strftime("%H:%M", time.localtime(int(time.time()) + wait_s))

    def usage_gate(self, n):
        """The Usage cap check before pass n. Returns 0 to run the pass, 2 after waiting out a window
        (redo the pick), and 1 after logging a stop line (sets status)."""
        if self.usage_cap == "off":
            return 0
        if not self.usage_src:
            self.probe_usage()
        out = self.usage_cap_out(self.usage_src)
        if out == "ok -" and self.usage_src != self.probe:
            self.probe_usage()
            out = self.usage_cap_out(self.usage_src)
        if not out.startswith("over "):
            return 0
        _, window, pct, reset, cap_pct = read_words(out, 5)
        if self.usage_waits >= 3:
            self.note("stopped: usage cap before pass %d: %s at %s%% of %s%% after 3 waits" % (n, window, pct, cap_pct))
            self.status = 1
            return 1
        self.usage_waits += 1
        wait_s, resume = self.reset_wait(reset)
        self.note("usage cap before pass %d: %s at %s%% of %s%%; paused until %s" % (n, window, pct, cap_pct, resume))
        self.phase("drive-loop paused at the usage cap until %s" % resume)
        pause(wait_s)
        self.usage_src = ""   # the reading is stale after the wait: probe again
        return 2

    def log_session_checks(self, what, peak, extras):
        if self.cap > 0 and peak != "-" and int(peak) >= self.cap:
            self.note("issue: %s passed the context cap (%s >= %s) without stopping at a checkpoint"
                      % (what, peak, self.cap))
        if extras:
            self.note("issue: %s loaded more than code-factory: %s" % (what, extras))

    def discover_at_start(self):
        """Runs due discovery scanners once, in one discover session under the repo's discovery flock.
        Sets passes to False when the session did not load the plugin."""
        dlock = os.path.join(self.state, "discovery-%s.lock" % sha_key(self.factory))
        try:
            fd = os.open(dlock, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o666)
        except OSError:
            self.note("issue: discovery lock unusable (%s); discovery skipped" % dlock)
            return
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                self.note("discovery: skipped (another loop of this repo holds the discovery lock)")
                return
            except OSError:
                self.note("issue: discovery lock unusable (%s); discovery skipped" % dlock)
                return
            due_rc, due = child(self.py("discovery.py", "due", self.factory), capture=True, stderr=subprocess.DEVNULL)
            if due_rc == 1:
                self.note("discovery: not due")
            elif due_rc != 0:
                self.note("issue: discovery.py due exited %s; discovery skipped" % due_rc)
            else:
                scanners = due.split("\n")
                self.phase("drive-loop discovery %s" % " ".join(scanners))
                self.pass_phase = "drive-loop discovery"
                rc = self.run_claude("/code-factory:manage %s discover" % self.slug)
                lines = summarize(self.stream, rc).split("\n")
                result, cost, peak, line = read_words(lines[0], 4)
                extras = lines[1]
                self.total, self.shown = add_cost(self.total, cost)
                self.note("discovery: %s due=%s total=%s %s" % (result, ",".join(scanners), self.shown, line))
                self.log_session_checks("discovery", peak, extras)
                if result == "noplugin":
                    self.note("stopped: discovery session failed (noplugin); answers are still waiting")
                    touch(self.rerun)
                    self.status = 1
                    self.passes = False
        finally:
            os.close(fd)

    def plugin_updated(self):
        """Logs the plugin-updated end and sets updated and yielded when a script the loop calls is
        missing; False when none is."""
        missing = self.plugin_missing()
        if not missing:
            return False
        self.note("plugin-updated: %s is missing from %s/scripts; %s" % (
            missing, self.plugin_root, "the loop ends and starts again from its drive request"))
        self.updated = True
        self.yielded = True
        return True

    def yield_requested(self):
        rc, _ = self.lock_cmd("yield-requested", self.project)
        return rc == 0

    def next_pick(self):
        cmd = self.py("next.py", self.project)
        rc, pick = child(cmd, capture=True, stderr=subprocess.DEVNULL, env=self.child_env(CODE_FACTORY_DRIVE_PASS="1"))
        return pick if rc == 0 else ""

    def apply_answers(self):
        rc, out = child(self.py("answers.py", self.project), capture=True)
        for line in out.split("\n") if out else []:
            self.note(line)
        if rc and not out:
            self.note("issue: answers.py exited %s" % rc)

    def one_pass(self, n):
        """Runs pass n and returns "break", "continue", or "redo" (the pass is not counted)."""
        if self.pass_driver == "script":
            self.apply_answers()
        before = self.fingerprint()
        pick = self.next_pick()
        forced = "forced: yes" in pick
        pick_line = sed_values(pick, "pick: ")
        if pick_line == "wait":
            self.note("pass %d not run: next.py pick %s (%s)" % (n, pick_line, sed_values(pick, "why: ")))
            return "break"
        gate = self.usage_gate(n)
        if gate == 1:
            return "break"
        if gate == 2:
            return "redo"
        self.phase("drive-loop pass %d of %d starting" % (n, self.max))
        self.pass_phase = "drive-loop pass %d of %d" % (n, self.max)
        driven = False
        only_answers = self.pass_driver == "script" and pick_line == "continue" and bool(
            ANSWERED.search(sed_values(pick, "why: ")))
        if self.pass_driver == "script" and pick_line == "run":
            rc = self.run_driver()
            lines = summarize_driver(self.stream, rc).split("\n")[:-1]
            result, cost, reset, line = read_words(lines[0], 4)
            driver_reason = lines[1] if len(lines) > 1 else ""
            for agent_line in lines[2:]:
                self.note(agent_line)
            self.total, self.shown = add_cost(self.total, cost)
            if result == "handoff":
                only_answers = bool(ONLY_ANSWERS.fullmatch(driver_reason))
                self.note("driver: needs-manager (%s), cost %s; pass %d runs as %s session" % (
                    driver_reason or "no reason", cost, n,
                    "an answers" if only_answers and not self.skipped else "a drive once"))
            else:
                driven, peak, extras, refused = True, "-", "", ""
        if not driven:
            mode = "answers" if only_answers and not self.skipped else "drive once"
            rc = self.run_claude("/code-factory:manage %s %s" % (self.slug, mode))
            lines = summarize(self.stream, rc).split("\n")
            result, cost, peak, line = read_words(lines[0], 4)
            extras, refused = lines[1], lines[2]
            self.total, self.shown = add_cost(self.total, cost)
            found = limit_reset(self.stream)
            reset = "-" if found is None else str(found)
        # Kept apart from changed, which the unfinished-agent and cap rules override.
        moved = self.fingerprint() != before
        changed = moved
        unfinished, agents, hit, capped_at = "0", "", False, None
        if not driven:
            unfinished, agents = read_words(unfinished_agents(self.stream).split("\n")[0], 2)
            # Both before the skip branch below, so a killed agent's or a capped pass is rerun rather than
            # counted as skipped.
            if unfinished != "0" and result == "ok":
                changed = True
            capped_at = self.cap_hit(peak)
            if capped_at is not None:
                hit = True
                if result == "ok":
                    changed = True
        # A pass the usage cap ended early is resumed after the Usage cap wait, never counted unchanged.
        if self.usage_cap != "off" and result == "ok" and self.usage_cap_out(self.stream).startswith("over "):
            changed = True
        self.note("pass %d: %s changed=%s total=%s %s" % (n, result, "yes" if changed else "no", self.shown, line))
        if hit:
            self.note("cap: pass %d ended at context %s (cap %s)" % (n, capped_at.rsplit(" ", 1)[0],
                                                                    capped_at.split(" ", 1)[1]))
        elif self.cap > 0 and peak != "-" and int(peak) >= self.cap:
            self.note("issue: pass %d passed the context cap (%s >= %s) without stopping at a checkpoint"
                      % (n, peak, self.cap))
        if extras:
            self.note("issue: pass %d loaded more than code-factory: %s" % (n, extras))
        if unfinished != "0":
            self.note("issue: %s background agent(s) still running when pass %d ended: %s" % (unfinished, n, agents))
        # A usage-limit pass is not a failure: wait for the reset (capped) and redo it, at most 3 times
        # in a row, without counting it toward the pass cap.
        if result != "ok" and reset != "-" and self.limit_waits < 3:
            self.limit_waits += 1
            wait_s, resume = self.reset_wait(reset)
            self.note("pass %d hit the usage limit; paused until %s" % (n, resume))
            self.phase("drive-loop paused for the usage limit until %s" % resume)
            touch(self.rerun)
            pause(wait_s)
            return "redo"
        if result != "ok":
            touch(self.rerun)   # answers this pass should have handled still need a pass
            self.failed += 1
            if refused:
                self.note("stopped: pass failed (%s): the sandbox proxy refused the model API connection; from a "
                          "normal shell (a ! command runs in the same sandbox), run python3 %s/scripts/allow.py "
                          "--with-network %s; answers are still waiting" % (result, self.plugin_root, self.repo))
                self.status = 1
                return "break"
            if result == "noplugin" or self.failed >= 2:
                self.note("stopped: pass failed (%s); answers are still waiting" % result)
                self.status = 1
                return "break"
            self.phase("drive-loop pass %d failed; retrying in %ss" % (n, self.retry_wait))
            pause(float(self.retry_wait))
            return "continue"
        self.failed = 0
        self.limit_waits = 0
        if hit and not moved:
            self.capped += 1
            if self.capped >= 2:
                self.note("stopped: two passes in a row hit the context cap without changing state")
                self.status = 1
                return "break"
        else:
            self.capped = 0
        if not changed and forced:
            self.skipped += 1
            if self.skipped >= 2:
                self.note("stopped: two passes in a row changed nothing despite next.py pick %s" % pick_line)
                self.status = 1
                return "break"
            self.note("pass %d skipped next.py pick %s; running it again" % (n, pick_line))
            return "continue"
        self.skipped = 0
        if not changed:
            return "continue" if os.path.isfile(self.rerun) else "break"
        return "continue"

    def passes_loop(self):
        n = 1
        while n <= self.max:
            # Before the rerun marker is cleared, so a queued answer survives a yield.
            if self.plugin_updated():
                break
            if self.yield_requested():
                self.note("stopped before pass %d: an interactive session is waiting for the manager lock" % n)
                self.yielded = True
                break
            try:
                os.remove(self.rerun)   # this pass sees every answer recorded so far
            except FileNotFoundError:
                pass
            step = self.one_pass(n)
            if step == "break":
                break
            if step == "continue":
                n += 1
        return n

    def run(self):
        self.setup()
        self.take_locks()
        if self.from_answer:
            debounce = os.environ.get("CODE_FACTORY_DRIVE_DEBOUNCE") or "60"
            self.phase("waiting %ss for more answers" % debounce)
            pause(float(debounce))

        self.new_log()
        # The board's next id, so drive-end.py can tell the items this loop's passes added. An unreadable or
        # id-less board marks `none`; a failed read never ends the loop.
        board_next = ""
        board = os.path.join(self.project, "QUESTIONS.md")
        try:
            with open(board, errors="replace") as f:
                for line in f.read().split("\n"):
                    m = re.fullmatch(r"next: Q([0-9]+)[ \t\n\r\f\v]*", line)
                    if m:
                        board_next = m.group(1)
                        break
        except OSError:
            pass
        if board_next:
            self.note("board: Q%s %s" % (board_next, board))
        else:
            self.note("board: none")

        try:
            os.chdir(self.repo)
        except OSError as e:
            print("%s: cd: %s: %s" % (NAME, self.repo, e.strerror), file=sys.stderr, flush=True)
            raise Stop(1)
        self.plugin_settings()
        self.write("# drive loop: %s (model %s, plugin %s, context cap %s)\n\n" % (
            self.slug, self.model, self.plugin_args[1] if self.plugin_args else "installed", self.cap_shown))

        self.status = 0
        self.total = "0"
        self.shown = "0"
        self.failed = self.limit_waits = self.skipped = self.capped = 0
        self.yielded = self.updated = False
        self.passes = True
        self.marker_unread = False
        n = 1
        # Before discovery, so a waiting interactive session does not also wait out a scan.
        if self.plugin_updated():
            self.passes = False
        elif self.yield_requested():
            self.note("stopped before pass 1: an interactive session is waiting for the manager lock")
            self.yielded = True
            self.passes = False
        else:
            self.discover_at_start()
        if self.passes:
            n = self.passes_loop()
            if n > self.max:
                self.note("stopped at the %d-pass cap" % self.max)
        self.note("total cost: %s" % self.shown)
        self.note("ended")
        print(self.log, flush=True)
        if self.yielded or (self.status == 0 and n <= self.max):
            self.end()
        raise Stop(self.status)

    def end(self):
        # An answer that arrived after the last pass looked found the loop still running and only queued
        # a pass. Drop both locks first, then check (or, after a yield, leave the drive request), so a later
        # start runs its own loop instead of queueing on this one.
        self.renewer.stop()
        release_rc, _ = self.lock_cmd("release", self.project, stdout=subprocess.DEVNULL)
        if release_rc != 0 and not self.updated:
            raise Stop(release_rc)
        if release_rc != 0:
            # With lock itself gone the release fails, so the stopped renewer's lease must lapse before the
            # request exists: a start from it that met this loop's stale lease would drop it as routed.
            lease = os.environ.get("CODE_FACTORY_LOCK_LEASE") or "60"
            lease = int(lease) if re.fullmatch(r"[0-9]{1,18}", lease) and int(lease) >= 1 else 60
            pause(lease)
        self.release_at_exit = False
        self.close_flock()
        if self.yielded:
            if not self.leave_request():
                raise Stop(1)
        elif os.path.isfile(self.rerun):
            print("an answer arrived as the loop ended; starting again", flush=True)
            # Resolved before the exec, so a missing drive-loop takes this branch instead of a failed exec.
            try:
                restart = load_plugin(self.scripts).script_cmd("drive-loop", self.project)
            except Exception:
                restart = None
            if not restart:
                print("%s: cannot start again: no drive-loop script (.py or .sh) in %s/scripts; leaving a drive "
                      "request" % (NAME, self.plugin_root), file=sys.stderr, flush=True)
                if not self.leave_request():
                    raise Stop(1)
                raise Stop(1)
            sys.stderr.flush()
            try:
                os.execvp(restart[0], restart)
            except OSError as e:
                print("%s: %s: %s" % (NAME, restart[0], e.strerror), file=sys.stderr, flush=True)
                raise Stop(127 if isinstance(e, FileNotFoundError) else 126)


def main(argv):
    if signal.getsignal(signal.SIGINT) is signal.default_int_handler:
        signal.signal(signal.SIGINT, _on_signal)
    loop = None
    code, signum = 1, None
    try:
        loop = Loop(argv)
        loop.run()
    except Stop as e:
        code = e.code
    except Signalled as e:
        signum = e.signum
    except BaseException:
        traceback.print_exc()
        code = 1
    finally:
        if loop is not None:
            try:
                loop.release_on_exit()
            except Signalled:
                pass
    sys.stdout.flush()
    if signum is not None:
        signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)
        code = 128 + signum
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

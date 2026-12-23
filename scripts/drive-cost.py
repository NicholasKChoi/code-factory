#!/usr/bin/env python3
"""Turns a project's drive logs and Claude Code session transcripts into a cost report. Read-only.

Usage: drive-cost.py <PROJECT_DIR> [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--transcripts DIR]

Window: the logs <PROJECT_DIR>/reports/drive-YYYYMMDD-HHMMSS[_NN].md (or the older drive-YYYYMMDD-HHMM.md) whose name date is in [since, until],
both ends inclusive; other file names are ignored. Default since: none (the first log onward);
default until: today's local date. --transcripts defaults to ${CLAUDE_CONFIG_DIR:-~/.claude}/projects.

Log lines read (the part before the first " | "): `HH:MM pass <n>: ... session=<id> cost=<c> ...`,
`HH:MM discovery: ... session=<id> cost=<c> ...`, and `HH:MM agent: <agent> <id> session=<sid> cost=<c> ...`
(an `agent:` line without both <agent> and <id> before `session=` is ignored); every other line is
ignored. `cost=-` is no logged cost. `passes` counts the `pass <n>:` lines, not `agent:` lines. A pass
line with `session=driver` adds no session and no logged cost; it still counts as a pass. `sessions`
counts distinct ids on pass, discovery, and `agent:` lines; `session=None` adds no session, and its
logged cost goes to `unattributed`. An id on several lines is one session whose logged cost is the sum of
their `cost=` fields; it is an agent session when any `agent:` line names it, charged to the first such
line's <agent> and <id>.

A session's transcript is the first match, in sorted order, of <DIR>/*/<id>.jsonl; its agents are
<that project dir>/<id>/subagents/agent-*.jsonl, each with agent-*.meta.json beside it.

Attribution, one record per session (build_session) before rendering:
  1. A model's cost is `modelUsage.<model>.costUSD` of the session transcript's last `cost-state`
     record (one without a `modelUsage` object does not count as a cost-state record).
  2. It is split across the session transcript and its agent transcripts by each one's weighted
     tokens W of that model: input + 1.25*cache_5m + 2*cache_1h + 0.1*cache_read + 5*output, over its
     assistant records with that `message.model`, each `message.id` once with its last record's usage
     (a record with no id counts alone). Without a `cache_creation` object, 1.25*cache_creation_input_tokens
     stands in for the cache terms. An absent or non-numeric field counts 0.
  3. A model with W 0 in every transcript goes to the session transcript's row (`manager`, or the
     agent session's <agent>).
  4. A found transcript with no cost-state record splits the logged cost by W across all models
     together (W 0 goes to the session transcript's row); with `cost=-` too, the session adds $0 and counts in
     `transcripts missing`.
  5. No transcript found, or an unreadable one: the logged cost goes to `unattributed`, and the
     session counts in `transcripts missing`.
  6. Agent type: the session transcript is `manager` for a pass or discovery session and the `agent:`
     line's <agent> for an agent session; a subagent is its meta `agentType` without a
     `code-factory:` prefix; `general-purpose` with a description matching (?i)simplif is `simplify`;
     a missing or unparseable meta (or no agentType) is `unknown`.
  7. Ticket: an agent session's own cost goes to its <id> when that is `<idPrefix>-\\d+`, else to ticket
     `-`. For a subagent, the distinct `\\b<idPrefix>-\\d+\\b` matches in the agent's first user message, `idPrefix`
     from PROJECT.md frontmatter; the subagent's cost splits evenly across them. No match, or no
     idPrefix, gives ticket `-`. Manager and unattributed cost go to no ticket.

Stdout, markdown: the `# Drive cost: <slug> <since|start>..<until>` header; the lines `passes`,
`transcripts missing`, `total` (all rows summed, with `logged` the sum of every `cost=` field except a `session=driver` pass line's),
`manager`, and `tickets` (distinct ids, `-` excluded; `per ticket` is total / tickets, `-` at 0); the
agent table `agent | runs | cost | share`; the ticket table `ticket | cost`. Dollar amounts print
with 4 decimals. Agent rows: `manager` first (runs: pass and discovery sessions with a transcript),
then agent types by descending cost then name (runs: subagent transcripts, plus each agent session of
that <agent> with a transcript), then `unattributed` last (runs: sessions or `session=None` pass,
discovery, or `agent:` lines whose logged cost went there). Ticket rows: by descending cost then id,
with the `-` row last when it has cost.

Exits: 0 report printed, also when transcripts are missing, no log is in the window, or
<PROJECT_DIR>/reports does not exist (zero counts); 1 <PROJECT_DIR>/reports exists but cannot be
listed or a window log cannot be read; 2 a bad date, since after
until, a bad option, or a missing or non-directory <PROJECT_DIR>. Exits 1 and 2 print one stderr line
and nothing on stdout. The retro (agents/retro.md) shows `-` for the cost rows and reports the exit and
stderr line on any non-zero exit.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

LOG_NAME = re.compile(r"^drive-(\d{4})(\d\d)(\d\d)-\d{4}(?:\d\d(?:_\d\d)?)?\.md$")
LOG_LINE = re.compile(r"^\d\d:\d\d (pass \d+|discovery):")
AGENT_LINE = re.compile(r"^\d\d:\d\d agent: (\S+) (\S+) ")
SESSION_FIELD = re.compile(r"\bsession=(\S+)")
COST_FIELD = re.compile(r"\bcost=(\S+)")
SESSION_ID = re.compile(r"^[A-Za-z0-9._-]+$")
DATE = re.compile(r"^\d{4}-\d\d-\d\d$")
SIMPLIFY = re.compile(r"(?i)simplif")
NO_TICKET = "-"
DRIVER_SESSION = "driver"


class Fail(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class OneLineParser(argparse.ArgumentParser):
    def error(self, message):
        raise Fail(2, "drive-cost.py: " + message)


def parse_date(text, flag):
    if not DATE.match(text):
        raise Fail(2, "drive-cost.py: %s is not YYYY-MM-DD: %s" % (flag, text))
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        raise Fail(2, "drive-cost.py: %s is not a date: %s" % (flag, text))


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0.0
    return float(value)


def read_logs(reports, since, until):
    """Returns (passes, {session id: logged cost or None}, {session id: (agent, id) of its first agent: line},
    logged total, [unattributed log costs])."""
    try:
        names = sorted(os.listdir(reports))
    except FileNotFoundError:
        names = []
    except OSError as e:
        raise Fail(1, "drive-cost.py: cannot list %s: %s" % (reports, e.strerror))
    passes, sessions, owners, logged_total, orphan_costs = 0, {}, {}, 0.0, []
    for name in names:
        m = LOG_NAME.match(name)
        if not m:
            continue
        try:
            day = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            continue
        if (since and day < since) or day > until:
            continue
        try:
            with open(os.path.join(reports, name), errors="replace") as f:
                lines = f.read().splitlines()
        except OSError as e:
            raise Fail(1, "drive-cost.py: cannot read %s: %s" % (name, e.strerror))
        for line in lines:
            head = line.split(" | ", 1)[0]
            a = AGENT_LINE.match(head)
            if a:
                s = SESSION_FIELD.search(head, a.end())
            else:
                m = LOG_LINE.match(head)
                if not m:
                    continue
                is_pass = m.group(1).startswith("pass")
                passes += is_pass
                s = SESSION_FIELD.search(head)
                if s and is_pass and s.group(1) == DRIVER_SESSION:
                    continue
            if not s:
                continue
            c = COST_FIELD.search(head)
            try:
                cost = float(c.group(1)) if c else None
            except ValueError:
                cost = None
            if cost is not None and cost == cost and abs(cost) != float("inf"):
                logged_total += cost
            else:
                cost = None
            if s.group(1) == "None":
                if cost:
                    orphan_costs.append(cost)
            else:
                sessions.setdefault(s.group(1), None)
                if a:
                    owners.setdefault(s.group(1), (a.group(1), a.group(2)))
                if cost is not None:
                    sessions[s.group(1)] = (sessions[s.group(1)] or 0.0) + cost
    return passes, sessions, owners, logged_total, orphan_costs


def find_transcript(tdir, session):
    if not SESSION_ID.match(session):
        return None
    matches = sorted(glob.glob(os.path.join(glob.escape(tdir), "*", session + ".jsonl")))
    return matches[0] if matches else None


def message_text(content):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
            parts.append(block["text"])
    return "\n".join(parts)


def weighted(usage):
    cc = usage.get("cache_creation")
    if isinstance(cc, dict):
        cache = 1.25 * number(cc.get("ephemeral_5m_input_tokens")) \
            + 2 * number(cc.get("ephemeral_1h_input_tokens"))
    else:
        cache = 1.25 * number(usage.get("cache_creation_input_tokens"))
    return (number(usage.get("input_tokens")) + cache
            + 0.1 * number(usage.get("cache_read_input_tokens"))
            + 5 * number(usage.get("output_tokens")))


def read_transcript(path):
    """Returns (last cost-state modelUsage or None, {model: W}, first user message text)."""
    cost_state, messages, first_user = None, {}, None
    with open(path, errors="replace") as f:
        for n, line in enumerate(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            kind, msg = r.get("type"), r.get("message")
            if kind == "cost-state" and isinstance(r.get("modelUsage"), dict):
                cost_state = r["modelUsage"]
            elif kind == "user" and first_user is None and isinstance(msg, dict):
                first_user = message_text(msg.get("content"))
            elif kind == "assistant" and isinstance(msg, dict) and isinstance(msg.get("usage"), dict):
                mid = msg.get("id")
                messages[mid if isinstance(mid, str) else n] = (msg.get("model"), msg["usage"])
    weights = {}
    for model, usage in messages.values():
        if isinstance(model, str):
            weights[model] = weights.get(model, 0.0) + weighted(usage)
    return cost_state, weights, first_user or ""


def agent_type(meta_path):
    try:
        with open(meta_path) as f:
            meta = json.load(f)
    except (OSError, ValueError):
        return "unknown"
    if not isinstance(meta, dict) or not isinstance(meta.get("agentType"), str):
        return "unknown"
    kind = meta["agentType"]
    if kind == "general-purpose" and SIMPLIFY.search(str(meta.get("description") or "")):
        return "simplify"
    return kind[len("code-factory:"):] if kind.startswith("code-factory:") else kind


def tickets_in(text, prefix):
    if not prefix:
        return []
    found = re.findall(r"\b%s-\d+\b" % re.escape(prefix), text)
    return list(dict.fromkeys(found))


def owner_tickets(ticket_id, prefix):
    if prefix and re.fullmatch(r"%s-\d+" % re.escape(prefix), ticket_id):
        return [ticket_id]
    return []


def split_costs(model_costs, parts):
    """Adds each model's cost to parts[i]["cost"] by the parts' W of that model; W 0 goes to parts[0]."""
    for model, cost in model_costs.items():
        total = sum(p["weights"].get(model, 0.0) for p in parts)
        if total <= 0:
            parts[0]["cost"] += cost
            continue
        for p in parts:
            p["cost"] += cost * p["weights"].get(model, 0.0) / total


def build_session(session, logged, tdir, prefix, owner=None):
    """One record: {"missing": bool, "unattributed": float, "agent_session": bool,
    "parts": [{"type", "tickets", "cost"}]}; owner is the (agent, id) of an agent: line session."""
    transcript = find_transcript(tdir, session)
    cost_state, weights = None, {}
    if transcript:
        try:
            cost_state, weights, _ = read_transcript(transcript)
        except OSError:
            transcript = None
    if not transcript:
        return {"missing": True, "unattributed": logged or 0.0, "agent_session": False, "parts": []}
    if owner:
        own = {"type": owner[0], "tickets": owner_tickets(owner[1], prefix)}
    else:
        own = {"type": "manager", "tickets": []}
    parts = [dict(own, cost=0.0, weights=weights)]
    base = transcript[:-len(".jsonl")]
    for agent in sorted(glob.glob(os.path.join(glob.escape(base), "subagents", "agent-*.jsonl"))):
        try:
            _, a_weights, prompt = read_transcript(agent)
        except OSError:
            a_weights, prompt = {}, ""
        parts.append({"type": agent_type(agent[:-len(".jsonl")] + ".meta.json"),
                      "tickets": tickets_in(prompt, prefix), "cost": 0.0, "weights": a_weights})
    if cost_state is not None:
        model_costs = {m: number(u.get("costUSD")) for m, u in cost_state.items() if isinstance(u, dict)}
    else:
        for p in parts:
            p["weights"] = {"": sum(p["weights"].values())}
        model_costs = {"": logged or 0.0}
    split_costs(model_costs, parts)
    return {"missing": cost_state is None and logged is None, "unattributed": 0.0,
            "agent_session": bool(owner), "parts": parts}


def money(x):
    return "$%.4f" % x


def render(slug, since, until, passes, logged_total, records, orphan_costs):
    manager_cost, manager_runs = 0.0, 0
    agents, tickets = {}, {}
    unattributed = sum(orphan_costs)
    unattributed_runs = len(orphan_costs)
    for rec in records:
        if rec["unattributed"]:
            unattributed += rec["unattributed"]
            unattributed_runs += 1
        for i, p in enumerate(rec["parts"]):
            if i == 0 and not rec["agent_session"]:
                manager_cost += p["cost"]
                manager_runs += 1
                continue
            runs, cost = agents.get(p["type"], (0, 0.0))
            agents[p["type"]] = (runs + 1, cost + p["cost"])
            ids = p["tickets"] or [NO_TICKET]
            for t in ids:
                tickets[t] = tickets.get(t, 0.0) + p["cost"] / len(ids)
    total = manager_cost + unattributed + sum(c for _, c in agents.values())
    attributed = [t for t in tickets if t != NO_TICKET]
    per_ticket = money(total / len(attributed)) if attributed else "-"
    pct = lambda x: "%.1f%%" % (100 * x / total if total else 0)
    out = [
        "# Drive cost: %s %s..%s" % (slug, since or "start", until),
        "passes %d, sessions %d, transcripts missing %d"
        % (passes, len(records), sum(1 for r in records if r["missing"])),
        "total %s (logged %s)" % (money(total), money(logged_total)),
        "manager %s (%s)" % (money(manager_cost), pct(manager_cost)),
        "tickets %d, per ticket %s" % (len(attributed), per_ticket),
        "",
        "| agent | runs | cost | share |",
        "|-------|------|------|-------|",
        "| manager | %d | %s | %s |" % (manager_runs, money(manager_cost), pct(manager_cost)),
    ]
    for name, (runs, cost) in sorted(agents.items(), key=lambda kv: (-kv[1][1], kv[0])):
        out.append("| %s | %d | %s | %s |" % (name, runs, money(cost), pct(cost)))
    out.append("| unattributed | %d | %s | %s |" % (unattributed_runs, money(unattributed), pct(unattributed)))
    out += ["", "| ticket | cost |", "|--------|------|"]
    for t, cost in sorted(((t, c) for t, c in tickets.items() if t != NO_TICKET), key=lambda kv: (-kv[1], kv[0])):
        out.append("| %s | %s |" % (t, money(cost)))
    if NO_TICKET in tickets:
        out.append("| %s | %s |" % (NO_TICKET, money(tickets[NO_TICKET])))
    return "\n".join(out) + "\n"


def id_prefix(project_md):
    try:
        with open(project_md) as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        m = re.match(r"""^idPrefix:\s*["']?([A-Za-z0-9_]+)""", line)
        if m:
            return m.group(1)
    return None


def run(argv):
    ap = OneLineParser(prog="drive-cost.py", add_help=False)
    ap.add_argument("project_dir")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--transcripts")
    args = ap.parse_args(argv)
    since = parse_date(args.since, "--since") if args.since else None
    until = parse_date(args.until, "--until") if args.until else datetime.date.today()
    if since and since > until:
        raise Fail(2, "drive-cost.py: --since %s is after --until %s" % (since, until))
    project = os.path.abspath(args.project_dir)
    if not os.path.isdir(project):
        raise Fail(2, "drive-cost.py: not a directory: %s" % args.project_dir)
    tdir = args.transcripts or os.path.join(
        os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    passes, sessions, owners, logged_total, orphans = read_logs(os.path.join(project, "reports"), since, until)
    prefix = id_prefix(os.path.join(project, "PROJECT.md"))
    records = [build_session(s, logged, tdir, prefix, owners.get(s)) for s, logged in sorted(sessions.items())]
    return render(os.path.basename(project), since, until, passes, logged_total, records, orphans)


def main():
    try:
        sys.stdout.write(run(sys.argv[1:]))
    except Fail as e:
        print(e, file=sys.stderr)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())

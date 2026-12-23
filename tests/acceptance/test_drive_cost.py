import datetime
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "drive-cost.py")
SONNET = "claude-sonnet-5-5"
OPUS = "claude-opus-5-5"


def usage(inp=0, c5=0, c1=0, cr=0, out=0, legacy=None):
    u = {"input_tokens": inp, "cache_read_input_tokens": cr, "output_tokens": out}
    if legacy is None:
        u["cache_creation_input_tokens"] = c5 + c1
        u["cache_creation"] = {"ephemeral_5m_input_tokens": c5, "ephemeral_1h_input_tokens": c1}
    else:
        u["cache_creation_input_tokens"] = legacy
    return u


def assistant(model, mid, **kw):
    return {"type": "assistant", "message": {"id": mid, "model": model, "usage": usage(**kw)}}


def cost_state(**models):
    return {"type": "cost-state", "modelUsage": {m: {"costUSD": c} for m, c in models.items()}}


def log_line(n, session, cost, kind="pass"):
    label = "pass %d" % n if kind == "pass" else "discovery"
    return "10:%02d %s: ok changed=yes total=1 session=%s cost=%s turns=3 | done" % (n, label, session, cost)


def agent_line(n, agent, ticket, session, cost, model="m"):
    return "10:%02d agent: %s %s session=%s cost=%s model=%s | done" % (n, agent, ticket, session, cost, model)


def driver_pass(n, cost="9"):
    return "10:%02d pass %d: ok changed=yes total=1 session=driver cost=%s turns=- | done" % (n, n, cost)


class Project:
    """A project dir with drive logs and a transcripts dir, in a temp dir removed on cleanup."""

    def __init__(self, test, prefix="ENG"):
        self.root = tempfile.mkdtemp(prefix="cf-drive-cost-")
        test.addCleanup(shutil.rmtree, self.root, True)
        self.dir = os.path.join(self.root, "proj")
        self.reports = os.path.join(self.dir, "reports")
        self.transcripts = os.path.join(self.root, "transcripts")
        os.makedirs(self.reports)
        os.makedirs(self.transcripts)
        if prefix:
            self.write(os.path.join(self.dir, "PROJECT.md"),
                       "---\nslug: proj\nidPrefix: %s   # ids\n---\n" % prefix)

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def log(self, stamp, *lines):
        self.write(os.path.join(self.reports, "drive-%s.md" % stamp), "\n".join(lines) + "\n")

    def jsonl(self, path, records):
        self.write(path, "".join(json.dumps(r) + "\n" for r in records))

    def session(self, sid, records, project="p1"):
        self.jsonl(os.path.join(self.transcripts, project, sid + ".jsonl"), records)

    def agent(self, sid, name, records, agent_type=None, description="", prompt="", project="p1",
              meta=None):
        base = os.path.join(self.transcripts, project, sid, "subagents", "agent-" + name)
        content = prompt if isinstance(prompt, (str, list)) else ""
        first = {"type": "user", "message": {"role": "user", "content": content}}
        self.jsonl(base + ".jsonl", [first] + records)
        if meta is not None:
            self.write(base + ".meta.json", meta)
        elif agent_type:
            self.write(base + ".meta.json", json.dumps({"agentType": agent_type, "description": description}))

    def run(self, *args, project_dir=None, transcripts=True, env=None):
        argv = ["python3", SCRIPT, project_dir or self.dir, *args]
        if transcripts:
            argv += ["--transcripts", self.transcripts]
        merged = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
        merged.update(env or {})
        return subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT, env=merged)


def tables(out):
    agents, tickets = {}, {}
    for line in out.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 4 and cells[0] not in ("agent", "-------") and line.startswith("|"):
            agents[cells[0]] = (cells[1], cells[2], cells[3])
        elif len(cells) == 2 and line.startswith("|") and cells[0] not in ("ticket", "--------"):
            tickets[cells[0]] = cells[1]
    return agents, tickets


def line_with(out, start):
    return next(line for line in out.splitlines() if line.startswith(start))


def amount(text):
    return float(text.lstrip("$"))


def build_main_fixture(p):
    p.log("20261116-0000",
          log_line(1, "s1", "2.5"),
          log_line(2, "s2", "0.5"),
          "10:09 pass 3 not run: usage limit",
          "10:10 issue: session=ghost cost=99 | not a pass",
          "10:11 total cost: 9",
          log_line(3, "s3", "0.6"))
    p.log("20261121-2359",
          log_line(1, "s4", "1.2"),
          log_line(2, "s5", "-"),
          log_line(3, "s6", "0.7"),
          "10:20 pass 4: error changed=no total=1 session=None cost=0.25 turns=- | no result",
          log_line(0, "s7", "0.1", kind="discovery"),
          "10:30 stopped: done")
    p.log("20261115-2359", log_line(1, "out-before", "50"))
    p.log("20261122-0000", log_line(1, "out-after", "60"))
    for name in ("drive-notes.md", "drive-20261116-0000.md.bak", "old-drive-20261116-0000.md"):
        p.write(os.path.join(p.reports, name), "10:00 pass 1: ok session=other cost=70\n")

    p.session("s1", [
        cost_state(**{SONNET: 9.0, OPUS: 9.0}),
        cost_state(**{SONNET: 0.3, OPUS: 2.1}),
        assistant(OPUS, "m1", inp=10, c5=100),
        assistant(SONNET, "m2", inp=50),
    ])
    p.agent("s1", "impl", [
        assistant(OPUS, "i1", c1=50),
        assistant(OPUS, "i1", c1=50),
        assistant(OPUS, "i2", cr=1),
        assistant(OPUS, "i2", cr=1000),
        assistant(OPUS, "i2", cr=1000),
    ], agent_type="code-factory:implementer", prompt="Implement ENG-101, then ENG-101 again")
    p.agent("s1", "lead", [
        assistant(OPUS, "t1", out=13, legacy=8),
    ], agent_type="code-factory:tech-lead",
        prompt=[{"type": "text", "text": "Batch ENG-102"},
                {"type": "text", "text": "and ENG-103, ENG-103; not ENG-12a, AENG-9, or ABC-5"}])
    p.agent("s1", "simp", [assistant(SONNET, "s1", out=10)], agent_type="general-purpose",
            description="Simplify the batch", prompt="no ids here")

    p.session("s2", [cost_state(**{SONNET: 0.5})])
    p.agent("s2", "a", [assistant(SONNET, "a", out=20)], agent_type="general-purpose",
            description="SIMPLIFY pass", prompt="ENG-201")
    p.agent("s2", "b", [assistant(SONNET, "b", out=20)], agent_type="general-purpose",
            description="Run the tests", prompt="no ids")
    p.agent("s2", "c", [assistant(SONNET, "c", out=20)], prompt="ENG-202")
    p.agent("s2", "d", [assistant(SONNET, "d", out=20)], meta="{not json", prompt="ENG-202")

    p.session("s3", [cost_state(**{SONNET: 0.2, OPUS: 0.4}), assistant(SONNET, "m", out=10)])
    p.session("s4", [assistant(OPUS, "m", inp=100)])
    p.agent("s4", "r", [assistant(SONNET, "r", out=60)], agent_type="code-factory:review",
            prompt="Review ENG-401")
    p.session("s5", [assistant(OPUS, "m", inp=100)])
    p.session("s7", [cost_state(**{SONNET: 0.1}), assistant(SONNET, "m", out=1)])


class DriveCostCase(unittest.TestCase):
    def test_full_fixture_pins_attribution(self):
        p = Project(self)
        build_main_fixture(p)
        done = p.run("--since", "2026-11-16", "--until", "2026-11-21")
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout
        self.assertEqual(done.stderr, "")
        self.assertEqual(line_with(out, "# "), "# Drive cost: proj 2026-11-16..2026-11-21")
        self.assertEqual(line_with(out, "passes"), "passes 7, sessions 7, transcripts missing 2")
        self.assertEqual(line_with(out, "total"), "total $5.7500 (logged $5.8500)")
        self.assertEqual(line_with(out, "manager"), "manager $1.8415 (32.0%)")
        self.assertEqual(line_with(out, "tickets"), "tickets 6, per ticket $0.9583")
        agents, tickets = tables(out)
        self.assertEqual(agents, {
            "manager": ("6", "$1.8415", "32.0%"),
            "implementer": ("1", "$1.0244", "17.8%"),
            "tech-lead": ("1", "$0.3841", "6.7%"),
            "review": ("1", "$0.9000", "15.7%"),
            "simplify": ("2", "$0.2750", "4.8%"),
            "general-purpose": ("1", "$0.1250", "2.2%"),
            "unknown": ("2", "$0.2500", "4.3%"),
            "unattributed": ("2", "$0.9500", "16.5%"),
        })
        self.assertEqual(tickets, {
            "ENG-101": "$1.0244", "ENG-102": "$0.1921", "ENG-103": "$0.1921",
            "ENG-201": "$0.1250", "ENG-202": "$0.2500", "ENG-401": "$0.9000", "-": "$0.2750",
        })
        total = amount(line_with(out, "total").split()[1])
        self.assertAlmostEqual(sum(amount(c) for _, c, _ in agents.values()), total, places=3)
        self.assertAlmostEqual(
            sum(amount(c) for t, c in tickets.items() if t != "-") + amount(tickets["-"])
            + amount(agents["manager"][1]) + amount(agents["unattributed"][1]), total, places=3)

    def test_driver_pass_charges_each_agent_session_to_its_agent_and_ticket(self):
        p = Project(self)
        p.log("20261116-0000",
              agent_line(1, "implementer", "ENG-7", "a1", "1.0"),
              agent_line(2, "review", "batch-3", "a2", "0.5"),
              driver_pass(3))
        p.session("a1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        p.session("a2", [cost_state(**{SONNET: 0.5}), assistant(SONNET, "m", out=10)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        agents, tickets = tables(out)
        self.assertEqual(agents, {
            "manager": ("0", "$0.0000", "0.0%"),
            "implementer": ("1", "$1.0000", "66.7%"),
            "review": ("1", "$0.5000", "33.3%"),
            "unattributed": ("0", "$0.0000", "0.0%"),
        })
        self.assertEqual(tickets, {"ENG-7": "$1.0000", "-": "$0.5000"})
        self.assertEqual(line_with(out, "passes"), "passes 1, sessions 2, transcripts missing 0")
        self.assertEqual(line_with(out, "total"), "total $1.5000 (logged $1.5000)")

    def test_agent_lines_are_not_passes_and_stray_agent_text_is_ignored(self):
        p = Project(self)
        p.log("20261116-0000",
              agent_line(1, "implementer", "ENG-7", "a1", "1.0"),
              "10:02 note agent: implementer ENG-8 session=a2 cost=5 model=m",
              "agent: implementer ENG-9 session=a3 cost=5 model=m",
              "10:03 agent: implementer session=a4 cost=5 model=m",
              "10:04 agent: implementer ENG-9 | session=a5 cost=5")
        p.session("a1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        self.assertEqual(line_with(out, "passes"), "passes 0, sessions 1, transcripts missing 0")
        self.assertEqual(line_with(out, "total"), "total $1.0000 (logged $1.0000)")

    def test_mixed_log_keeps_session_pass_under_manager_and_driver_agents_under_their_rows(self):
        p = Project(self)
        p.log("20261116-0000",
              log_line(1, "s1", "2.0"),
              agent_line(2, "implementer", "ENG-7", "a1", "1.0"),
              driver_pass(3))
        p.session("s1", [cost_state(**{SONNET: 2.0}), assistant(SONNET, "m", out=10)])
        p.agent("s1", "x", [assistant(SONNET, "x", out=10)], agent_type="code-factory:review",
                prompt="Review ENG-5")
        p.session("a1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        agents, tickets = tables(out)
        self.assertEqual(agents["manager"], ("1", "$1.0000", "33.3%"))
        self.assertEqual(agents["review"], ("1", "$1.0000", "33.3%"))
        self.assertEqual(agents["implementer"], ("1", "$1.0000", "33.3%"))
        self.assertEqual(tickets, {"ENG-5": "$1.0000", "ENG-7": "$1.0000"})
        self.assertEqual(line_with(out, "passes"), "passes 2, sessions 2, transcripts missing 0")
        self.assertEqual(line_with(out, "total"), "total $3.0000 (logged $3.0000)")

    def test_agent_id_is_a_ticket_only_when_it_is_exactly_prefix_dash_number(self):
        p = Project(self)
        p.log("20261116-0000", *[agent_line(n, "implementer", ticket, "a%d" % n, "1.0")
                                 for n, ticket in enumerate(["ENG-12b", "xENG-12", "batch-3", "ENG-"])])
        for n in range(4):
            p.session("a%d" % n, [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        _, tickets = tables(p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout)
        self.assertEqual(tickets, {"-": "$4.0000"})

    def test_agent_session_subagents_keep_their_own_type_and_tickets(self):
        p = Project(self)
        p.log("20261116-0000", agent_line(1, "tech-lead", "ENG-7", "a1", "1.0"), driver_pass(2))
        p.session("a1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        p.agent("a1", "x", [assistant(SONNET, "x", out=30)], agent_type="code-factory:review",
                prompt="Review ENG-8")
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        agents, tickets = tables(out)
        self.assertEqual(agents["manager"][0], "0")
        self.assertEqual(agents["tech-lead"], ("1", "$0.2500", "25.0%"))
        self.assertEqual(agents["review"], ("1", "$0.7500", "75.0%"))
        self.assertEqual(tickets, {"ENG-7": "$0.2500", "ENG-8": "$0.7500"})

    def test_agent_lines_without_cost_or_transcript_follow_the_unattributed_rules(self):
        p = Project(self)
        p.log("20261116-0000",
              agent_line(1, "implementer", "ENG-7", "None", "0.4"),
              agent_line(2, "review", "ENG-7", "gone", "0.6"),
              agent_line(3, "simplify", "ENG-7", "a3", "-"),
              driver_pass(4))
        p.session("a3", [assistant(SONNET, "m", out=10)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        agents, _ = tables(out)
        self.assertEqual(agents["unattributed"], ("2", "$1.0000", "100.0%"))
        self.assertEqual(agents["manager"][0], "0")
        self.assertEqual(line_with(out, "passes"), "passes 1, sessions 2, transcripts missing 2")
        self.assertEqual(line_with(out, "total"), "total $1.0000 (logged $1.0000)")

    def test_repeated_agent_session_id_is_one_session_charged_to_the_first_line(self):
        p = Project(self)
        p.log("20261116-0000",
              agent_line(1, "implementer", "ENG-7", "a1", "1.0"),
              agent_line(2, "review", "ENG-9", "a1", "0.5"),
              log_line(3, "a1", "0.25"))
        p.session("a1", [assistant(SONNET, "m", out=10)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        agents, tickets = tables(out)
        self.assertEqual(agents["implementer"], ("1", "$1.7500", "100.0%"))
        self.assertEqual(agents["manager"][0], "0")
        self.assertEqual(tickets, {"ENG-7": "$1.7500"})
        self.assertEqual(line_with(out, "passes"), "passes 1, sessions 1, transcripts missing 0")
        self.assertEqual(line_with(out, "total"), "total $1.7500 (logged $1.7500)")

    def test_agent_session_split_by_logged_cost_without_cost_state_goes_to_its_agent(self):
        p = Project(self)
        p.log("20261116-0000", agent_line(1, "implementer", "ENG-7", "a1", "0.8"))
        p.session("a1", [{"type": "user", "message": {"content": "hi"}}])
        agents, tickets = tables(p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout)
        self.assertEqual(agents["implementer"], ("1", "$0.8000", "100.0%"))
        self.assertEqual(tickets, {"ENG-7": "$0.8000"})


    def test_description_matching_simplify_changes_only_general_purpose_agents(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        p.session("s1", [cost_state(**{SONNET: 1.0})])
        p.agent("s1", "a", [assistant(SONNET, "a", out=10)], agent_type="code-factory:implementer",
                description="Simplify the code")
        agents, _ = tables(p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout)
        self.assertEqual(set(agents), {"manager", "implementer", "unattributed"})

    def test_every_dollar_amount_has_at_most_four_decimals(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "0.123456789"))
        p.session("s1", [cost_state(**{SONNET: 0.123456789, OPUS: 0.3333333333}),
                         assistant(OPUS, "m", inp=1), assistant(SONNET, "n", inp=3)])
        p.agent("s1", "a", [assistant(OPUS, "x", inp=2)], agent_type="code-factory:implementer",
                prompt="ENG-1 ENG-2 ENG-3")
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        amounts = re.findall(r"\$(\d+)(?:\.(\d+))?", out)
        self.assertGreater(len(amounts), 8)
        for _, decimals in amounts:
            self.assertLessEqual(len(decimals), 4)

    def test_repeated_message_id_counts_once(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        p.session("s1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        p.agent("s1", "a", [assistant(SONNET, "x", out=10)] * 4,
                agent_type="code-factory:implementer", prompt="ENG-1")
        agents, _ = tables(p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout)
        self.assertEqual(agents["manager"][1], "$0.5000")
        self.assertEqual(agents["implementer"][1], "$0.5000")

    def test_record_without_message_id_counts_on_its_own(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        bare = {"type": "assistant", "message": {"model": SONNET, "usage": usage(out=10)}}
        p.session("s1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        p.agent("s1", "a", [bare, bare], agent_type="code-factory:implementer", prompt="x")
        agents, _ = tables(p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout)
        self.assertEqual(agents["manager"][1], "$0.3333")
        self.assertEqual(agents["implementer"][1], "$0.6667")

    def test_no_idprefix_sends_every_agent_to_dash(self):
        p = Project(self, prefix=None)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        p.session("s1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)])
        p.agent("s1", "a", [assistant(SONNET, "x", out=10)], agent_type="code-factory:implementer",
                prompt="ENG-101")
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        self.assertEqual(tables(out)[1], {"-": "$0.5000"})
        self.assertEqual(line_with(out, "tickets"), "tickets 0, per ticket -")

    def test_found_transcript_without_cost_state_and_without_logged_cost_adds_zero(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s5", "-"))
        p.session("s5", [assistant(OPUS, "m", inp=100)])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        self.assertEqual(line_with(out, "passes"), "passes 1, sessions 1, transcripts missing 1")
        self.assertEqual(line_with(out, "total"), "total $0.0000 (logged $0.0000)")

    def test_no_cost_state_and_no_weight_goes_to_manager(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "0.8"))
        p.session("s1", [{"type": "user", "message": {"content": "hi"}}])
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        self.assertEqual(line_with(out, "manager"), "manager $0.8000 (100.0%)")
        self.assertEqual(line_with(out, "passes"), "passes 1, sessions 1, transcripts missing 0")

    def test_window_edges_are_inclusive(self):
        cases = [
            ("2026-11-16", "2026-11-21", 2),
            ("2026-11-16", "2026-11-16", 1),
            ("2026-11-21", "2026-11-21", 1),
            (None, "2026-11-21", 3),
        ]
        for since, until, passes in cases:
            with self.subTest(since=since, until=until):
                p = Project(self)
                for stamp in ("20261115-2359", "20261116-0000", "20261121-2359", "20261122-0000"):
                    p.log(stamp, log_line(1, "None", "-"))
                args = (["--since", since] if since else []) + ["--until", until]
                done = p.run(*args)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("passes %d," % passes, done.stdout)

    def test_seconds_and_suffixed_names_are_counted_and_malformed_ones_ignored(self):
        counted = ["20261116-0000", "20261116-000000", "20261116-000000_01", "20261116-000000_10"]
        ignored = ["20261116-0000_01", "20261116-000000_1", "20261116-000000_001", "20261116-00000"]
        p = Project(self)
        for stamp in counted:
            p.log(stamp, log_line(1, "None", "-"))
        for stamp in ignored:
            p.log(stamp, log_line(1, "None", "-"))
        done = p.run("--since", "2026-11-16", "--until", "2026-11-16")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("passes %d," % len(counted), done.stdout)

    def test_default_until_is_today(self):
        today = datetime.date.today()
        p = Project(self)
        for day in (today - datetime.timedelta(days=1), today, today + datetime.timedelta(days=1)):
            p.log(day.strftime("%Y%m%d-1200"), log_line(1, "None", "-"))
        done = p.run("--since", (today - datetime.timedelta(days=1)).isoformat())
        self.assertIn("passes 2,", done.stdout)
        self.assertIn("..%s" % today.isoformat(), line_with(done.stdout, "# "))
        self.assertIn("passes 2,", p.run().stdout)

    def test_header_shows_start_without_since(self):
        p = Project(self)
        done = p.run("--until", "2026-11-21")
        self.assertEqual(line_with(done.stdout, "# "), "# Drive cost: proj start..2026-11-21")

    def test_no_log_in_window_prints_zero_report(self):
        p = Project(self)
        p.log("20261101-0000", log_line(1, "s1", "5"))
        done = p.run("--since", "2026-11-16", "--until", "2026-11-21")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(line_with(done.stdout, "passes"), "passes 0, sessions 0, transcripts missing 0")
        self.assertEqual(line_with(done.stdout, "total"), "total $0.0000 (logged $0.0000)")
        self.assertEqual(line_with(done.stdout, "tickets"), "tickets 0, per ticket -")
        self.assertIn("| agent | runs | cost | share |", done.stdout)
        self.assertIn("| ticket | cost |", done.stdout)

    def test_first_transcript_dir_in_sorted_order_wins_with_its_agents(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        p.session("s1", [cost_state(**{SONNET: 1.0}), assistant(SONNET, "m", out=10)], project="a-proj")
        p.session("s1", [cost_state(**{SONNET: 5.0}), assistant(SONNET, "m", out=10)], project="b-proj")
        p.agent("s1", "x", [assistant(SONNET, "x", out=10)], agent_type="code-factory:implementer",
                prompt="ENG-9", project="b-proj")
        out = p.run("--since", "2026-11-16", "--until", "2026-11-16").stdout
        self.assertEqual(line_with(out, "total"), "total $1.0000 (logged $1.0000)")
        self.assertNotIn("implementer", out)

    def test_default_transcripts_dir_is_claude_config_dir_projects(self):
        p = Project(self)
        p.log("20261116-0000", log_line(1, "s1", "1"))
        config = os.path.join(p.root, "config")
        p.jsonl(os.path.join(config, "projects", "p1", "s1.jsonl"), [cost_state(**{SONNET: 0.7})])
        done = p.run("--since", "2026-11-16", "--until", "2026-11-16", transcripts=False,
                     env={"CLAUDE_CONFIG_DIR": config})
        self.assertIn("transcripts missing 0", done.stdout)
        self.assertEqual(line_with(done.stdout, "total"), "total $0.7000 (logged $1.0000)")

    def test_invalid_inputs_exit_with_one_stderr_line_and_no_stdout(self):
        for name, args, kw, code in [
            ("bad since", ["--since", "2026-13-01"], {}, 2),
            ("compact since", ["--since", "20261101"], {}, 2),
            ("bad until", ["--until", "tomorrow"], {}, 2),
            ("since after until", ["--since", "2026-11-21", "--until", "2026-11-16"], {}, 2),
            ("unknown option", ["--nope", "1"], {}, 2),
            ("missing project", [], {"project_dir": "/nonexistent-cf-project"}, 2),
        ]:
            with self.subTest(name):
                done = Project(self).run(*args, **kw)
                self.assertEqual(done.returncode, code)
                self.assertEqual(done.stdout, "")
                self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)

    def test_project_dir_that_is_a_file_exits_2(self):
        p = Project(self)
        done = p.run(project_dir=os.path.join(p.dir, "PROJECT.md"))
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertEqual(len(done.stderr.strip().splitlines()), 1)

    def test_reports_that_is_a_file_exits_1(self):
        p = Project(self)
        shutil.rmtree(p.reports)
        p.write(p.reports, "not a dir")
        done = p.run()
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertEqual(len(done.stderr.strip().splitlines()), 1)

    def test_missing_reports_dir_prints_zero_report(self):
        p = Project(self)
        shutil.rmtree(p.reports)
        done = p.run()
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertEqual(line_with(done.stdout, "passes"), "passes 0, sessions 0, transcripts missing 0")
        self.assertEqual(line_with(done.stdout, "total"), "total $0.0000 (logged $0.0000)")


if __name__ == "__main__":
    unittest.main()

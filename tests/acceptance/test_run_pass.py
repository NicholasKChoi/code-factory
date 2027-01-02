"""Acceptance cases for scripts/run-pass.py, on a scratch factory with a stub claude."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import types
import unittest
from unittest import mock

import ghstub
from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "run-pass.py")
GRAPH_EXEC = "os.execv(sys.executable, [sys.executable, 'REAL', *sys.argv[1:]])\n"
HANDOFF_LINE = re.compile(r"^h\d+ \S+ (return|error|state|ci|auto-merge|merged) \S+ \S+ \S+ \S.*$")

STUB = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys, time
argv = sys.argv[1:]
prompt = argv[argv.index("-p") + 1]
agent = argv[argv.index("--agent") + 1].split(":", 1)[1]
model = argv[argv.index("--model") + 1]
rid = re.search(r"^(?:Ticket|Milestone) (\w+(?:-\d+)?)", prompt, re.M).group(1)
report = re.search(r"Your report at (\S+) is|Write the plan to (\S+),", prompt)
report = report.group(1) or report.group(2)
project = re.search(r"^PROJECT_DIR: (.*)$", prompt, re.M).group(1)
d = os.environ["STUB_DIR"]
key = agent + " " + rid
cnt_path = os.path.join(d, "count-" + key.replace(" ", "_"))
attempt = int(open(cnt_path).read()) if os.path.exists(cnt_path) else 0
open(cnt_path, "w").write(str(attempt + 1))
table = json.load(open(os.path.join(d, "table.json")))
entries = table.get(key) or table.get(agent) or [{"report": None}]
e = entries[min(attempt, len(entries) - 1)]

def row():
    cols = None
    for line in open(os.path.join(project, "TASK-GRAPH.md")):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            cols = cells
        elif cells and cells[0] == rid:
            return dict(zip(cols, cells))
    return {}

start = time.time()
status = row().get("status")

def running():
    return len([f for f in os.listdir(d) if f.startswith("running-")])

peak = None
if e.get("track"):
    open(os.path.join(d, "running-" + rid), "w").close()
    peak = running()
if e.get("barrier"):
    open(os.path.join(d, "arrive-" + rid), "w").close()
    give_up = time.time() + 30
    while len([f for f in os.listdir(d) if f.startswith("arrive-")]) < e["barrier"] and time.time() < give_up:
        time.sleep(0.05)
if e.get("track"):
    # Stay registered until another launch joins, so a driver that ignores its cap shows the overlap.
    give_up = time.time() + 2
    while running() <= e["barrier"] and time.time() < give_up:
        time.sleep(0.05)
    peak = max(peak, running())
    os.remove(os.path.join(d, "running-" + rid))
time.sleep(e.get("sleep", 0))
tip = ""
if e.get("commit"):
    with open(os.path.join(os.getcwd(), "work-%d.txt" % time.time_ns()), "w") as f:
        f.write("x\n")
    subprocess.run(["git", "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", "work"], check=True, capture_output=True)
    tip = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
ran = None
if e.get("run"):
    ran = subprocess.run(e["run"], shell=True, capture_output=True, text=True).stdout
if e.get("report") is not None:
    with open(report, "w") as f:
        f.write(e["report"].replace("{tip}", tip).replace("{branchTip}", row().get("branchTip", "")))
rec = {"agent": agent, "id": rid, "model": model, "argv": argv, "attempt": attempt, "status": status,
       "start": start, "end": time.time(), "report": report, "cwd": os.getcwd(), "ran": ran,
       "drive_pass": os.environ.get("CODE_FACTORY_DRIVE_PASS"), "prompt": prompt, "peak": peak}
with open(os.path.join(d, "log.jsonl"), "a") as f:
    f.write(json.dumps(rec) + "\n")
print(json.dumps({"result": e.get("result", "done"), "session_id": "s-%s-%d" % (key.replace(" ", "-"), attempt),
                  "total_cost_usd": e.get("cost", 0.25), "is_error": e.get("is_error", False)}))
'''

READY = "# Spec gate\n\n## Verdict\nverdict: READY\n"
WRITTEN = "# Ticket\n\n## Verdict\nverdict: WRITTEN\nticket: t\nrisk: {risk}\nquestions: 0\n"
NEEDS_REVIEW = "# Impl\n\n## Verdict\nverdict: needs_review\ntip: {tip}\n"
APPROVE = "# Review\n\n## Verdict\nverdict: APPROVE\ntip: {branchTip}\n"
PASS = "# Acc\n\n## Verdict\nverdict: PASS\ntip: {branchTip}\n"
BLOCKED = "# Impl\n\n## Verdict\nverdict: blocked\nreason: stub\n"
SUITE_PASS = "# Suite\n\n## Verdict\nverdict: PASS\nsha: {branchTip}\nenvironment: ok\n"
SUITE_BLOCKER = "# Suite\n\n## Verdict\nverdict: BLOCKER\n"
LIMIT_TEXT = "You've hit your limit · resets 3pm"


def suite_fail(cls, rid="ENG-7", items=()):
    fixes = f"## Required fixes\n\n### {rid}\n" + "".join(i + "\n" for i in items) + "\n" if items else ""
    return (f"# Suite\n\n{fixes}## Verdict\nverdict: FAIL\nsha: {{branchTip}}\nenvironment: ok\n"
            f"fail: {rid} {cls}\n")


def tech_lead(word, *prs):
    bodies = "".join(f"body: {x.split()[1]} rewritten\n" for x in prs if x.endswith(" update"))
    return f"# Tech lead\n\n## Verdict\nverdict: {word}\n" + "".join(f"pr: {x}\n" for x in prs) + bodies


def opened(*prs):
    return tech_lead("OPENED", *(prs or ("ENG-7 301 {branchTip} new",)))


def needs_spec(*gaps):
    owner = sum(g.endswith("[owner]") for g in gaps)
    mech = sum(g.endswith("[mechanical]") for g in gaps)
    return ("# Spec gate\n\n## Spec gaps\n" + "".join(f"- {g}\n" for g in gaps) +
            f"\n## Verdict\nverdict: NEEDS_SPEC\ngaps: {len(gaps)} owner={owner} mechanical={mech}\n")


def fixes_report(word, items, extra=""):
    return ("# Gate\n\nFindings.\n\n## Required fixes\n" + "".join(i + "\n" for i in items) +
            f"\n## Verdict\nverdict: {word}\n{extra}")


def request_changes(items, text_only="no"):
    return fixes_report("REQUEST_CHANGES", items, f"tip: {{branchTip}}\ntext-only: {text_only}\n")


def impl_defect(items):
    return fixes_report("IMPL_DEFECT", items, "tip: {branchTip}\n")


def ticket_text(rid="ENG-7", ttype="Feature", risk="standard", milestone="M1", criteria=3, tail=""):
    crit = "".join(f"- [ ] criterion {i} holds\n" for i in range(1, criteria))
    return f"""# {rid}: Add widget

- **Type**: {ttype}
- **Component**: scripts
- **Milestone**: {milestone}
- **Priority**: medium
- **Risk**: {risk}
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 40 (one function)
- **Depends on**: none
- **On merge**: none
- **Source**: test

## Context

A widget is needed.

## Scope

Add the widget function to the widget module (new).

**Out of scope:** everything else.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

{crit}- [ ] No INVARIANTS.md regressions

## Open questions

none
{tail}"""


class RunPassCase(ScratchCase):
    def setUp(self):
        super().setUp()
        s = self.s
        self.stub_dir = os.path.join(s.root, "stub")
        os.mkdir(self.stub_dir)
        stub = os.path.join(s.root, "bin", "claude")
        with open(stub, "w") as f:
            f.write(STUB)
        os.chmod(stub, 0o755)
        self.table = {"implementer": [{"report": BLOCKED}], "suite": [{"report": SUITE_BLOCKER}]}
        self.project_md()
        self.repo_md()
        self.checkpoint({})
        os.makedirs(os.path.join(s.project, "tickets"))
        os.makedirs(os.path.join(s.project, "reports"))
        with open(os.path.join(s.project, "reports", ".keep"), "w"):
            pass
        self.commit_state("init")

    # -- setup helpers --

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def project_md(self, **kw):
        fields = {"slug": "test", "idPrefix": "ENG", "branchPrefix": "eng", "reworkCap": "3",
                  "respecThreshold": "2", "questionBoard": "false", "components": "[scripts]"}
        fields.update(kw)
        self.write(os.path.join(self.s.project, "PROJECT.md"),
                   "---\n" + "".join(f"{k}: {v}\n" for k, v in fields.items()) + "---\n\n## Decisions\n")

    def repo_md(self, models=None, push="false", extra=""):
        path = os.path.join(self.s.factory, "REPO.md")
        text = self.read(path)
        text = re.sub(r"(?m)^pushState:.*$", f"pushState: {push}", text)
        text = re.sub(r"(?m)^acceptanceHarness:.*$", 'acceptanceHarness: "tests/acceptance/test_<name>.py"', text)
        if models is not None:
            text = re.sub(r"(?m)^models:.*$", models, text)
        text = re.sub(r"(?m)^repo:.*$", "repo: owner/name" + extra, text)
        self.write(path, text)

    def checkpoint(self, extra):
        cp = {"openPRs": {}, "lastBaseSha": self.s.git("rev-parse", "origin/main")}
        cp.update(extra)
        self.write(os.path.join(self.s.project, "checkpoint.json"), json.dumps(cp))

    def commit_state(self, msg="setup"):
        f = self.s.factory
        self.s.git("add", ".", cwd=f)
        if self.s.git("status", "--porcelain", cwd=f):
            self.s.git("commit", "-qm", msg, cwd=f)

    def ticket(self, rid="ENG-7", name="add-widget", **kw):
        rel = f"tickets/{rid}-{name}.md"
        self.write(os.path.join(self.s.project, rel), ticket_text(rid, **kw))
        return rel

    def row(self, rid="ENG-7", status="draft", risk="standard", ttype="Feature", milestone="M1",
            criteria=3, tail="", **cells):
        rel = self.ticket(rid, ttype=ttype, risk=risk, milestone=milestone, criteria=criteria, tail=tail)
        cells.setdefault("criteria", "M1.1" if milestone != "none" else "none")
        self.s.add_row(id=rid, title="t", milestone=milestone, component="scripts", risk=risk,
                       status=status, ticket=rel, **cells)
        return rel

    def branch(self, name):
        """A task checkout with one commit; returns its tip."""
        self.s.run("scripts/checkout.py", "task", self.s.project, name, "origin/main", check=True)
        d = os.path.join(self.s.factory, "worktrees", name)
        return self.s.commit(d, "work.txt", name + "\n", "work")

    def built_row(self, rid="ENG-7", status="needs_review", **kw):
        br = f"eng-{rid.split('-')[1]}-add-widget"
        tip = self.branch(br)
        self.row(rid, status=status, branch=br, branchTip=tip, **kw)
        return tip

    def clear_handoff(self):
        os.remove(os.path.join(self.s.project, "reports", "driver-handoff.md"))
        self.commit_state("clear handoff")

    def assertSet(self, rid, status):
        self.assertRegex(self.err, rf"(?m) set {rid} {status}( |$)")

    def reply(self, key, *entries):
        self.table[key] = [e if isinstance(e, dict) else {"report": e} for e in entries]

    # -- run and read --

    def run_driver(self, *args, env=None, script=SCRIPT):
        self.commit_state()
        with open(os.path.join(self.stub_dir, "table.json"), "w") as f:
            json.dump(self.table, f)
        merged = dict(self.s.env, STUB_DIR=self.stub_dir)
        merged.update(env or {})
        p = subprocess.run([sys.executable, script, self.s.project, *args], env=merged, capture_output=True,
                           text=True, timeout=180)
        self.out = p.stdout
        self.err = p.stderr
        return p

    def field(self, name):
        m = re.search(rf"(?m)^{name}: (.*)$", self.out)
        return m.group(1) if m else None

    def calls(self, agent=None, rid=None):
        path = os.path.join(self.stub_dir, "log.jsonl")
        if not os.path.exists(path):
            return []
        recs = [json.loads(line) for line in self.read(path).splitlines()]
        return [r for r in recs if (agent is None or r["agent"] == agent) and (rid is None or r["id"] == rid)]

    def answered(self, blocks):
        self.write(os.path.join(self.s.project, "QUESTIONS.md"),
                   "\n\nnext: Q2\n\n## Q1: q\nkind: decision\n" + (f"blocks: {blocks}\n" if blocks else "") +
                   "answered: 2026-11-18T00:00Z test\n\n### Answer\nyes\n")

    def move_base(self):
        self.s.commit(self.s.code, "new.txt", "x\n", "moved")
        self.s.git("push", "-q", "origin", "main")

    def get(self, rid="ENG-7"):
        out = self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "get", rid,
                         check=True).stdout
        return dict(line.split("=", 1) for line in out.splitlines() if "=" in line)

    def handoff(self):
        path = os.path.join(self.s.project, "reports", "driver-handoff.md")
        if not os.path.exists(path):
            return []
        lines = self.read(path).splitlines()
        for line in lines:
            self.assertRegex(line, HANDOFF_LINE)
        keys = [line.split()[0] for line in lines]
        self.assertEqual(len(keys), len(set(keys)))
        p = self.s.run("scripts/driver-handoff.py", "list", self.s.project)
        self.assertEqual(p.returncode, 0, p.stdout)
        return lines

    def state_clean(self):
        return self.s.git("status", "--porcelain", cwd=self.s.factory) == ""

    def run_logs(self):
        d = os.path.join(self.s.project, "reports")
        return sorted(f for f in os.listdir(d) if f.startswith("run-"))

    def ticket_of(self, rid="ENG-7"):
        return self.read(os.path.join(self.s.project, self.get(rid)["ticket"]))


BASE_MOVED = "origin/main moved since lastBaseSha"
UNTRIAGED = "backlog item to triage or debug"


class PrescanTest(RunPassCase):
    def assert_refused(self, reason):
        self.commit_state()
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        logs = self.run_logs()
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("result"), "needs-manager")
        self.assertIn(reason, self.field("reason"))
        self.assertEqual(self.calls(), [])
        self.assertTrue(self.state_clean())
        self.assertEqual(self.run_logs(), logs)
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)

    def setUp(self):
        super().setUp()
        self.row("ENG-7", status="draft")
        self.reply("spec-gate", READY)

    def test_handoff_file(self):
        self.write(os.path.join(self.s.project, "reports", "driver-handoff.md"), "h1 ENG-1 state - - - x\n")
        self.assert_refused("handoff file")

    def test_answered_board_item_naming_no_task(self):
        for blocks in ("", "the release"):
            with self.subTest(blocks):
                self.answered(blocks)
                self.assert_refused("answered board item Q1 names no task")

    def test_backlog_milestone_tag_later_in_the_first_line_passes(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "- later idea (milestone)\n- (milestone) tidy (docs)\n")
        self.commit_state()
        self.run_driver()
        self.assertIn("pick: run (driver)", self.err)

    def test_pr_read_fails(self):
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}})
        for gh, reason in [({"stdout": "not JSON"}, "read failed: gh api pulls/12 output is not JSON"),
                           ({"code": 1}, "read failed")]:
            with self.subTest(gh=gh):
                self.s.stub_gh(**gh)
                self.assert_refused(reason)

    def test_open_draft_pr_passes(self):
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}})
        self.s.stub_gh(stdout=json.dumps(ghstub.rest_pr()))
        self.run_driver()
        self.assertIn("pick: run (driver)", self.err)

    def test_side_states(self):
        for st in ("blocked", "bounced", "in_progress"):
            with self.subTest(st):
                self.s.add_row(id=f"ENG-{st}", title="t", milestone="M1", status=st)
                self.assert_refused(f"row ENG-{st} {st}")
                self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set",
                           f"ENG-{st}", "status=superseded", check=True)

    def test_needs_spec_not_respecced(self):
        self.row("ENG-8", status="needs_spec")
        self.write(os.path.join(self.s.project, "reports", "ENG-8-spec-gate-1.md"), "x\n")
        self.assert_refused("ENG-8 needs_spec")

    def test_unknown_status(self):
        self.s.add_row(id="ENG-8", title="t", milestone="M1", status="queued")
        self.assert_refused("unknown status ENG-8 queued")

    def test_superseded_row_is_not_live(self):
        self.s.add_row(id="ENG-8", title="t", milestone="M1", status="superseded")
        self.run_driver()
        self.assertIn("pick: run (driver)", self.err)

    def test_rework_above_cap(self):
        self.row("ENG-8", status="rework", reworkCount="4")
        self.assert_refused("reworkCount above reworkCap")

    def test_rework_at_cap_runs(self):
        self.row("ENG-8", status="rework", reworkCount="3")
        self.run_driver()
        self.assertIn("pick: run (driver)", self.err)

    def test_milestone_record(self):
        self.checkpoint({"milestone": {"id": "M2", "step": "2 plan"}})
        self.assert_refused("milestone")

    def test_stale_body_open(self):
        self.write(os.path.join(self.s.project, "reports", "run-20260101-0000.md"),
                   "mode: run\n10:00 needs-you: PR #5 body rewrite unsaved (next.sh exit 1): fix it\n"
                   "10:01 ended 10:01 ok\n")
        self.assert_refused("stale-body")


class WaitingTest(RunPassCase):
    """Work that is the manager's but stops no other task: the pass runs, then exits 10 naming it."""

    def setUp(self):
        super().setUp()
        self.row("ENG-7", status="draft")
        self.reply("spec-gate", READY)

    def assert_plans(self, reason):
        p = self.run_driver("--dry-run")
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertIn("plan: spec spec-gate ENG-7 (sonnet)", self.out)
        self.assertEqual(self.field("reason"), reason)

    def test_untriaged_backlog(self):
        for name, text in (
            ("no tag", "# Backlog\n\n- (milestone) fine\n- an idea\n"),
            ("another tag left of milestone", "- (debug) broken (milestone)\n"),
            ("milestone on a continuation line only", "- idea\n  (milestone) continued\n"),
        ):
            with self.subTest(name):
                self.write(os.path.join(self.s.factory, "BACKLOG.md"), text)
                self.assert_plans(UNTRIAGED)

    def test_backlog_and_moved_base_are_both_named(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "- an idea\n")
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}, "lastBaseSha": "0" * 40})
        self.s.stub_gh(stdout=json.dumps(ghstub.rest_pr()))
        before = json.loads(self.read(os.path.join(self.s.project, "checkpoint.json")))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("result"), "needs-manager")
        self.assertEqual(self.field("changed"), "yes")
        self.assertEqual(len(self.calls("implementer", "ENG-7")), 1)
        self.assertEqual(self.field("reason"), f"handoff: 1 items; {UNTRIAGED}; {BASE_MOVED}")
        self.assertEqual(len(self.handoff()), 1, "only the implementer's return is handed off")
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[-1]))
        for text in (UNTRIAGED, BASE_MOVED):
            self.assertIn(f" waits for a manager: {text}\n", log)
        self.assertTrue(self.state_clean())
        self.assertEqual(json.loads(self.read(os.path.join(self.s.project, "checkpoint.json"))), before)

    def test_pr_not_an_open_draft(self):
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}})
        self.row("ENG-6", status="in_review", pr="12")
        self.row("ENG-8", status="spec_ready", dependsOn="ENG-6")
        for name, pr in (("un-drafted", dict(ghstub.rest_pr(), draft=False)), ("closed", ghstub.rest_pr(state="CLOSED"))):
            with self.subTest(name):
                self.s.stub_gh(stdout=json.dumps(pr))
                self.assert_plans("PR #12 not an open draft")
        self.run_driver()
        self.assertEqual({c["id"] for c in self.calls()}, {"ENG-7"})
        self.assertEqual(self.get("ENG-6")["status"], "in_review")
        self.assertEqual(self.get("ENG-8")["status"], "spec_ready", "its dependency is not integrated")

    def test_answered_item_holds_the_tasks_it_names(self):
        self.row("ENG-8", status="draft")
        self.row("ENG-9", status="draft", milestone="M3")
        self.s.add_row(id="ENG-10", title="t", milestone="M1", status="blocked")
        self.answered("ENG-7 (add-widget), ENG-10, M3.1 (a criterion)")
        self.run_driver()
        self.assertEqual({c["id"] for c in self.calls()}, {"ENG-8"})
        self.assertIn("answered board item Q1", self.field("reason"))
        self.assertEqual([self.get(i)["status"] for i in ("ENG-7", "ENG-9", "ENG-10")], ["draft", "draft", "blocked"])

    def test_answered_item_that_holds_nothing(self):
        for blocks in ("none", "BACKLOG", "retro"):
            with self.subTest(blocks):
                self.answered(blocks)
                self.assert_plans("answered board item Q1")

    def test_an_answer_with_a_fixed_effect_needs_no_manager(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "")
        self.write(os.path.join(self.s.project, "QUESTIONS.md"),
                   "\n\nnext: Q2\n\n## Q1: q\nkind: handoff\nblocks: none\noptions: A) Done | B) Not now\n"
                   "answered: 2026-11-18T00:00Z test\n\n### Answer\nA) Done\n")
        p = self.run_driver()
        self.assertEqual((p.returncode, self.field("reason")), (10, "handoff: 1 items"), "only the fixture's row")
        self.assertEqual((self.field("answer"), self.field("changed")), ("Q1 -> done, deleted", "yes"))
        self.assertNotIn("## Q1", self.read(os.path.join(self.s.project, "QUESTIONS.md")))
        self.assertTrue(self.state_clean())

    def test_nothing_else_to_do_writes_nothing(self):
        self.answered("ENG-7")
        self.commit_state()
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), "answered board item Q1")
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.field("changed"), "no")
        self.assertEqual(self.run_logs(), [])
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)

    def test_a_blocked_row_still_refuses_first(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "- an idea\n")
        self.s.add_row(id="ENG-8", title="t", milestone="M1", status="blocked")
        self.run_driver()
        self.assertEqual(self.field("reason"), "row ENG-8 blocked")
        self.assertEqual(self.calls(), [])


class TicketsTest(RunPassCase):
    """Tagged BACKLOG.md items become tickets."""
    BUG = "- (standalone bug) scripts/a.py `go` fails on x (owner via session, 2026-12-31)"

    def setUp(self):
        super().setUp()
        self.reply("spec-gate", READY)

    def backlog(self, *lines):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "# Backlog\n\n" + "".join(f"{x}\n" for x in lines))

    def backlog_now(self):
        return self.read(os.path.join(self.s.factory, "BACKLOG.md")).splitlines()[2:]

    def writes(self, rid, ttype="Bug", risk="standard", questions=0, name="fix-it", report="", edit=("", "")):
        """The ticket agent's answer for rid: it writes the file, then reports."""
        src = os.path.join(self.stub_dir, rid + ".md")
        text = ticket_text(rid, ttype=ttype, risk=risk, milestone="none")
        text = text.replace("A widget is needed.\n", "A widget is needed.\n\nDocs: `README.md`\n" * (ttype == "Bug") or
                            "A widget is needed.\n").replace(*edit)
        self.write(src, text)
        dst = os.path.join(self.s.project, "tickets", f"{rid}-{name}.md")
        self.reply(f"ticket {rid}", {"run": f"cp {shlex.quote(src)} {shlex.quote(dst)}",
                                     "report": report + "\n## Verdict\nverdict: WRITTEN\nticket: t\n"
                                                        f"risk: {risk}\nquestions: {questions}\n"})

    def test_an_item_becomes_a_checked_ticket_and_nothing_is_built(self):
        keep = "- (milestone) later"
        self.backlog(keep, self.BUG, "  more about it")
        self.writes("ENG-001")
        p = self.run_driver("--tickets")
        self.assertEqual((p.returncode, self.field("headline")), (0, "ENG-001 ready"), self.out + self.err)
        row = self.get("ENG-001")
        self.assertEqual([row[k] for k in ("title", "milestone", "criteria", "risk", "status", "ticket", "component")],
                         ["Add widget", "none", "none", "standard", "ready", "tickets/ENG-001-fix-it.md", "scripts"])
        self.assertEqual(self.backlog_now(), [keep])
        self.assertEqual([c["agent"] for c in self.calls()], ["ticket", "spec-gate"])
        prompt = self.calls("ticket")[0]["prompt"]
        self.assertIn(self.BUG + "\n  more about it", prompt)
        self.assertIn("Type: Bug. Milestone: none.", prompt)
        self.assertTrue(self.state_clean())

    def test_the_ticket_agent_reads_an_issue_only_through_the_trust_gate(self):
        self.backlog(self.BUG)
        self.writes("ENG-001")
        self.run_driver("--tickets")
        lines = self.calls("ticket")[0]["prompt"].splitlines()
        gate = f"`python3 {PLUGIN_ROOT}/scripts/trust.py issue {self.s.factory} <n>`"
        named = [line for line in lines if gate in line]
        self.assertEqual(len(named), 1, lines)
        self.assertIn("exits 3", named[0])
        self.assertFalse([line for line in lines if "gh api" in line or "gh issue" in line])

    def test_without_the_flag_the_same_pass_builds_it(self):
        self.backlog(self.BUG)
        self.writes("ENG-001")
        self.run_driver()
        self.assertEqual([c["agent"] for c in self.calls()], ["ticket", "spec-gate", "implementer"])

    def test_the_flag_leaves_a_ready_task_alone(self):
        self.row(status="ready")
        p = self.run_driver("--tickets")
        self.assertEqual((p.returncode, self.calls(), self.field("changed")), (0, [], "no"))

    def test_items_run_in_order_with_new_ids_and_dependencies(self):
        self.row("ENG-7", status="integrated")
        self.write(os.path.join(self.s.project, "reports", "ENG-9-ticket-1.md"), "an old report\n")
        self.backlog("- (docs) README.md is wrong", self.BUG, "- (standalone chore) tidy")
        shared = ("the widget module (new)", "`src/w.py` (new)")
        self.writes("ENG-010", edit=shared)
        self.writes("ENG-011", ttype="Chore", edit=shared)
        self.writes("ENG-012", ttype="Docs", risk="low")
        self.run_driver("--tickets")
        calls = self.calls("ticket")
        self.assertEqual([c["id"] for c in calls], ["ENG-010", "ENG-011", "ENG-012"], self.err)
        self.assertIn("Type: Docs", calls[2]["prompt"])
        self.assertIn("tickets/ENG-010-fix-it.md", calls[1]["prompt"])
        self.assertEqual(self.get("ENG-011")["dependsOn"], "ENG-010")
        self.assertEqual(self.get("ENG-011")["status"], "spec_ready", "it waits for ENG-010")
        self.assertEqual(self.backlog_now(), [])

    def test_open_questions_go_to_the_manager_unchecked(self):
        self.backlog(self.BUG)
        self.writes("ENG-001", questions=2, edit=("## Open questions\n\nnone", "## Open questions\n\n- owner: A or B?"))
        p = self.run_driver("--tickets")
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertRegex(self.handoff()[0], r"^h1 ENG-001 return ticket \S+ WRITTEN 2 open questions$")
        self.assertEqual((self.get("ENG-001")["status"], self.calls("spec-gate")), ("draft", []))

    def test_needs_design_untags_the_item(self):
        self.backlog(self.BUG)
        self.reply("ticket", {"run": f"touch {shlex.quote(self.s.project)}/tickets/ENG-001-half.md",
                              "report": "# T\n\n## Verdict\nverdict: NEEDS_DESIGN\n"})
        p = self.run_driver("--tickets")
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), "Bug item needs a design: reports/ENG-001-ticket-1.md")
        self.assertEqual(self.backlog_now(), [self.BUG.replace(" (standalone bug)", "")])
        self.assertEqual((os.listdir(os.path.join(self.s.project, "tickets")), self.handoff()), ([], []))
        self.assertTrue(self.state_clean())

    def test_a_failed_or_limited_agent_leaves_the_item(self):
        self.backlog(self.BUG)
        for name, answer, handed in (("limit", {"result": LIMIT_TEXT, "is_error": True}, 0), ("no report", {"report": None}, 1)):
            with self.subTest(name):
                self.reply("ticket", answer)
                self.run_driver("--tickets")
                self.assertEqual(self.backlog_now(), [self.BUG])
                self.assertEqual(len(self.handoff()), handed)
                self.assertNotIn("ENG-001", self.read(os.path.join(self.s.project, "TASK-GRAPH.md")))

    def test_a_bug_reports_docs_proposal_becomes_an_item_unless_filed(self):
        self.backlog(self.BUG, "- (milestone) docs/known.md `old` is thin")
        self.writes("ENG-001", report="## Proposed docs item\n\nDescribe\n`fresh` of scripts/a.py\n\n"
                                      "## Proposed docs item\n\nExtend docs/known.md `old`\n\n"
                                      "## Out-of-scope findings\n\n- `a.py` drops x\n")
        self.run_driver("--tickets")
        self.assertIn("finding: ENG-001 `a.py` drops x\n", self.err)
        self.assertEqual(self.backlog_now(), ["- (docs) Describe `fresh` of scripts/a.py Source: ENG-001.",
                                              "- (milestone) docs/known.md `old` is thin"])

    def test_dry_run_names_the_ids_and_writes_nothing(self):
        self.backlog(self.BUG, "- (docs) y")
        p = self.run_driver("--tickets", "--dry-run")
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(re.findall(r"(?m)^plan: .*$", self.out),
                         ["plan: ticket ticket ENG-001 (sonnet)", "plan: ticket ticket ENG-002 (sonnet)"])
        self.assertEqual(self.calls(), [])


class MilestoneTest(RunPassCase):
    """--milestone: an approved design becomes a plan, and an approved plan becomes checked tickets."""
    PLAN = ("## Outlines\n\n| key | title | criteria | dependsOn | risk | notes |\n|---|---|---|---|---|---|\n"
            "| A | Base | M2.1 | none | standard |  |\n| B | Side | M2.1 | none | standard |  |\n"
            "| C | Top | M2.2 | A, B | standard |  |\n")
    KEEP = "- (milestone) keep"

    def setUp(self):
        super().setUp()
        self.reply("spec-gate", READY)
        self.put("MILESTONES.md", "# T\n\n## M2: Goal\n\n| id | criterion | kind | covered by | status |\n|---|---|---|---|---|\n"
                                  "| M2.1 | a | code |  | open |\n| M2.2 | b | code |  | open |\n")
        self.put("design/M2.md", "# Design\n")
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), f"# Backlog\n\n{self.KEEP}\n- (milestone) take me\n- untagged\n")
        keys = self.s.run("scripts/brief.py", "check", self.s.project, "M2").stdout
        row = {text: key for key, text in re.findall(r"(B-\w{6}) [^:]*: (.*)", keys)}
        self.put("design/M2-backlog.md", "| item | decision | where or why | text |\n|---|---|---|---|\n"
                 f"| {row[self.KEEP[2:]]} | later | no | x |\n| {row['(milestone) take me']} | take | M2.1 | x |\n"
                 f"| {row['untagged']} | drop | no | x |\n")
        self.at("3 tickets")
        self.put("plans/M2-20270101.md", self.PLAN)

    def put(self, name, text):
        self.write(os.path.join(self.s.project, name), text)

    def at(self, step):
        self.put("design-ahead.json", json.dumps({"id": "M2", "step": step}))

    def see(self, name):
        return self.read(os.path.join(self.s.project, name))

    def writes(self, rid, edit=("", ""), deps="none"):
        src = os.path.join(self.stub_dir, f"{rid}.md")
        text = ticket_text(rid, milestone="M2").replace("**Depends on**: none", f"**Depends on**: {deps}")
        self.write(src, text.replace(*edit))
        dst = os.path.join(self.s.project, "tickets", f"{rid}-it.md")
        return {"run": f"cp {shlex.quote(src)} {shlex.quote(dst)}",
                "report": "\n## Verdict\nverdict: WRITTEN\nticket: t\nrisk: standard\nquestions: 0\n"}

    def go(self, code=0):
        p = self.run_driver("--milestone", "M2")
        self.assertEqual(p.returncode, code, self.out + self.err)
        self.assertTrue(self.state_clean())
        self.assertEqual(self.handoff(), [])

    def write_all(self):
        self.reply("ticket ENG-001", self.writes("ENG-001"))
        self.reply("ticket ENG-002", self.writes("ENG-002"))
        self.reply("ticket ENG-003", self.writes("ENG-003", deps="ENG-001, ENG-002"))

    def test_the_planner_writes_the_plan_and_nothing_else_runs(self):
        self.at("2 plan")
        os.remove(os.path.join(self.s.project, "plans", "M2-20270101.md"))
        src = os.path.join(self.stub_dir, "plan.md")
        self.write(src, self.PLAN)
        self.reply("planner", {"run": "true", "report": None},
                   {"run": f"cp {shlex.quote(src)} {shlex.quote(self.s.project)}/plans/M2-$(date +%Y%m%d).md", "report": None})
        self.go()
        self.assertEqual(self.field("headline"), "M2 planned (3 tickets)")
        calls = self.calls()
        self.assertEqual([c["agent"] for c in calls], ["planner", "planner"], "the first wrote no plan")
        self.assertIn("(milestone) take me", calls[0]["prompt"])
        self.assertNotIn("(milestone) keep", calls[0]["prompt"])
        self.go(10)
        self.assertIn("the plan waits for the owner's approval", self.field("reason"))

    def test_a_plan_becomes_tickets_in_order_and_the_record_goes(self):
        self.write_all()
        self.go()
        calls = self.calls("ticket")
        self.assertEqual((sorted(c["id"] for c in calls[:2]), calls[2]["id"]), (["ENG-001", "ENG-002"], "ENG-003"))
        self.assertIn("The tickets it depends on: ENG-001, ENG-002\n", calls[2]["prompt"])
        self.assertIn("tickets/ENG-002-it.md", calls[2]["prompt"])
        row = self.get("ENG-003")
        self.assertEqual([row[k] for k in ("milestone", "criteria", "dependsOn", "status")],
                         ["M2", "M2.2", "ENG-001,ENG-002", "spec_ready"])
        self.assertEqual(self.get("ENG-001")["status"], "ready")
        self.assertIn("| M2.1 | a | code | ENG-001, ENG-002 | open |", self.see("MILESTONES.md"))
        self.assertEqual(self.read(os.path.join(self.s.factory, "BACKLOG.md")), f"# Backlog\n\n{self.KEEP}\n")
        self.assertFalse(os.path.exists(os.path.join(self.s.project, "design-ahead.json")))
        self.assertEqual(self.calls("implementer"), [])

    def test_an_outline_with_a_decision_to_make_is_tried_again_later(self):
        self.write_all()
        self.reply("ticket ENG-002", {"run": f"touch {shlex.quote(self.s.project)}/tickets/ENG-002-half.md",
                                      "report": "\n## Verdict\nverdict: NEEDS_DESIGN\n"})
        self.go(10)
        self.assertEqual(self.field("reason"), "outline B has no ticket: its author found a decision to make: "
                         "reports/ENG-002-ticket-1.md; outline C waits for the outlines it depends on")
        self.assertEqual(os.listdir(os.path.join(self.s.project, "tickets")), ["ENG-001-it.md"])
        self.assertIn("take me", self.read(os.path.join(self.s.factory, "BACKLOG.md")))
        self.assertEqual(json.loads(self.see("design-ahead.json"))["step"], "3 tickets")
        self.reply("ticket ENG-003", self.writes("ENG-003"))
        self.reply("ticket ENG-004", self.writes("ENG-004", deps="ENG-001, ENG-003"))
        self.go()
        self.assertEqual([c["id"] for c in self.calls("ticket")], ["ENG-001", "ENG-002", "ENG-003", "ENG-004"])
        self.assertEqual(self.get("ENG-004")["criteria"], "M2.2")

    def test_an_outline_whose_author_fails_twice_leaves_nothing_behind(self):
        self.write_all()
        self.reply("ticket ENG-002", {"run": f"touch {shlex.quote(self.s.project)}/tickets/ENG-002-half.md", "report": None})
        self.go(10)
        self.assertIn("outline B has no ticket: no report", self.field("reason"))
        self.assertEqual(os.listdir(os.path.join(self.s.project, "tickets")), ["ENG-001-it.md"])
        self.write_all()
        self.go()
        self.assertEqual(self.get("ENG-003")["status"], "spec_ready")

    def test_a_usage_limit_leaves_the_rest_for_the_next_run(self):
        self.write_all()
        self.reply("ticket ENG-002", {"result": LIMIT_TEXT, "is_error": True})
        self.go(1)
        self.assertEqual(self.field("reason"), "usage-limit")

    def test_open_questions_wait_for_answers_and_are_then_written_in(self):
        self.write_all()
        ask = ("## Open questions\n\nnone", "## Open questions\n\n- owner: A or B?")
        self.reply("ticket ENG-001", self.writes("ENG-001", edit=ask))
        self.go(10)
        self.assertEqual(self.field("reason"), "ENG-001 has open questions")
        self.assertEqual((self.get("ENG-001")["status"], self.calls("spec-gate", "ENG-001")), ("draft", []))
        self.put("design/M2-answers.md", "## ENG-001\n\nB.\n")
        self.reply("ticket ENG-001", self.writes("ENG-001"), self.writes("ENG-001"))
        self.go()
        self.assertIn("section `## ENG-001` only", self.calls("ticket")[-1]["prompt"])
        self.assertEqual(self.get("ENG-001")["status"], "ready")
        self.assertIn("## ENG-001 (applied)", self.see("design/M2-answers.md"))
        self.assertFalse(os.path.exists(os.path.join(self.s.project, "design-ahead.json")))

    def test_an_owner_gap_becomes_an_open_question(self):
        self.write_all()
        self.table["spec-gate ENG-001"] = [{"report": needs_spec("pick one [owner]")}]
        ask = ("## Open questions\n\nnone", "## Open questions\n\n- owner: A or B?")
        first = self.writes("ENG-001")
        self.write(os.path.join(self.stub_dir, "asks.md"), ticket_text("ENG-001", milestone="M2").replace(*ask))
        again = {**first, "run": first["run"].replace("stub/ENG-001.md", "stub/asks.md")}
        self.reply("ticket ENG-001", first, again)
        self.go(10)
        self.assertEqual(self.field("reason"), "ENG-001 has open questions")
        self.assertEqual(self.get("ENG-001")["status"], "needs_spec")

    def test_the_milestone_stays_open_until_each_ticket_passes(self):
        self.write_all()
        self.table["spec-gate ENG-001"] = [{"report": needs_spec("x [mechanical]")}, {"report": needs_spec("A or B? [owner]")}]
        self.reply("ticket ENG-001", self.writes("ENG-001"), self.writes("ENG-001"), self.writes("ENG-001"))
        self.go(10)
        self.assertIn("gap: ENG-001 A or B? [owner]\n", self.out)
        self.assertEqual(json.loads(self.see("design-ahead.json"))["step"], "3 tickets")
        self.put("design/M2-answers.md", "## ENG-001\n\nB.\n")
        self.table["spec-gate ENG-001"] = [{"report": READY}]
        before = len(self.calls())
        self.go()
        self.assertEqual([(c["agent"], c["id"]) for c in self.calls()[before:]], [("ticket", "ENG-001"), ("spec-gate", "ENG-001")])
        self.assertIn("section `## ENG-001` only", self.calls("ticket")[-1]["prompt"])
        self.assertEqual(self.get("ENG-001")["status"], "ready")
        self.assertFalse(os.path.exists(os.path.join(self.s.project, "design-ahead.json")))

    def test_planning_waits_for_the_milestone_before(self):
        self.at("2 plan")
        os.remove(os.path.join(self.s.project, "plans", "M2-20270101.md"))
        self.row("ENG-7", status="ready")
        self.go(10)
        self.assertIn("still open: ENG-7 (ready)", self.field("reason"))
        self.at("1 design")
        self.go(10)
        self.assertIn("no approved design", self.field("reason"))
        self.assertEqual(self.calls(), [])

    def test_it_goes_alone(self):
        for args in (("--tickets",), ("--dry-run",)):
            self.assertEqual(self.run_driver("--milestone", "M2", *args).returncode, 2)


class MergesTest(RunPassCase):
    """ENG-6 is in review as PR #12, which the owner merged."""

    def setUp(self):
        super().setUp()
        self.old = self.s.git("rev-parse", "origin/main")
        self.prs = {}
        self.pr(12, state="MERGED")
        self.row("ENG-6", status="in_review", pr="12")
        self.checkpoint({"openPRs": {"12": {"headSha": "f" * 40}}})
        self.move_base()

    def pr(self, n, base="main", **kw):
        self.prs[n] = dict(ghstub.rest_pr(number=n, **kw), base={"ref": base}, head={"ref": f"b{n}", "sha": "f" * 40})
        self.serve()

    def serve(self, listing=True):
        arms = "".join(f"  */pulls/{n}) echo {shlex.quote(json.dumps(p))} ;;\n" for n, p in self.prs.items())
        arms += f"  *'pulls?'*) echo {shlex.quote(json.dumps(list(self.prs.values())))} ;;\n" if listing else ""
        stub = os.path.join(self.s.root, "bin", "gh")
        self.write(stub, f'#!/usr/bin/env bash\ncase "$*" in\n{arms}  *) exit 1 ;;\nesac\n')
        os.chmod(stub, 0o755)

    def leave(self, *lines):
        self.write(os.path.join(self.s.project, "reports", "driver-handoff.md"), "\n".join(lines) + "\n")

    def saved(self):
        return json.loads(self.read(os.path.join(self.s.project, "checkpoint.json")))

    def log(self):
        return self.read(os.path.join(self.s.project, "reports", self.run_logs()[-1]))

    def assert_left_to_the_manager(self, *also):
        self.assertEqual(self.run_driver().returncode, 10, self.out + self.err)
        for text in ("PR #12 not an open draft", BASE_MOVED, *also):
            self.assertIn(text, self.field("reason"))
        self.assertEqual(self.get("ENG-6")["status"], "in_review")
        self.assertEqual(self.saved()["lastBaseSha"], self.old)
        self.assertIn("12", self.saved()["openPRs"])

    def test_a_merge_is_recorded_and_needs_no_manager(self):
        self.leave("h4 ENG-6 auto-merge - - - #12")
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(self.field("headline"), "ENG-6 integrated")
        self.assertEqual(self.field("changed"), "yes")
        self.assertEqual(self.saved()["openPRs"], {})
        self.assertEqual(self.saved()["lastBaseSha"], self.s.git("rev-parse", "origin/main"))
        self.assertNotIn("ENG-6", self.read(os.path.join(self.s.project, "TASK-GRAPH.md")))
        self.assertIn("ENG-6", self.read(os.path.join(self.s.project, "ARCHIVE.md")))
        self.assertEqual(self.handoff(), ["h1 ENG-6 merged - - - #12"], "the auto-merge line is dropped")
        self.assertIn(" reconcile: integrated ENG-6 #12 ", self.log())
        self.assertTrue(self.state_clean())
        logs = self.run_logs()
        p = self.run_driver()
        self.assertEqual((p.returncode, self.field("changed")), (0, "no"), self.out + self.err)
        self.assertEqual(self.run_logs(), logs, "a merged line alone does not block or repeat")

    def test_a_task_that_waited_on_the_merge_runs_in_the_same_pass(self):
        self.row("ENG-8", status="spec_ready", dependsOn="ENG-6")
        self.reply("implementer", BLOCKED)
        self.run_driver()
        self.assertEqual(len(self.calls("implementer", "ENG-8")), 1)
        self.assertEqual(self.get("ENG-6")["status"], "integrated", "a live row still needs it")
        self.assertEqual(self.field("reason"), "handoff: 1 items")
        self.assertEqual([line.split()[2] for line in self.handoff()], ["merged", "return"])

    def test_a_merge_that_is_not_routine_is_left_to_the_manager(self):
        path = os.path.join(self.s.project, self.get("ENG-6")["ticket"])
        text = self.read(path)
        self.write(path, text.replace("- **On merge**: none", "- **On merge**: REPO.md commands.unit: npm test"))
        with self.subTest("On merge names an edit"):
            self.assert_left_to_the_manager()
        self.write(path, text)
        self.pr(12, state="MERGED", base="b11")
        with self.subTest("merged into another branch"):
            self.assert_left_to_the_manager()
        self.pr(12, state="MERGED")
        self.pr(13)
        self.row("ENG-8", status="in_review", pr="13", dependsOn="ENG-6")
        with self.subTest("a PR is stacked on it"):
            self.assert_left_to_the_manager()

    def test_a_merged_pr_with_no_row_leaves_every_merge(self):
        self.pr(14, state="MERGED")
        self.checkpoint({"openPRs": {"12": {}, "14": {}}, "lastBaseSha": self.old})
        self.assert_left_to_the_manager("PR #14 not an open draft")

    def test_a_live_row_whose_pr_is_not_in_open_prs(self):
        self.checkpoint({"lastBaseSha": self.old})
        self.assertEqual(self.run_driver().returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), BASE_MOVED)
        self.assertEqual(self.get("ENG-6")["status"], "in_review")

    def test_another_open_pr_keeps_the_old_base(self):
        self.pr(13)
        self.row("ENG-8", status="in_review", pr="13")
        self.checkpoint({"openPRs": {"12": {}, "13": {}}, "lastBaseSha": self.old})
        self.leave("h2 ENG-6 auto-merge - - - #12", "h5 ENG-8 auto-merge - - - #13")
        self.assertEqual(self.run_driver().returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), f"handoff: 1 items; {BASE_MOVED}")
        self.assertEqual(self.field("headline"), "ENG-6 integrated")
        self.assertEqual(self.saved()["lastBaseSha"], self.old)
        self.assertEqual(list(self.saved()["openPRs"]), ["13"])
        self.assertEqual(self.handoff(), ["h5 ENG-8 auto-merge - - - #13", "h6 ENG-6 merged - - - #12"])
        self.assertTrue(self.state_clean())

    def test_a_merge_with_the_base_already_recorded(self):
        self.checkpoint({"openPRs": {"12": {}}})
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual(self.saved()["openPRs"], {})

    def test_moved_base_with_no_open_pr(self):
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-6",
                   "status=superseded", check=True)
        self.pr(12, state="CLOSED")
        self.checkpoint({"lastBaseSha": self.old})
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual(self.saved()["lastBaseSha"], self.s.git("rev-parse", "origin/main"))
        self.assertEqual(self.handoff(), [])

    def test_failed_reconcile_is_an_issue_and_waits(self):
        self.serve(listing=False)
        self.assert_left_to_the_manager()
        self.assertIn("issue: reconcile.py exit 1: ", self.log())

    def test_dry_run_records_nothing(self):
        self.leave("h4 ENG-6 auto-merge - - - #12")
        p = self.run_driver("--dry-run")
        self.assertEqual((p.returncode, self.field("reason")), (0, None), "the closed PR's line needs no manager")
        self.assertIn("plan: record merge #12 ENG-6\n", self.out)
        self.assertEqual(self.get("ENG-6")["status"], "in_review")
        self.assertTrue(self.state_clean())

    def test_other_handoff_lines_still_refuse(self):
        for line in ("h1 ENG-6 ci babysitter - 1 #12", "h1 ENG-6 merged - - - 12"):
            with self.subTest(line):
                self.leave("h7 ENG-6 merged - - - #12", line)
                self.assertEqual(self.run_driver().returncode, 10, self.out + self.err)
                self.assertEqual(self.field("reason"), "handoff file exists")
                self.assertEqual(self.get("ENG-6")["status"], "in_review")


class EmptyTest(RunPassCase):
    def test_drained(self):
        self.commit_state()
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.err)
        self.assertEqual(self.field("headline"), "drained")
        self.assertEqual(self.field("changed"), "no")
        self.assertEqual(self.field("cost"), "0")
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)
        self.assertEqual(self.run_logs(), [])

    def test_usage(self):
        for args in ([], ["--max-parallel", "0"], ["--bogus"], ["--permission-mode"],
                     ["--permission-mode", "bypassPermissions"]):
            with self.subTest(args=args):
                p = subprocess.run([sys.executable, SCRIPT, *args] + ([self.s.project] if args else []),
                                   capture_output=True, text=True, env=self.s.env)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, "")


class SpecStageTest(RunPassCase):
    def test_ready_standard_row(self):
        self.row(status="draft")
        self.reply("spec-gate", READY)
        self.run_driver()
        self.assertSet("ENG-7", "ready")
        self.assertEqual(self.get()["status"], "in_progress", "the same pass goes on to the implementer")

    def test_low_row_is_linted(self):
        self.row(status="draft", risk="low")
        self.run_driver()
        self.assertEqual(self.calls("spec-gate"), [])
        self.assertSet("ENG-7", "ready")
        self.assertIn("spec check ENG-7: lint clean (low)", self.err)

    def test_ready_with_open_dependency_stays_spec_ready(self):
        self.s.add_row(id="ENG-1", title="t", milestone="M1", status="in_review")
        self.row(status="draft", dependsOn="ENG-1")
        self.reply("spec-gate", READY)
        self.run_driver()
        self.assertEqual(self.get()["status"], "spec_ready")

    def test_findings_are_logged_and_do_not_hold_the_ticket(self):
        self.row(status="draft")
        self.reply("spec-gate", "# r\n\n## Out-of-scope findings\n\n- `a.py` drops x\n  when y\n- z\n\n" + READY.split("\n\n", 1)[1])
        self.run_driver("--tickets")
        self.assertEqual(self.get()["status"], "ready", self.out + self.err)
        self.assertEqual(re.findall(r"finding: .*", self.err), ["finding: ENG-7 `a.py` drops x when y", "finding: ENG-7 z"])

    def test_mechanical_gaps_respec_on_sonnet(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("name the flag [mechanical]"))
        self.reply("ticket", WRITTEN.format(risk="standard"))
        self.run_driver("--tickets")
        self.assertEqual(self.calls("ticket")[0]["model"], "sonnet")
        self.assertIn(self.calls("spec-gate")[0]["report"], self.calls("ticket")[0]["prompt"])

    def test_a_rewritten_ticket_is_checked_again_and_goes_on(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("name the flag [mechanical]"), READY)
        self.reply("ticket", WRITTEN.format(risk="standard"))
        self.reply("implementer", {"report": NEEDS_REVIEW, "commit": True})
        self.reply("review", {"report": "# r\n\n## Verdict\nverdict: BLOCKER\n"})
        self.run_driver()
        self.assertEqual([c["agent"] for c in self.calls()][:4], ["spec-gate", "ticket", "spec-gate", "implementer"])
        self.assertNotIn("gap: ", self.out)

    def test_a_second_failed_check_stops_and_the_next_run_rewrites_first(self):
        self.row(status="draft")
        self.row("ENG-8", status="draft")
        self.reply("spec-gate ENG-7", needs_spec("name the flag [mechanical]"), needs_spec("which\n  order?", "no test"))
        self.reply("spec-gate ENG-8", READY)
        self.reply("ticket", WRITTEN.format(risk="standard"))
        p = self.run_driver("--tickets")
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual([c["agent"] for c in self.calls() if c["id"] == "ENG-7"], ["spec-gate", "ticket", "spec-gate"])
        self.assertEqual(re.findall("(?m)^gap: .*", self.out), ["gap: ENG-7 which order?", "gap: ENG-7 no test"])
        self.assertEqual(self.field("reason"), "ENG-7 failed its check again after a rewrite: reports/ENG-7-spec-gate-3.md")
        self.assertEqual((self.handoff(), self.get()["status"], self.get("ENG-8")["status"]), ([], "needs_spec", "ready"))

        self.run_driver("--dry-run", "--tickets")
        self.assertRegex(self.out, r"(?m)^plan: spec ticket ENG-7 \(sonnet\)$")
        self.assertEqual(self.run_driver("--tickets", env={"CODE_FACTORY_DRIVE_PASS": "1"}).returncode, 10)
        self.assertEqual(self.field("reason"), "row ENG-7 needs_spec not re-specced")
        before = len(self.calls())
        self.reply("spec-gate ENG-7", READY)
        p = self.run_driver("--tickets")
        self.assertEqual(p.returncode, 0, self.out + self.err)
        again = self.calls()[before:]
        self.assertEqual([c["agent"] for c in again], ["ticket", "spec-gate"])
        self.assertIn("reports/ENG-7-spec-gate-3.md", again[0]["prompt"])
        self.assertEqual(self.get()["status"], "ready")

    def test_an_owner_gap_on_the_second_check_hands_off(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("x [mechanical]"), needs_spec("pick a default [owner]"))
        self.reply("ticket", WRITTEN.format(risk="standard"))
        self.assertEqual(self.run_driver("--tickets").returncode, 10)
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return spec-gate reports/ENG-7-spec-gate-3\.md NEEDS_SPEC owner gap$")
        os.remove(os.path.join(self.s.project, "reports", "driver-handoff.md"))
        self.assertEqual(self.run_driver("--tickets").returncode, 10)
        self.assertEqual(self.field("reason"), "row ENG-7 needs_spec not re-specced")

    def test_unmarked_gap_respec_model(self):
        respecced = "\n## Re-spec 1 - 2026-11-20\n\n- gaps fixed\n"
        cases = [("ENG-7", "standard", "", "sonnet"), ("ENG-8", "high", "", "opus"), ("ENG-9", "standard", respecced, "opus")]
        for rid, risk, tail, _ in cases:
            self.row(rid, status="draft", risk=risk, tail=tail)
            self.reply(f"ticket {rid}", WRITTEN.format(risk=risk))
        self.reply("spec-gate", needs_spec("name the flag [mechanical]", "which order?"))
        self.run_driver()
        self.assertEqual({c["id"]: c["model"] for c in self.calls("ticket")}, {c[0]: c[3] for c in cases})

    def test_owner_gap_hands_off(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("pick a default [owner]"))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertEqual(self.calls("ticket"), [])
        lines = self.handoff()
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^h1 ENG-7 return spec-gate reports/ENG-7-spec-gate-1\.md NEEDS_SPEC ")
        self.assertEqual(self.field("reason"), "handoff: 1 items")
        self.assertEqual(self.get()["status"], "draft")

    def test_respecced_started_work_goes_to_rework(self):
        tip = self.branch("eng-7-add-widget")
        self.row(status="needs_spec", branch="eng-7-add-widget", branchTip=tip,
                 tail="\n## Re-spec 1 - 2026-11-20\n\n- gaps fixed\n")
        self.write(os.path.join(self.s.project, "reports", "ENG-7-spec-gate-1.md"), "x\n")
        self.write(os.path.join(self.s.project, "reports", "ENG-7-ticket-2.md"), "x\n")
        self.reply("spec-gate", READY)
        self.reply("implementer", {"report": NEEDS_REVIEW, "commit": True})
        self.reply("review", APPROVE)
        self.reply("acceptance-test", PASS)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertIn("set ENG-7 rework", self.err)
        self.assertNotIn("set ENG-7 spec_ready", self.err)

    def test_spec_ready_promoted(self):
        self.s.add_row(id="ENG-1", title="t", milestone="M1", status="integrated")
        self.s.add_row(id="ENG-2", title="t", milestone="M1", status="in_review")
        self.row(status="spec_ready", dependsOn="ENG-1")
        self.row("ENG-9", status="spec_ready", dependsOn="ENG-2")
        self.run_driver()
        self.assertIn("set ENG-7 ready", self.err)
        self.assertEqual(self.get("ENG-9")["status"], "spec_ready")

    def test_risk_drift_hands_off(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("x [mechanical]"))
        self.reply("ticket", WRITTEN.format(risk="high"))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return ticket \S+ WRITTEN risk standard -> high$")
        row = self.get()
        self.assertEqual((row["status"], row["risk"]), ("needs_spec", "standard"))


class ImplementerStageTest(RunPassCase):
    def test_ready_row_builds(self):
        self.row(status="ready")
        self.reply("implementer", {"report": NEEDS_REVIEW, "commit": True})
        self.reply("review", {"report": "# r\n\n## Verdict\nverdict: BLOCKER\n"})
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        call = self.calls("implementer")[0]
        self.assertEqual(call["status"], "in_progress")
        self.assertEqual(call["model"], "sonnet")
        d = os.path.join(self.s.factory, "worktrees", "eng-7-add-widget")
        self.assertEqual(call["cwd"], d)
        row = self.get()
        self.assertEqual(row["branch"], "eng-7-add-widget")
        self.assertEqual(row["branchTip"], self.s.git("rev-parse", "HEAD", cwd=d))
        self.assertEqual(row["status"], "needs_review")
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return review \S+ BLOCKER ")

    def test_bad_tip_and_other_words(self):
        cases = [("needs_review", NEEDS_REVIEW.replace("{tip}", "0" * 40)),
                 ("bounced", "# x\n\n## Verdict\nverdict: bounced\nreason: too big\n"),
                 ("blocked", "# x\n\n## Verdict\nverdict: blocked\nreason: no\n"),
                 ("needs_spec", "# x\n\n## Verdict\nverdict: needs_spec\nreason: vague\n")]
        for i, (word, rep) in enumerate(cases):
            rid = f"ENG-{10 + i}"
            self.row(rid, status="ready")
            self.reply(f"implementer {rid}", rep)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        lines = self.handoff()
        for i, (word, _) in enumerate(cases):
            rid = f"ENG-{10 + i}"
            self.assertEqual(self.get(rid)["status"], "in_progress")
            self.assertTrue(any(re.match(rf"^h\d+ {rid} return implementer \S+ {word} ", ln) for ln in lines))

    def test_models(self):
        self.row("ENG-1", status="ready", risk="high")
        self.row("ENG-2", status="ready", risk="standard")
        tip = self.branch("eng-3-add-widget")
        self.row("ENG-3", status="rework", risk="standard", branch="eng-3-add-widget", branchTip=tip,
                 reworkCount="1",
                 tail="\n## Rework 1 - 2026-11-20 (review)\n\n### Required fixes\n- [ ] a.py:1 - fix\n")
        self.reply("implementer", "# x\n\n## Verdict\nverdict: blocked\nreason: no\n")
        self.run_driver("--dry-run")
        self.assertRegex(self.out, r"(?m)^plan: implementer .*ENG-3 \(sonnet\)")
        self.run_driver()
        got = {c["id"]: c["model"] for c in self.calls("implementer")}
        self.assertEqual(got, {"ENG-1": "opus", "ENG-2": "sonnet", "ENG-3": "sonnet"})

    def test_rework_model_after_the_first_review_fixes(self):
        def section(n, tag):
            return f"\n## Rework {n} - 2026-11-20 ({tag})\n\n### Required fixes\n- [ ] a.py:1 - fix\n"
        first = section(1, "review")
        cases = [("standard", first, "sonnet"), ("high", first, "opus"),
                 ("standard", section(1, "suite"), "opus"),
                 ("standard", first + section(2, "review"), "opus"),
                 ("standard", section(1, "suite") + section(2, "review"), "opus"),
                 ("standard", section(1, "review, text") + section(2, "review"), "sonnet"),
                 ("standard", section(1, "rebase") + section(2, "review"), "sonnet"),
                 ("standard", first + "\n## Re-spec 1 - 2026-11-21\n\n- x\n", "opus")]
        for i, (risk, tail, _) in enumerate(cases, 1):
            tip = self.branch(f"eng-{i}-add-widget")
            self.row(f"ENG-{i}", status="rework", risk=risk, branch=f"eng-{i}-add-widget", branchTip=tip,
                     reworkCount="1", tail=tail)
        self.reply("implementer", "# x\n\n## Verdict\nverdict: blocked\nreason: no\n")
        self.run_driver()
        got = {c["id"]: c["model"] for c in self.calls("implementer")}
        self.assertEqual(got, {f"ENG-{i}": want for i, (_, _, want) in enumerate(cases, 1)}, self.err)

    def test_models_override(self):
        self.repo_md(models="models: {implementer: haiku}")
        self.row("ENG-1", status="ready", risk="high")
        self.row("ENG-2", status="ready", risk="standard")
        self.reply("implementer", "# x\n\n## Verdict\nverdict: blocked\nreason: no\n")
        self.run_driver()
        self.assertEqual({c["model"] for c in self.calls("implementer")}, {"haiku"})
        self.assertIn("REPO.md models", self.err)

    def test_rework_with_pr_and_open_dependency(self):
        tip = self.branch("eng-7-add-widget")
        self.row("ENG-7", status="rework", branch="eng-7-add-widget", branchTip=tip, pr="31",
                 tail="\n## Rework 1 - 2026-11-20 (review)\n\n### Required fixes\n- [ ] a.py:1 - fix\n")
        self.s.add_row(id="ENG-1", title="t", milestone="M1", status="in_review")
        self.row("ENG-8", status="ready", dependsOn="ENG-1")
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertEqual(self.calls(), [])
        lines = self.handoff()
        self.assertIn("h1 ENG-7 state - - - rework on open PR", lines)
        self.assertTrue(any(ln.startswith("h2 ENG-8 state ") for ln in lines))

    def test_chore_budget(self):
        self.row("ENG-7", status="ready", ttype="Chore", milestone="none")
        self.s.add_row(id="ENG-1", title="t", milestone="none", status="in_review", pr="1")
        self.s.add_row(id="ENG-2", title="t", milestone="none", status="awaiting_merge", pr="2")
        p = self.run_driver()
        self.assertEqual(self.calls(), [])
        self.assertEqual(p.returncode, 0, self.err)
        self.assertIn("chore-budget: ENG-7 waits (2 PRs on the owner)", self.err)


class ReviewStageTest(RunPassCase):
    def test_approve_then_pass(self):
        self.built_row()
        self.reply("review", APPROVE)
        self.reply("acceptance-test", PASS)
        p = self.run_driver()
        self.assertEqual(self.get()["status"], "tested")
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.handoff(), ["h1 ENG-7 return suite reports/batch-ENG-7-ENG-7-suite-1.md BLOCKER "
                                          "suite BLOCKER"])
        self.assertEqual(self.calls("review")[0]["model"], "opus")
        self.assertIn("Risk: standard", self.calls("review")[0]["prompt"])

    def test_skips(self):
        self.built_row("ENG-1", risk="low")
        self.built_row("ENG-2", ttype="Chore", milestone="none")
        self.reply("review", APPROVE)
        self.run_driver()
        self.assertEqual(self.calls("acceptance-test"), [])
        self.assertIn("acceptance-test ENG-1: skipped (low)", self.err)
        self.assertIn("acceptance-test ENG-2: skipped (chore)", self.err)
        self.assertEqual(self.calls("review", "ENG-1")[0]["model"], "sonnet")
        for rid in ("ENG-1", "ENG-2"):
            self.assertEqual(self.get(rid)["status"], "tested")

    def reviewed_with(self, rid, path, **kw):
        br = f"eng-{rid.split('-')[1]}-add-widget"
        self.s.run("scripts/checkout.py", "task", self.s.project, br, "origin/main", check=True)
        tip = self.s.commit(os.path.join(self.s.factory, "worktrees", br), path, "x\n", "change " + path)
        self.row(rid, status="reviewed", branch=br, branchTip=tip, **kw)

    def test_skip_list_reasons(self):
        self.reviewed_with("ENG-1", "tests/acceptance/test_widget.py", risk="low")
        self.reviewed_with("ENG-2", "docs/widget.md")
        self.reviewed_with("ENG-3", "src/widget_test.go")
        self.reviewed_with("ENG-4", "src/widget.py", risk="low")
        self.reply("acceptance-test", PASS)
        self.run_driver()
        self.assertEqual([c["id"] for c in self.calls("acceptance-test")], ["ENG-1"])
        self.assertIn("acceptance-test ENG-2: skipped (docs-only)", self.err)
        self.assertIn("acceptance-test ENG-3: skipped (unit-tests-only)", self.err)
        self.assertIn("acceptance-test ENG-4: skipped (low)", self.err)
        for rid in ("ENG-1", "ENG-2", "ENG-3", "ENG-4"):
            self.assertEqual(self.get(rid)["status"], "tested")

    def test_no_harness_skips_a_high_risk_task(self):
        path = os.path.join(self.s.factory, "REPO.md")
        self.write(path, re.sub(r"(?m)^acceptanceHarness:.*$", 'acceptanceHarness: ""', self.read(path)))
        self.reviewed_with("ENG-1", "src/widget.py", risk="high")
        self.run_driver()
        self.assertEqual(self.calls("acceptance-test"), [])
        self.assertIn("acceptance-test ENG-1: skipped (no-harness)", self.err)
        self.assertEqual(self.get("ENG-1")["status"], "tested")

    def test_skip_check_error_logs_an_issue_and_launches(self):
        self.built_row(status="reviewed", risk="low")
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-7",
                   "branchTip=" + "0" * 40, check=True)
        self.reply("acceptance-test", PASS)
        self.run_driver()
        self.assertRegex(self.err, r"(?m) issue: acceptance-test ENG-7: skip check failed, launching: .*branchTip")
        self.assertEqual(len(self.calls("acceptance-test", "ENG-7")), 1)

    def test_reviewed_row_gets_acceptance_only(self):
        self.built_row(status="reviewed")
        self.reply("acceptance-test", PASS)
        self.run_driver()
        self.assertEqual(self.calls("review"), [])
        self.assertEqual(self.get()["status"], "tested")

    def test_tip_mismatches(self):
        self.built_row("ENG-1")
        self.built_row("ENG-2", status="reviewed")
        self.reply("review", APPROVE.replace("{branchTip}", "1" * 40))
        self.reply("acceptance-test", PASS.replace("{branchTip}", "2" * 40))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        lines = self.handoff()
        self.assertTrue(any(re.match(r"^h\d ENG-1 return review \S+ APPROVE ", ln) for ln in lines))
        self.assertTrue(any(re.match(r"^h\d ENG-2 return acceptance-test \S+ PASS ", ln) for ln in lines))
        self.assertEqual(self.get("ENG-1")["status"], "needs_review")
        self.assertEqual(self.get("ENG-2")["status"], "reviewed")

    def test_request_changes_writes_rework(self):
        tip = self.built_row()
        before = self.ticket_of()
        items = ["- [ ] a.py:1 - fix the cap", "  with detail", "- [ ] b.py:2 - add the test"]
        self.reply("review", request_changes(items))
        p = self.run_driver()
        after = self.ticket_of()
        self.assertTrue(after.startswith(before.rstrip("\n") + "\n\n## Rework 1 - "))
        section = after[len(before.rstrip("\n")) + 2:]
        lines = section.split("\n")
        self.assertRegex(lines[0], r"^## Rework 1 - \d{4}-\d\d-\d\d \(review\)$")
        self.assertEqual(lines[1], f"Source: reports/ENG-7-review-1.md; passed tips: none; bounced tip: {tip}")
        self.assertEqual(lines[2:4], ["", "### Required fixes"])
        self.assertEqual("\n".join(lines[4:]).rstrip("\n"), "\n".join(items))
        self.assertEqual(p.returncode, 0, self.out + self.err)
        row = self.get()
        self.assertEqual((row["status"], row["reworkCount"]), ("rework", "1"))
        self.assertEqual(self.field("headline"), "ENG-7 rework (review)")

    def test_text_only_does_not_bump(self):
        self.built_row(reworkCount="1")
        self.reply("review", request_changes(["- [ ] a.md:1 - say X (text)"], text_only="yes"))
        self.run_driver()
        self.assertRegex(self.ticket_of(), r"(?m)^## Rework 1 - \S+ \(review, text\)$")
        row = self.get()
        self.assertEqual((row["status"], row["reworkCount"]), ("rework", "1"))

    def test_criterion_edits(self):
        self.built_row(criteria=10)
        before = self.ticket_of().split("\n")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix", "  criterion: 2: corrected",
                                              "- [ ] b.py:1 - add", "  criterion: new: added"]))
        self.run_driver()
        after = self.ticket_of().split("\n")
        i2 = before.index("- [ ] criterion 2 holds")
        inv = before.index("- [ ] No INVARIANTS.md regressions")
        expect = list(before)
        expect[i2] = "- [ ] corrected (rework 1)"
        expect.insert(inv, "- [ ] added (rework 1)")
        self.assertTrue("\n".join(after).startswith("\n".join(expect).rstrip("\n") + "\n\n## Rework 1 - "))

    def test_criterion_past_list(self):
        self.built_row(criteria=10)
        before = self.ticket_of()
        self.reply("review", request_changes(["- [ ] a.py:1 - fix", "  criterion: 99: x"]))
        p = self.run_driver()
        self.assertEqual(self.ticket_of(), before)
        self.assertEqual(p.returncode, 10)
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 return review \S+ REQUEST_CHANGES ")
        self.assertEqual(self.get()["status"], "needs_review")

    def test_cap_and_threshold(self):
        self.built_row("ENG-1", reworkCount="3")
        self.built_row("ENG-2", reworkCount="1",
                       tail="\n## Rework 1 - 2026-11-20 (review)\n\n### Required fixes\n- [x] a.py:1 - fix\n")
        self.built_row("ENG-3", reworkCount="2")
        before = {rid: self.ticket_of(rid) for rid in ("ENG-1", "ENG-2")}
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        p = self.run_driver()
        row = self.get("ENG-3")
        self.assertEqual((row["status"], row["reworkCount"]), ("rework", "3"))
        self.assertEqual(p.returncode, 10)
        lines = self.handoff()
        self.assertEqual(len(lines), 2)
        for rid in ("ENG-1", "ENG-2"):
            self.assertEqual(self.ticket_of(rid), before[rid])
            self.assertEqual(self.get(rid)["status"], "needs_review")

    def rework_loop_row(self):
        """A needs_review row with room for several reworks and an implementer that commits; its tip."""
        self.project_md(reworkCap="9", respecThreshold="9")
        tip = self.built_row()
        self.reply("implementer", {"report": NEEDS_REVIEW, "commit": True})
        return tip

    def test_impl_defect_then_delta_review(self):
        tip = self.rework_loop_row()
        self.reply("review", APPROVE, APPROVE)
        self.reply("acceptance-test", impl_defect(["- [ ] t.py:1 - off by one"]), PASS)
        self.run_driver()
        self.assertIn(f"passed tips: review={tip}; bounced tip: {tip}", self.ticket_of())
        self.assertEqual(self.get()["status"], "rework")
        self.run_driver()
        rev = self.calls("review")[1]["prompt"]
        self.assertIn(f"Delta mode: the tip you last approved is {tip}.", rev)
        self.assertNotIn("Rework: the tip you last passed", self.calls("acceptance-test")[1]["prompt"])
        self.assertEqual(self.get()["status"], "tested")

    def test_bouncing_gate_drops_its_own_tip(self):
        tip = self.rework_loop_row()
        self.reply("review", APPROVE, request_changes(["- [ ] a.py:1 - fix"]))
        self.reply("acceptance-test", impl_defect(["- [ ] t.py:1 - off by one"]))
        self.run_driver()
        self.run_driver()
        sources = re.findall(r"(?m)^Source: .*$", self.ticket_of())
        self.assertIn(f"passed tips: review={tip};", sources[0])
        self.assertIn("passed tips: none;", sources[1])

    def test_text_only_delta(self):
        tip = self.rework_loop_row()
        self.reply("review", request_changes(["- [ ] a.md:1 - say X (text)"], text_only="yes"), APPROVE)
        self.reply("acceptance-test", PASS)
        self.run_driver()
        self.run_driver()
        rev = self.calls("review")[1]
        self.assertIn(f"Delta mode: the tip you bounced is {tip} (a text-only rework).", rev["prompt"])
        self.assertEqual(rev["model"], "sonnet")
        self.assertEqual(len(self.calls("acceptance-test")), 1)

    def test_multi_bounce(self):
        self.rework_loop_row()
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]), APPROVE, APPROVE)
        self.reply("acceptance-test", impl_defect(["- [ ] t.py:1 - a"]), impl_defect(["- [ ] t.py:1 - b"]))
        for _ in range(3):
            self.run_driver()
        tips = [c["prompt"] for c in self.calls("acceptance-test")]
        a = re.search(r"Reviewed tip: (\S+)", tips[0]).group(1)
        b = re.search(r"Reviewed tip: (\S+)", tips[1]).group(1)
        self.assertNotEqual(a, b)
        sources = re.findall(r"(?m)^Source: .*$", self.ticket_of())
        self.assertEqual(len(sources), 3)
        self.assertIn(f"passed tips: review={a};", sources[1])
        self.assertIn(f"passed tips: review={b};", sources[2])

    def test_needs_spec_from_review_on_opus(self):
        self.built_row()
        self.reply("review", "# r\n\n## Spec gaps\n- what order? [mechanical]\n\n## Verdict\n"
                             "verdict: NEEDS_SPEC\ntip: {branchTip}\n")
        self.reply("ticket", WRITTEN.format(risk="standard"))
        self.run_driver()
        self.assertEqual(self.calls("ticket")[0]["model"], "opus")
        self.assertEqual(self.get()["status"], "needs_spec")
        self.assertEqual(self.field("headline"), "ENG-7 needs_spec (review)")

    def test_blocker_and_stacked(self):
        self.built_row("ENG-1")
        self.s.add_row(id="ENG-5", title="t", milestone="M1", status="tested")
        self.built_row("ENG-2", dependsOn="ENG-5")
        self.reply("review", "# r\n\n## Verdict\nverdict: BLOCKER\n")
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertEqual([c["id"] for c in self.calls("review")], ["ENG-1"])
        lines = self.handoff()
        self.assertTrue(any(re.match(r"^h\d ENG-1 return review \S+ BLOCKER ", ln) for ln in lines))
        self.assertTrue(any(re.match(r"^h\d ENG-2 state ", ln) for ln in lines))
        self.assertEqual(self.get("ENG-1")["status"], "needs_review")
        self.assertTrue(self.state_clean())


class FakePluginCase(RunPassCase):
    def fake_plugin(self, name, body):
        root = os.path.join(self.s.root, "plugin")
        for d in ("scripts", "bot", "agents"):
            shutil.copytree(os.path.join(PLUGIN_ROOT, d), os.path.join(root, d))
        path = os.path.join(root, "scripts", name)
        real = os.path.join(PLUGIN_ROOT, "scripts", name)
        with open(path, "w") as f:
            f.write(body.replace("REAL", real))
        os.chmod(path, 0o755)
        return os.path.join(root, "scripts", "run-pass.py")

    def test_lint_failure_after_rework(self):
        script = self.fake_plugin("ticket-lint.py", "import sys\nprint('t.md:1: fake: broken')\nsys.exit(1)\n")
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix", "  criterion: 1: new text"]))
        p = self.run_driver(script=script)
        self.assertIn("## Rework 1 - ", self.ticket_of())
        self.assertIn("- [ ] new text (rework 1)", self.ticket_of())
        row = self.get()
        self.assertEqual((row["status"], row["reworkCount"]), ("needs_review", "0"))
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 error review \S+ REQUEST_CHANGES ticket-lint")
        self.assertEqual(p.returncode, 10)
        self.assertTrue(self.state_clean())

    def test_report_launches_run_next_py_of_the_plugin_copy(self):
        calls = os.path.join(self.s.root, "next-calls")
        body = ("import os, sys\n"
                f"open({calls!r}, 'a').write(' '.join(sys.argv[2:]) + '\\n')\n"
                "os.execv(sys.executable, [sys.executable, 'REAL', *sys.argv[1:]])\n")
        script = self.fake_plugin("next.py", body)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(script), "next.sh")))
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertIn("report ENG-7 review 2", self.read(calls).splitlines())

    def test_a_report_path_missing_is_named_by_next_py(self):
        script = self.fake_plugin("next.py", "print('/p/reports/ENG-7-review-1.md')\n")
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        self.run_driver(script=script)
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[0]))
        self.assertIn("DriverError: next.py report ENG-7 review: no path", log)

    def test_bounce_sets_row_once(self):
        calls = os.path.join(self.s.root, "graph-calls")
        script = self.fake_plugin("graph.py", f"import os, sys\nwith open({calls!r}, 'a') as f:\n"
                                  "    f.write(' '.join(sys.argv[1:]) + '\\n')\n" + GRAPH_EXEC)
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 0, self.out + self.err)
        sets = [ln for ln in self.read(calls).splitlines() if " set ENG-7 " in ln]
        self.assertEqual([ln.split(" set ", 1)[1] for ln in sets], ["ENG-7 status=rework reworkCount=1"])
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[0])).splitlines()
        self.assertEqual(len([ln for ln in log if " set ENG-7 rework" in ln]), 1)

    def test_no_required_fixes_hands_off_before_the_cap(self):
        mod = load_module()
        d = mod.Pass(self.s.project)
        d.cfg = {"reworkCap": 3, "respecThreshold": 9}
        rel = self.row(reworkCount="3")
        ln = {"id": "ENG-7", "row": {"reworkCount": "3", "ticket": rel},
              "report": os.path.join(self.s.project, "reports", "r.md")}
        d.bounce(ln, types.SimpleNamespace(fixes=[], word="REQUEST_CHANGES", keys={}), "review")
        self.assertEqual(d.handoff, [["ENG-7", "return", "review", "reports/r.md", "REQUEST_CHANGES",
                                      "no Required fixes"]])

    def respec_written(self, risk="standard", **ticket):
        self.row(status="draft")
        if ticket:
            self.ticket(risk=risk, **ticket)
        self.reply("spec-gate", needs_spec("x [mechanical]"), READY)
        self.reply("ticket", WRITTEN.format(risk=risk))

    def graph_lint(self, tail=""):
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        return self.fake_plugin("ticket-lint.py", "import os, sys\n"
                                "a = sys.argv\n"
                                "i = a.index('--graph') if '--graph' in a else -1\n"
                                f"ok = i >= 0 and os.path.realpath(a[i + 1]) == os.path.realpath({graph!r})\n"
                                "if not ok:\n    print('t.md:1: fake: no --graph')\n    sys.exit(1)\n" + tail)

    def test_lint_after_ticket_gets_graph(self):
        script = self.graph_lint()
        self.respec_written()
        p = self.run_driver("--tickets", script=script)
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertIn("re-specced; checking it again", self.err)

    def test_lint_after_rework_gets_graph(self):
        script = self.graph_lint()
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        self.run_driver(script=script)
        self.assertIn("## Rework 1 - ", self.ticket_of())
        self.assertEqual(self.handoff(), [])
        self.assertSet("ENG-7", "rework")

    def test_warning_after_ticket_is_logged(self):
        script = self.graph_lint("print('t.md:9: warning: sibling-overlap: shares a.py with ENG-9')\n"
                                 "print('summary line without the marker')\n")
        self.respec_written()
        p = self.run_driver("--tickets", script=script)
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertRegex(self.err, r"(?m) t\.md:9: warning: sibling-overlap: shares a\.py with ENG-9$")
        self.assertNotIn("summary line without the marker", self.err)
        self.assertIn("re-specced; checking it again", self.err)

    def test_warning_after_rework_is_logged(self):
        script = self.graph_lint("print('t.md:9: warning: sibling-overlap: shares a.py with ENG-9')\n")
        self.built_row(reworkCount="0")
        self.reply("review", request_changes(["- [ ] a.py:1 - fix"]))
        self.run_driver(script=script)
        self.assertRegex(self.err, r"(?m) t\.md:9: warning: sibling-overlap: shares a\.py with ENG-9$")
        self.assertEqual(self.handoff(), [])
        self.assertSet("ENG-7", "rework")

    def test_ticket_risk_change_wins_over_lint_error(self):
        self.respec_written(risk="high", ttype="Bogus")
        lint = subprocess.run([sys.executable, os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py"), "--graph",
                               os.path.join(self.s.project, "TASK-GRAPH.md"),
                               os.path.join(self.s.project, self.get()["ticket"])], capture_output=True, text=True)
        self.assertIn(": risk: Risk 'high' disagrees with the graph row", lint.stdout)
        self.assertIn("Type is 'Bogus'", lint.stdout)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        lines = self.handoff()
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^h1 ENG-7 return ticket \S+ WRITTEN risk standard -> high$")

    def test_ticket_lint_error_with_matching_risk_hands_off(self):
        self.respec_written(ttype="Bogus")
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        lines = self.handoff()
        self.assertRegex(lines[0], r"^h1 ENG-7 error ticket \S+ WRITTEN ticket-lint: ")

    def test_graph_failure(self):
        script = self.fake_plugin("graph.py", "import os, sys\n"
                                  "if 'status=needs_review' in sys.argv[1:]:\n    sys.exit(1)\n" + GRAPH_EXEC)
        self.row(status="ready")
        self.reply("implementer", {"report": NEEDS_REVIEW, "commit": True})
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 1, self.out + self.err)
        self.assertEqual(self.field("result"), "error")
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[0]))
        self.assertRegex(log, r"issue: driver error at implementer: ")
        self.assertTrue(any(ln.startswith("h1 ENG-7 error ") for ln in self.handoff()))
        self.assertTrue(self.state_clean())
        self.assertIn("driver pass", self.s.git("log", "-1", "--format=%s", cwd=self.s.factory))
        self.assertEqual(self.s.run("scripts/lock.py", "status", self.s.project).stdout.strip(), "")

    def test_a_failed_callee_names_the_py_only_once_ported(self):
        self.row(status="draft")
        for name, code, shown in (("graph", 3, "graph.py"), ("code-repo", 4, "code-repo.py"),
                                   ("stale-body", 5, "stale-body.sh")):
            with self.subTest(name):
                shutil.rmtree(os.path.join(self.s.root, "plugin"), ignore_errors=True)
                script = self.fake_plugin(name + ".py",
                                          f"import sys\nprint('boom', file=sys.stderr)\nsys.exit({code})\n")
                sh = os.path.join(os.path.dirname(script), name + ".sh")
                if os.path.exists(sh):
                    os.remove(sh)
                p = self.run_driver("--dry-run", script=script)
                self.assertEqual(p.returncode, 10, self.out + self.err)
                self.assertEqual(self.field("reason"), f"read failed: {shown} exit {code}: boom")

    def test_a_failed_checkout_clean_names_checkout_py(self):
        self.row(status="draft")
        script = self.fake_plugin("checkout.py", "import os, sys\n"
                                  "if sys.argv[1:2] == ['clean']:\n"
                                  "    print('checkout.py: cannot read rows', file=sys.stderr)\n"
                                  "    sys.exit(1)\n" + GRAPH_EXEC)
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), "read failed: checkout.py clean exit 1")
        self.assertNotIn("checkout.sh", self.out + self.err)

    def test_a_failed_implementer_checkout_names_checkout_py(self):
        self.row(status="ready")
        script = self.fake_plugin("checkout.py", "import os, sys\n"
                                  "if sys.argv[1:2] == ['task']:\n"
                                  "    print('checkout.py: stub refusal', file=sys.stderr)\n"
                                  "    sys.exit(4)\n" + GRAPH_EXEC)
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.calls("implementer"), [])
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 error implementer - - checkout\.py exit 4: "
                                            r"checkout\.py: stub refusal$")
        self.assertNotIn("checkout.sh", "\n".join(self.handoff()))

    def test_a_missing_graph_script_is_named_graph_py(self):
        self.row(status="draft")
        script = self.fake_plugin("graph.py", "")
        os.remove(os.path.join(os.path.dirname(script), "graph.py"))
        p = self.run_driver("--dry-run", script=script)
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.field("reason"), "read failed: graph.py exit 127: no script named graph")


class LaunchTest(RunPassCase):
    def test_rerun_missing_and_unparsed(self):
        self.row("ENG-1", status="draft")
        self.row("ENG-2", status="draft")
        self.reply("spec-gate ENG-1", {"report": None}, READY)
        self.reply("spec-gate ENG-2", {"report": "no block\n"}, READY)
        self.run_driver()
        for rid in ("ENG-1", "ENG-2"):
            reports = [c["report"] for c in self.calls("spec-gate", rid)]
            self.assertEqual(len(reports), 2)
            self.assertNotEqual(reports[0], reports[1])
            self.assertSet(rid, "ready")

    def test_second_failure_hands_off(self):
        self.row(status="draft")
        self.reply("spec-gate", {"report": None})
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        lines = self.handoff()
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^h1 ENG-7 error spec-gate reports/ENG-7-spec-gate-\d\.md - no report$")

    def test_parallel_cap(self):
        for i in range(1, 5):
            self.row(f"ENG-{i}", status="draft")
        self.reply("spec-gate", {"report": READY, "track": True, "barrier": 2})
        self.run_driver("--max-parallel", "2")
        peaks = [c["peak"] for c in self.calls("spec-gate")]
        self.assertEqual(max(peaks), 2)
        for i in range(1, 5):
            self.assertSet(f"ENG-{i}", "ready")

    def test_barrier_no_lost_write(self):
        for i in range(1, 5):
            self.row(f"ENG-{i}", status="draft")
        self.reply("spec-gate", {"report": READY, "barrier": 4})
        self.run_driver("--max-parallel", "4")
        for i in range(1, 5):
            self.assertSet(f"ENG-{i}", "ready")
        self.assertEqual({self.get(f"ENG-{i}")["status"] for i in range(1, 5)}, {"in_progress"})

    def test_stdout_log_and_commit(self):
        self.built_row()
        self.built_row("ENG-8")
        self.reply("review ENG-7", {"report": request_changes(["- [ ] a.py:1 - fix"]), "cost": 0.5})
        self.reply("review ENG-8", {"report": request_changes(["- [ ] a.py:1 - fix"]), "cost": 0.25})
        p = self.run_driver("--max-parallel", "1")
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertRegex(self.out, r"(?m)^agent: review ENG-7 session=s-review-ENG-7-0 cost=0\.5 model=opus$")
        self.assertRegex(self.out, r"(?m)^agent: review ENG-8 session=s-review-ENG-8-0 cost=0\.25 model=opus$")
        self.assertEqual(self.field("cost"), "0.75")
        self.assertEqual(self.field("headline"), "ENG-7 rework (review); ENG-8 rework (review)")
        self.assertEqual(self.field("changed"), "yes")
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[0])).splitlines()
        self.assertEqual(log[:2], ["mode: run (driver)", "questionBoard: false"])
        self.assertTrue(any(ln.endswith("launch review ENG-7 (opus)") for ln in log))
        self.assertTrue(any(ln.endswith("return review ENG-7 REQUEST_CHANGES") for ln in log))
        self.assertTrue(any(ln.endswith("set ENG-7 rework reworkCount=1") for ln in log))
        self.assertRegex(log[-1], r"^\d\d:\d\d ended \d\d:\d\d ok$")
        self.assertEqual(self.s.git("log", "-1", "--format=%s", cwd=self.s.factory),
                         "code-factory: driver pass: ENG-7 rework (review); ENG-8 rework (review)")
        self.assertTrue(self.state_clean())

    def test_launch_flags(self):
        self.row(status="draft")
        self.reply("spec-gate", READY)
        self.run_driver()
        c = self.calls()[0]
        self.assertIn("--plugin-dir", c["argv"])
        self.assertIn("--strict-mcp-config", c["argv"])
        self.assertEqual(c["argv"][c["argv"].index("--output-format") + 1], "json")
        self.assertEqual(c["argv"][c["argv"].index("--agent") + 1], "code-factory:spec-gate")
        self.assertEqual(c["drive_pass"], "1")
        self.assertIn("Pre-approved. Do not plan or ask; do the work and report.", c["prompt"])
        self.assertTrue(os.path.isabs(c["report"]))
        self.clear_handoff()
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-7",
                   "status=superseded", check=True)
        self.row("ENG-8", status="draft")
        self.run_driver(env={"CODE_FACTORY_DRIVE_CLAUDE_ARGS": '["--foo", "bar"]'})
        c = self.calls("spec-gate", "ENG-8")[0]
        self.assertEqual(c["argv"][-2:], ["--foo", "bar"])
        self.assertNotIn("--plugin-dir", c["argv"])
        self.assertNotIn("--permission-mode", c["argv"])

    def test_timeout_reruns(self):
        self.row(status="draft")
        self.reply("spec-gate", {"report": READY, "sleep": 6}, READY)
        self.run_driver(env={"CODE_FACTORY_DRIVER_SESSION_TIMEOUT": "2"})
        self.assertEqual([c["attempt"] for c in self.calls("spec-gate")], [1], "the killed session logs nothing")
        self.assertIn("error: timeout", self.err)
        self.assertSet("ENG-7", "ready")

    def test_usage_limit(self):
        self.row("ENG-1", status="draft", risk="low")
        self.row("ENG-2", status="draft")
        self.row("ENG-3", status="draft")
        self.reply("spec-gate ENG-2", {"report": READY, "result": "You've hit your limit · resets 3pm"})
        self.reply("spec-gate ENG-3", READY)
        p = self.run_driver("--max-parallel", "1")
        self.assertEqual(p.returncode, 1, self.out + self.err)
        self.assertEqual(self.field("reason"), "usage-limit")
        self.assertRegex(self.field("limit"), r"^(\d+|unknown)$")
        self.assertEqual([c["id"] for c in self.calls()], ["ENG-2"])
        self.assertEqual(self.get("ENG-1")["status"], "ready")
        self.assertIn("h2 ENG-3 state - - - usage-limit", self.handoff())

    def test_dry_run(self):
        self.row(status="draft")
        self.commit_state()
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        p = self.run_driver("--dry-run")
        self.assertEqual(self.calls(), [])
        self.assertEqual(p.returncode, 0, self.err)
        self.assertIn("plan: spec spec-gate ENG-7 (sonnet)", self.out)
        self.assertEqual(self.field("changed"), "no")
        self.assertTrue(self.state_clean())
        self.assertEqual(self.s.git("rev-parse", "HEAD", cwd=self.s.factory), head)


class LockTest(RunPassCase):
    def setUp(self):
        super().setUp()
        self.row(status="draft")
        self.reply("spec-gate", READY)

    def test_lock_held(self):
        self.s.run("scripts/lock.py", "acquire", self.s.project, "run", env={"CODE_FACTORY_LOCK_OWNER": "other"},
                   check=True)
        p = self.run_driver()
        self.assertEqual(p.returncode, 1)
        self.assertIn("lock held", self.field("reason"))
        self.assertEqual(self.calls(), [])
        self.run_driver(env={"CODE_FACTORY_DRIVE_PASS": "1"})
        self.assertIn("pick: run (driver)", self.err)

    def test_session_lock_refused(self):
        self.s.run("scripts/lock.py", "acquire", self.s.project, "run", check=True)
        p = self.run_driver()
        held = self.s.run("scripts/lock.py", "status", self.s.project).stdout
        self.assertEqual(json.loads(held)["owner"], "acceptance-session", "the session's lock is still held")
        self.assertEqual(p.returncode, 1, self.out + self.err)
        self.assertIn("lock held", self.field("reason"))

    def test_owner_not_session_id(self):
        self.reply("spec-gate", {"report": READY,
                                 "run": f"python3 {PLUGIN_ROOT}/scripts/lock.py status {self.s.project}"})
        self.run_driver()
        held = json.loads(self.calls()[0]["ran"])
        self.assertTrue(held["owner"].startswith("run-pass-"), held)
        self.assertEqual(self.s.run("scripts/lock.py", "status", self.s.project).stdout.strip(), "")

    def test_explicit_owner_used(self):
        self.reply("spec-gate", {"report": READY,
                                 "run": f"python3 {PLUGIN_ROOT}/scripts/lock.py status {self.s.project}"})
        self.run_driver(env={"CODE_FACTORY_LOCK_OWNER": "chosen"})
        self.assertEqual(json.loads(self.calls()[0]["ran"])["owner"], "chosen")

    def test_lock_renewed_and_released(self):
        self.reply("spec-gate", {"report": READY, "sleep": 7,
                                 "run": f"python3 {PLUGIN_ROOT}/scripts/lock.py status {self.s.project}"})
        self.run_driver(env={"CODE_FACTORY_LOCK_LEASE": "3"})
        self.assertIn("acceptance-session", self.calls()[0]["ran"])
        self.assertEqual(self.s.run("scripts/lock.py", "status", self.s.project).stdout.strip(), "")

    def test_push(self):
        self.repo_md(push="true")
        self.run_driver()
        remote = self.s.git("ls-remote", self.s.origin, "refs/heads/code-factory-state")
        self.assertEqual(remote.split()[:1], [self.s.git("rev-parse", "HEAD", cwd=self.s.factory)])

    def test_no_push(self):
        self.run_driver()
        self.assertEqual(self.s.git("ls-remote", self.s.origin, "refs/heads/code-factory-state"), "")

    def test_failed_push(self):
        self.repo_md(push="true")
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "missing.git"), cwd=self.s.factory)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        log = self.read(os.path.join(self.s.project, "reports", self.run_logs()[0]))
        self.assertIn("issue: state push failed", log)
        self.assertTrue(self.state_clean())


GH_STUB = r'''#!/usr/bin/env python3
import json, os, sys, time
sys.path.insert(0, TESTS_DIR)
import ghstub
d = os.environ["STUB_DIR"]
a = sys.argv[1:]
with open(os.path.join(d, "gh.log"), "a") as f:
    f.write(" ".join(a) + "\n")
path = os.path.join(d, "gh.json")
cfg = json.load(open(path)) if os.path.exists(path) else {}
if a[0] == "api" and "/pulls/" in a[-1]:
    if cfg.get("view_code"):
        sys.exit(cfg["view_code"])
    pr = ghstub.rest_pr(sha=cfg.get("heads", {}).get(a[-1].rsplit("/", 1)[1], ""))
    print(json.dumps({**pr, **cfg.get("view", {})}))
elif a[0] == "api":
    if "/check-runs" in a[-1] and cfg.get("checks_sleep"):
        open(os.path.join(d, "gh-checks.pid"), "w").write(str(os.getpid()))
        time.sleep(cfg["checks_sleep"])
    checks = ghstub.rest_checks([{"name": "ci", "workflow": "", "bucket": cfg.get("checks", "pass")}])
    print(json.dumps(next(body for part, body in checks.items() if part in a[-1])))
'''.replace("TESTS_DIR", repr(os.path.dirname(os.path.abspath(__file__))))


class BatchGateTest(FakePluginCase):
    """Stage 4, the Batch gate. Subtests each use their own row id, since a task branch
    name follows from it."""

    def setUp(self):
        super().setUp()
        self.gh_cfg = {}
        stub = os.path.join(self.s.root, "bin", "gh")
        with open(stub, "w") as f:
            f.write(GH_STUB)
        os.chmod(stub, 0o755)
        self.checkpoint2({"retro": {"lastRun": "2026-11-01", "sha": "abc1234"}})
        self.commit_state("2-space checkpoint")
        self.assertRegex(self.read(os.path.join(self.s.factory, "REPO.md")), r"(?m)^  requiredChecks: \[\]")

    def tearDown(self):
        log = os.path.join(self.stub_dir, "gh.log")
        if os.path.exists(log):
            text = self.read(log)
            self.assertNotIn("pr ready", text)
            self.assertNotIn("pr merge", text)
        super().tearDown()

    # -- helpers --

    def checkpoint2(self, extra, with_prs=True):
        cp = {"openPRs": {}} if with_prs else {}
        cp.update(lastBaseSha=self.s.git("rev-parse", "origin/main"))
        cp.update(extra)
        self.write(os.path.join(self.s.project, "checkpoint.json"), json.dumps(cp, indent=2) + "\n")

    def cp_text(self):
        return self.read(os.path.join(self.s.project, "checkpoint.json"))

    def open_prs(self):
        return json.loads(self.cp_text()).get("openPRs")

    def run_driver(self, *args, **kw):
        with open(os.path.join(self.stub_dir, "gh.json"), "w") as f:
            json.dump(self.gh_cfg, f)
        return super().run_driver(*args, **kw)

    def make_tested(self, rid="ENG-7", n="301", **kw):
        tip = self.built_row(rid, status="tested", **kw)
        self.gh_cfg.setdefault("heads", {})[n] = tip
        return tip

    def push_run(self, rid):
        """Pushes by URL, so the task checkout's origin/<branch> moves only when the driver fetches it."""
        return f"git push -q \"$(git remote get-url origin)\" HEAD:refs/heads/eng-{rid.split('-')[1]}-add-widget"

    def opened_reply(self, rid="ENG-7", *prs, run=""):
        self.reply("tech-lead", {"report": opened(*(prs or (f"{rid} 301 {{branchTip}} new",))),
                                 "run": self.push_run(rid) + run})

    def pass_suite(self):
        self.reply("suite", SUITE_PASS)

    @contextlib.contextmanager
    def case(self, rids, *args, **kw):
        """A subtest whose rows are retired even when it fails, so the next row starts clean."""
        with self.subTest(*args, **kw):
            try:
                yield
            finally:
                self.retire(*rids)

    def retire(self, *rids):
        """Ends a subtest: its rows leave the live set; handoff, checkpoint, gh stub, and plugin copy reset."""
        shutil.rmtree(os.path.join(self.s.root, "plugin"), ignore_errors=True)
        for rid in rids:
            self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", rid,
                       "status=superseded", check=True)
        if os.path.exists(os.path.join(self.s.project, "reports", "driver-handoff.md")):
            os.remove(os.path.join(self.s.project, "reports", "driver-handoff.md"))
        self.checkpoint2({})
        self.gh_cfg = {}
        self.commit_state("retire")

    def gh_calls(self, sub):
        log = os.path.join(self.stub_dir, "gh.log")
        return [ln for ln in (self.read(log).splitlines() if os.path.exists(log) else []) if ln.startswith(sub)]

    def checks_reads(self):
        return sum("/check-runs" in c for c in self.gh_calls("api "))

    def report_name(self, agent, rid):
        return "reports/" + os.path.basename(self.calls(agent, rid)[-1]["report"])

    def assert_tested_no_pr(self, rid):
        row = self.get(rid)
        self.assertEqual((row["status"], row["pr"]), ("tested", ""))
        self.assertEqual(self.open_prs(), {})

    def logging_plugin(self, graph_body=None, checkout_task=None):
        """A plugin copy whose graph.py and checkout.py log calls to STUB_DIR (graph-set, co-task)."""
        script = self.fake_plugin("graph.py", "import os, sys\n"
                                  "if sys.argv[2:3] == ['set']:\n"
                                  "    cp = os.path.join(os.path.dirname(sys.argv[1]), 'checkpoint.json')\n"
                                  "    count = sum('headSha' in line for line in open(cp)) if os.path.exists(cp) else ''\n"
                                  "    with open(os.path.join(os.environ['STUB_DIR'], 'graph-set'), 'a') as f:\n"
                                  "        f.write(' '.join(sys.argv[1:]) + ' openPRs=%s\\n' % count)\n"
                                  f"    {graph_body or 'pass'}\n" + GRAPH_EXEC)
        with open(os.path.join(os.path.dirname(script), "checkout.py"), "w") as f:
            f.write("import os, subprocess, sys\n"
                    "stub = os.environ['STUB_DIR']\n"
                    "if sys.argv[1:2] == ['task']:\n"
                    "    sets = os.path.join(stub, 'graph-set')\n"
                    "    done = sum('in_review' in ln for ln in open(sets)) if os.path.exists(sets) else 0\n"
                    "    with open(os.path.join(stub, 'co-task'), 'a') as log:\n"
                    "        log.write('graph-done=%d\\n' % done)\n"
                    f"    body = {checkout_task!r}\n"
                    "    if body:\n"
                    "        sys.exit(subprocess.run(['bash', '-c', body]).returncode)\n"
                    f"os.execv(sys.executable, [sys.executable, {os.path.join(PLUGIN_ROOT, 'scripts', 'checkout.py')!r},"
                    " *sys.argv[1:]])\n")
        return script

    def logged(self, name):
        path = os.path.join(self.stub_dir, name)
        return self.read(path).splitlines() if os.path.exists(path) else []

    # -- one row end to end --

    def test_opened(self):
        tip = self.make_tested()
        self.pass_suite()
        self.opened_reply()
        before = json.loads(self.cp_text())
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        row = self.get()
        self.assertEqual((row["status"], row["pr"], row["branchTip"]), ("in_review", "301", tip))
        before["openPRs"]["301"] = {"headSha": tip}
        self.assertEqual(self.cp_text(), json.dumps(before, indent=2) + "\n")
        d = os.path.join(self.s.factory, "worktrees", "eng-7-add-widget")
        self.assertEqual(self.s.git("for-each-ref", "--format=%(objectname)", "refs/remotes/origin/eng-7-add-widget",
                                    cwd=d), tip)
        self.assertEqual(self.field("headline"), "ENG-7 in_review #301")
        suite = self.calls("suite")[0]
        for text in ("Batch: ENG-7-ENG-7", f"Top-of-stack SHA: {tip}", "Top branch: eng-7-add-widget"):
            self.assertIn(text, suite["prompt"])
        self.assertTrue(suite["report"].endswith("reports/batch-ENG-7-ENG-7-suite-1.md"))
        tl = self.calls("tech-lead")[0]
        self.assertRegex(tl["report"], r"reports/batch-ENG-7-ENG-7-tech-lead-\d+\.md$")
        self.assertIn("ENG-7 -> eng-7-add-widget -> origin/main, **new**, risk standard", tl["prompt"])
        self.assertIn("ci 301: green", self.err)
        self.assertEqual(self.checks_reads(), 1)
        self.assertTrue(self.state_clean())

    def test_record_order(self):
        script = self.logging_plugin()
        self.make_tested()
        self.pass_suite()
        self.opened_reply()
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 0, self.out + self.err)
        sets = [ln for ln in self.logged("graph-set") if "in_review" in ln]
        self.assertEqual(len(sets), 1)
        self.assertTrue(sets[0].endswith("openPRs=1"), "the openPRs entry is written before the row")
        self.assertEqual(self.logged("co-task"), ["graph-done=1"], "checkout.py task runs after the row")

    def test_no_open_prs_key(self):
        self.checkpoint2({}, with_prs=False)
        tip = self.make_tested()
        self.pass_suite()
        self.opened_reply()
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(self.open_prs(), {"301": {"headSha": tip}})

    def test_models(self):
        over = "models: {tech-lead: haiku, suite: sonnet}"
        for rid, risk, models, suite_m, tl_m in (("ENG-1", "standard", None, "haiku", "sonnet"),
                                                 ("ENG-2", "low", None, "haiku", "sonnet"),
                                                 ("ENG-3", "standard", over, "sonnet", "haiku"),
                                                 ("ENG-4", "low", over, "sonnet", "haiku")):
            with self.case([rid], rid=rid, risk=risk, models=models):
                if models:
                    self.repo_md(models=models)
                self.make_tested(rid, risk=risk)
                self.pass_suite()
                self.reply("tech-lead", tech_lead("NEEDS_HUMAN_REVIEW"))
                self.run_driver()
                self.assertEqual(self.calls("suite", rid)[0]["model"], suite_m)
                self.assertEqual(self.calls("tech-lead", rid)[0]["model"], tl_m)

    # -- rows the gate leaves to the manager --

    def test_left_to_the_manager(self):
        why = "state - - - Batch gate:"
        cases = {
            "pr value": ((("ENG-3", {"pr": "12"}),), [f"h1 ENG-3 {why} has PR #12"]),
            "in_review dependency": ((("ENG-4", {"status": "in_review", "pr": "12"}),
                                      ("ENG-5", {"dependsOn": "ENG-4"})),
                                     [f"h1 ENG-5 {why} dependency ENG-4 not integrated"]),
        }
        for name, (rows, expected) in cases.items():
            ids = [rid for rid, _ in rows]
            with self.case(ids, name):
                if "pr" in rows[0][1]:
                    self.checkpoint2({"openPRs": {"12": {"headSha": "abc"}}})
                for rid, cells in rows:
                    if cells.get("status"):
                        self.built_row(rid, **cells)
                    else:
                        self.make_tested(rid, **cells)
                self.run_driver()
                self.assertEqual([c["agent"] for c in self.calls() if c["id"] in ids], [])
                self.assertEqual(self.handoff(), expected)
                for rid, cells in rows:
                    self.assertEqual(self.get(rid)["status"], cells.get("status", "tested"))

    def test_batch_risk_fails(self):
        script = self.fake_plugin("batch-risk.py", "import sys\nsys.exit(1)\n")
        self.make_tested()
        self.run_driver(script=script)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.handoff(), ["h1 ENG-7 state - - - Batch gate: batch-risk.py exit 1"])

    def test_batch_risk_prints_no_tech_lead_model(self):
        script = self.fake_plugin("batch-risk.py", "print('simplify: none')\n")
        self.make_tested()
        self.run_driver(script=script)
        self.assertEqual(self.handoff(),
                         ["h1 ENG-7 state - - - Batch gate: batch-risk.py printed no tech-lead model"])

    # -- several tested rows --

    def test_each_tested_row_gets_its_own_pr(self):
        tips = {}
        for rid, n in (("ENG-1", "301"), ("ENG-2", "302")):
            tips[n] = self.make_tested(rid, n)
            self.reply(f"tech-lead {rid}", {"report": opened(f"{rid} {n} {{branchTip}} new"), "run": self.push_run(rid)})
        self.pass_suite()
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual([(c["agent"], c["id"]) for c in self.calls()],
                         [("suite", "ENG-1"), ("tech-lead", "ENG-1"), ("suite", "ENG-2"), ("tech-lead", "ENG-2")])
        self.assertEqual(self.field("headline"), "ENG-1 in_review #301; ENG-2 in_review #302")
        self.assertEqual(self.open_prs(), {n: {"headSha": tip} for n, tip in tips.items()})
        self.assertLess(self.err.index("return tech-lead ENG-2"), self.err.index("ci 301: green"),
                        "no CI wait holds up the next row")
        self.assertIn("ci 302: green", self.err)

    def test_a_row_that_fails_holds_up_no_other(self):
        self.make_tested("ENG-1", "301", pr="12")
        self.make_tested("ENG-2", "302")
        self.checkpoint2({"openPRs": {"12": {"headSha": "abc"}}})
        tip = self.make_tested("ENG-3", "303")
        self.pass_suite()
        self.reply("suite ENG-2", suite_fail("impl-defect", "ENG-2", ["- [ ] t.py:1 - fix"]))
        self.opened_reply("ENG-3", f"ENG-3 303 {tip} new")
        self.run_driver()
        self.assertEqual(self.handoff(), ["h1 ENG-1 state - - - Batch gate: has PR #12"])
        self.assertEqual([self.get(r)["status"] for r in ("ENG-1", "ENG-2", "ENG-3")],
                         ["tested", "rework", "in_review"])

    def test_a_usage_limit_starts_no_other_row(self):
        self.make_tested("ENG-1")
        self.make_tested("ENG-2")
        self.reply("suite", {"report": SUITE_PASS, "result": LIMIT_TEXT})
        p = self.run_driver()
        self.assertEqual(p.returncode, 1)
        self.assertEqual([c["id"] for c in self.calls()], ["ENG-1"])

    # -- simplify --

    TRIM = "echo trim >> trim.txt && git add trim.txt && git commit -q -m trim"
    NO_CHANGE = "# Simplify\n\nsimplify-proof: eng-7-add-widget no-change /simplify found nothing to trim\n"

    def checkout_tip(self):
        return self.s.git("rev-parse", "eng-7-add-widget",
                          cwd=os.path.join(self.s.factory, "worktrees", "eng-7-add-widget"))

    def test_high_risk_is_trimmed_first(self):
        old = self.make_tested(risk="high")
        self.reply("simplify", {"report": self.NO_CHANGE, "run": self.TRIM})
        self.pass_suite()
        self.reply("tech-lead", tech_lead("EMPTY"))
        self.run_driver()
        self.assertEqual([(c["agent"], c["model"]) for c in self.calls()],
                         [("simplify", "sonnet"), ("suite", "haiku"), ("tech-lead", "opus")])
        new = self.checkout_tip()
        self.assertNotEqual(new, old)
        self.assertEqual(self.get()["branchTip"], new)
        self.assertIn(f"Top-of-stack SHA: {new}", self.calls("suite")[0]["prompt"])
        call = self.calls("simplify")[0]
        checkout = os.path.join(self.s.factory, "worktrees", "eng-7-add-widget")
        self.assertIn(f"\neng-7-add-widget {checkout} trim\n", call["prompt"])
        self.assertTrue(call["report"].endswith("reports/batch-ENG-7-ENG-7-simplify-1.md"))

    def test_nothing_to_trim(self):
        tip = self.make_tested(risk="high")
        self.reply("simplify", self.NO_CHANGE)
        self.run_driver()
        self.assertEqual(self.get()["branchTip"], tip)
        self.assertIn(f"Top-of-stack SHA: {tip}", self.calls("suite")[0]["prompt"])

    def test_simplify_without_proof_reruns_once(self):
        for rid, second, suites in (("ENG-7", self.NO_CHANGE, 1), ("ENG-8", "# Simplify\n", 0)):
            with self.case([rid], rid):
                self.make_tested(rid, risk="high")
                self.reply("simplify", "# Simplify\n", second)
                self.run_driver()
                self.assertEqual((len(self.calls("simplify", rid)), len(self.calls("suite", rid))), (2, suites))
                if not suites:
                    self.assertRegex(self.handoff()[0], r"^h1 ENG-8 error simplify \S+-simplify-2\.md - "
                                                        r"unparsed: simplify-proof\.py exit 3$")
                    self.assertEqual(self.get(rid)["status"], "tested")

    def test_simplify_stops(self):
        tip = self.make_tested(risk="high")
        for entry, why in (("simplify-stop: eng-7-add-widget the rebase failed\n",
                            "STOP simplify-stop: the rebase failed"),
                           ({"report": self.NO_CHANGE, "run": "git commit -q --amend -m other"},
                            "DONE simplify tip {new} does not descend from branchTip")):
            with self.subTest(why):
                self.reply("simplify", entry)
                self.run_driver()
                self.assertEqual(self.calls("suite"), [])
                self.assertRegex(self.handoff()[0], "^h1 ENG-7 error simplify \\S+ "
                                 + why.format(new=self.checkout_tip()) + "$")
                self.assertEqual((self.get()["status"], self.get()["branchTip"]), ("tested", tip))
                self.clear_handoff()
        self.run_driver()
        self.assertRegex(self.handoff()[0], "^h1 ENG-7 state - - - Batch gate: checkout.py task printed tip "
                                            f"{self.checkout_tip()}, which does not descend from branchTip$")

    def test_simplify_usage_limit(self):
        self.make_tested(risk="high")
        self.reply("simplify", {"report": self.NO_CHANGE, "result": LIMIT_TEXT})
        p = self.run_driver()
        self.assertEqual((p.returncode, self.calls("suite")), (1, []))
        self.assertRegex(self.handoff()[0], r"^h1 ENG-7 state simplify \S+ - usage-limit$")

    def test_a_simplify_that_was_cut_off_goes_on(self):
        self.make_tested(risk="high")
        checkout = os.path.join(self.s.factory, "worktrees", "eng-7-add-widget")
        self.s.git("commit", "-q", "--allow-empty", "-m", "trim", cwd=checkout)
        self.reply("simplify", self.NO_CHANGE)
        self.run_driver()
        self.assertEqual(self.get()["branchTip"], self.checkout_tip())
        self.assertEqual(len(self.calls("suite")), 1)

    # -- suite --

    def test_suite_fail_rework(self):
        self.project_md(respecThreshold="3")
        prior = ("\n## Rework 1 - 2026-11-01 (review)\n"
                 f"Source: reports/x-review-1.md; passed tips: review={'a' * 40}; bounced tip: {'b' * 40}\n\n"
                 "### Required fixes\n- [x] a.py:1 - done\n")
        for rid, cls in (("ENG-1", "impl-defect"), ("ENG-2", "stale-test")):
            with self.case([rid], cls):
                tip = self.make_tested(rid, reworkCount="1", tail=prior)
                self.reply("suite", suite_fail(cls, rid, ["- [ ] t.py:1 - fix the test", "  criterion: 1: new"]))
                p = self.run_driver()
                self.assertEqual(self.calls("tech-lead", rid), [])
                text = self.ticket_of(rid)
                self.assertRegex(text, r"(?m)^## Rework 2 - \S+ \(suite\)$")
                self.assertIn(f"passed tips: none; bounced tip: {tip}", text)
                self.assertIn("- [ ] t.py:1 - fix the test", text)
                self.assertIn("- [ ] new (rework 2)", text)
                self.assertEqual(p.returncode, 0, self.out + self.err)
                row = self.get(rid)
                self.assertEqual((row["status"], row["reworkCount"]), ("rework", "2"))
                self.assertEqual(self.field("headline"), f"{rid} rework (suite)")

    def test_suite_fail_cap_and_threshold(self):
        for rid, cells, proj, why in (("ENG-1", {"reworkCount": "3"}, {}, "reworkCap 3"),
                                      ("ENG-2", {}, {"respecThreshold": "1"}, "respecThreshold 1")):
            with self.case([rid], rid):
                self.project_md(**proj)
                self.make_tested(rid, **cells)
                self.reply("suite", suite_fail("impl-defect", rid, ["- [ ] t.py:1 - fix"]))
                self.run_driver()
                self.assertEqual(self.calls("tech-lead", rid), [])
                lines = self.handoff()
                self.assertEqual(len(lines), 1)
                self.assertRegex(lines[0], rf"^h1 {rid} return suite \S+ FAIL {why}$")
                self.assertNotIn("## Rework", self.ticket_of(rid))
                self.assertEqual(self.get(rid)["status"], "tested")

    def test_suite_fail_spec_gap(self):
        self.make_tested()
        self.reply("suite", suite_fail("spec-gap"))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertEqual(self.get()["status"], "needs_spec")
        self.assertEqual(self.handoff(), ["h1 ENG-7 return suite reports/batch-ENG-7-ENG-7-suite-1.md FAIL "
                                          "fail: spec-gap; re-spec with the finding"])
        n = len(self.calls())
        p = self.run_driver()
        self.assertEqual(len(self.calls()), n)
        self.assertEqual((p.returncode, self.field("reason")), (10, "handoff file exists"))

    def test_suite_fail_no_rework(self):
        for rid, report, why in (("ENG-1", suite_fail("environmental", "ENG-1"), "FAIL fail: environmental"),
                                 ("ENG-2", suite_fail("impl-defect", "ENG-9", ["- [ ] x.py:1 - y"]),
                                  "FAIL fail: names another task ENG-9"),
                                 ("ENG-3", SUITE_PASS.replace("{branchTip}", "1" * 40),
                                  f"PASS suite sha {'1' * 40} is not branchTip")):
            with self.case([rid], rid):
                self.make_tested(rid)
                self.reply("suite", report)
                p = self.run_driver()
                self.assertEqual(self.calls("tech-lead", rid), [])
                self.assertEqual(p.returncode, 10)
                lines = self.handoff()
                self.assertEqual(len(lines), 1)
                self.assertRegex(lines[0], rf"^h1 {rid} return suite reports/batch-{rid}-{rid}-suite-\d+\.md ")
                self.assertTrue(lines[0].endswith(why), lines[0])
                self.assertEqual(self.get(rid)["status"], "tested")

    def test_suite_blocker_and_mismatch(self):
        self.make_tested()
        self.run_driver()
        self.assertEqual(self.calls("tech-lead"), [])
        self.assertEqual(self.handoff(), ["h1 ENG-7 return suite reports/batch-ENG-7-ENG-7-suite-1.md BLOCKER "
                                          "suite BLOCKER"])
        self.assertEqual(self.get()["status"], "tested")
        self.clear_handoff()
        self.reply("suite", SUITE_PASS.replace("environment: ok", "environment: mismatch"))
        self.reply("tech-lead", tech_lead("EMPTY"))
        self.run_driver()
        self.assertRegex(self.err, r"issue: suite ENG-7: runtime mismatch")
        self.assertEqual(len(self.calls("tech-lead")), 1)

    def test_suite_usage_limit(self):
        self.make_tested()
        self.reply("suite", {"report": SUITE_PASS, "result": LIMIT_TEXT})
        p = self.run_driver()
        self.assertEqual(self.calls("tech-lead"), [])
        self.assertEqual(p.returncode, 1)
        self.assertTrue(any(re.match(r"^h\d ENG-7 state suite \S+ - usage-limit$", ln) for ln in self.handoff()))
        self.assertEqual(self.get()["status"], "tested")

    # -- tech-lead --

    def test_tech_lead_other_words(self):
        for i, word in enumerate(("NEEDS_HUMAN_REVIEW", "NEEDS_SPEC", "NOT_LINEAR", "EMPTY"), 1):
            rid = f"ENG-{i}"
            with self.case([rid], word):
                self.make_tested(rid)
                self.pass_suite()
                report = tech_lead(word)
                if word == "NEEDS_SPEC":
                    report = report.replace("## Verdict", "## Spec gaps\n- untested hotspot\n\n## Verdict")
                self.reply("tech-lead", report)
                p = self.run_driver()
                self.assertEqual(p.returncode, 10)
                self.assertEqual(self.handoff(), [f"h1 {rid} return tech-lead {self.report_name('tech-lead', rid)} "
                                                  f"{word} tech-lead {word}"])
                self.assert_tested_no_pr(rid)

    def test_opened_odd_lines(self):
        for rid, prs, recorded in (("ENG-1", ("ENG-9 302 {branchTip} new",), False),
                                   ("ENG-2", ("ENG-2 301 {branchTip} update",), False),
                                   ("ENG-3", ("ENG-3 301 {branchTip} new", "ENG-9 302 abcdef1 new"), True)):
            with self.case([rid], prs):
                self.make_tested(rid)
                self.pass_suite()
                self.opened_reply(rid, *prs)
                p = self.run_driver()
                self.assertEqual(p.returncode, 10)
                lines = self.handoff()
                self.assertEqual(len(lines), 1, lines)
                self.assertRegex(lines[0], rf"^h1 {rid} return tech-lead \S+ OPENED ")
                self.assertEqual(self.get(rid)["status"], "in_review" if recorded else "tested")
                self.assertEqual("301" in self.open_prs(), recorded)

    def test_pr_view_mismatch(self):
        for rid, view, code, why in (("ENG-1", {"draft": False}, 0, "PR is not a draft"),
                                     ("ENG-2", {"state": "closed"}, 0, "PR state CLOSED"),
                                     ("ENG-3", {"head": {"ref": "b", "sha": "2" * 40}}, 0, f"PR head {'2' * 40}"),
                                     ("ENG-4", {}, 1, "gh api pulls/301: exit 1")):
            with self.case([rid], rid):
                tip = self.make_tested(rid)
                self.gh_cfg.update(view=view, view_code=code)
                self.pass_suite()
                self.opened_reply(rid)
                p = self.run_driver()
                self.assertEqual(p.returncode, 10)
                self.assertRegex(self.handoff()[0], rf"^h1 {rid} error tech-lead \S+ OPENED #301 {tip}: {why}$")
                self.assert_tested_no_pr(rid)

    def test_checkpoint_write_fails(self):
        script = self.logging_plugin()
        tip = self.make_tested()
        self.pass_suite()
        before = self.cp_text()
        self.opened_reply(run=f" && chmod a-w {self.s.project}")
        self.addCleanup(os.chmod, self.s.project, 0o755)
        p = self.run_driver(script=script)
        os.chmod(self.s.project, 0o755)
        self.assertEqual(self.cp_text(), before)
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertRegex(self.err, rf"issue: ENG-7 #301 {tip}: checkpoint.json")
        self.assertRegex(self.handoff()[0], rf"^h1 ENG-7 error tech-lead \S+ OPENED #301 {tip}: checkpoint.json")
        self.assertEqual(self.logged("graph-set"), [])
        self.assertEqual(self.logged("co-task"), [])

    def test_graph_set_fails_after_entry(self):
        script = self.logging_plugin(graph_body="if 'status=in_review' in sys.argv[1:]: sys.exit(1)")
        tip = self.make_tested()
        self.pass_suite()
        self.opened_reply()
        p = self.run_driver(script=script)
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.open_prs(), {"301": {"headSha": tip}})
        self.assertRegex(self.handoff()[0], rf"^h1 ENG-7 error tech-lead \S+ OPENED #301 {tip}: graph set")
        self.assertEqual(self.logged("co-task"), [])

    def test_checkout_after_open_fails(self):
        for rid, body, why in (("ENG-1", "exit 1", "checkout.py task exit 1"),
                               ("ENG-2", f"echo reused /x {'3' * 40}; exit 0", f"checkout.py task printed tip {'3' * 40}")):
            with self.case([rid], body):
                script = self.logging_plugin(checkout_task=body)
                tip = self.make_tested(rid)
                self.pass_suite()
                self.opened_reply(rid)
                p = self.run_driver(script=script)
                self.assertEqual(p.returncode, 10)
                self.assertRegex(self.err, rf"issue: {rid} #301 {tip}: {why}")
                self.assertRegex(self.handoff()[0], rf"^h1 {rid} error tech-lead \S+ OPENED #301 {tip}: {why}")
                row = self.get(rid)
                self.assertEqual((row["status"], row["pr"]), ("in_review", "301"))
                self.assertEqual(self.open_prs(), {"301": {"headSha": tip}})
                self.assertEqual(self.checks_reads(), 0)

    def test_tech_lead_never_rerun(self):
        for rid, entry, code in (("ENG-1", {"report": opened("ENG-1 301 {branchTip} new"), "is_error": True}, 10),
                                 ("ENG-2", {"report": None}, 10),
                                 ("ENG-3", {"report": None, "result": LIMIT_TEXT}, 1)):
            with self.case([rid], entry):
                self.make_tested(rid)
                self.pass_suite()
                self.reply("tech-lead", entry, opened(f"{rid} 301 {{branchTip}} new"))
                p = self.run_driver()
                self.assertEqual(len(self.calls("tech-lead", rid)), 1)
                self.assertEqual(p.returncode, code, self.out + self.err)
                errors = [ln for ln in self.handoff() if f" {rid} error tech-lead " in ln]
                self.assertEqual(len(errors), 1, self.handoff())
                self.assertIn("PR state unknown", errors[0])
                self.assert_tested_no_pr(rid)
                self.assertEqual(self.checks_reads(), 0)
                if code == 1:
                    self.assertEqual(self.field("reason"), "usage-limit")

    # -- tested code saved on origin --

    def on_origin(self, branch="eng-7-add-widget"):
        return self.s.git("ls-remote", self.s.origin, f"refs/heads/{branch}").split()[:1]

    def test_tested_code_is_saved_and_picked_up_by_another_machine(self):
        self.repo_md(push="true")
        old = self.make_tested(risk="high")
        self.reply("simplify", {"report": self.NO_CHANGE, "run": self.TRIM})
        self.reply("suite", suite_fail("environmental"))
        self.run_driver()
        tip = self.get()["branchTip"]
        self.assertNotEqual(tip, old)
        self.assertEqual(self.on_origin(), [tip])
        self.assertIn("saved ENG-7 on origin/eng-7-add-widget", self.err)
        self.clear_handoff()
        shutil.rmtree(os.path.join(self.s.factory, "worktrees", "eng-7-add-widget"))
        self.reply("suite", suite_fail("environmental"))
        self.run_driver()
        self.assertEqual(self.checkout_tip(), self.get()["branchTip"])
        self.assertEqual(len(self.calls("suite")), 2)

    def test_only_tested_code_without_a_pr_is_saved(self):
        self.repo_md(push="true")
        self.make_tested("ENG-1", pr="12")
        self.checkpoint2({"openPRs": {"12": {"headSha": "abc"}}})
        self.make_tested("ENG-2")
        self.reply("suite", suite_fail("impl-defect", "ENG-2", ["- [ ] t.py:1 - fix"]))
        self.run_driver()
        self.assertEqual((self.get("ENG-1")["status"], self.get("ENG-2")["status"]), ("tested", "rework"))
        self.assertEqual(self.on_origin("eng-1-add-widget") + self.on_origin("eng-2-add-widget"), [])

    def test_not_saved_without_push_state(self):
        self.make_tested()
        self.run_driver()
        self.assertEqual(self.on_origin(), [])

    def test_a_failed_save_is_an_issue(self):
        self.repo_md(push="true")
        self.make_tested()
        self.s.git("remote", "set-url", "--push", "origin", os.path.join(self.s.root, "missing.git"),
                   cwd=os.path.join(self.s.factory, "worktrees", "eng-7-add-widget"))
        self.reply("suite", suite_fail("environmental"))
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertRegex(self.err, r"issue: ENG-7 code push failed \(exit \d+\)")
        self.assertEqual(self.get()["status"], "tested")

    # -- CI wait and auto-merge --

    def test_ci_fails(self):
        self.make_tested()
        self.gh_cfg["checks"] = "fail"
        self.pass_suite()
        self.opened_reply()
        p = self.run_driver()
        self.assertEqual(p.returncode, 10)
        self.assertEqual(self.handoff(), ["h1 ENG-7 ci babysitter - 1 #301"])
        self.assertEqual(self.get()["status"], "in_review")

    def test_ci_timeout_kills_gh(self):
        self.make_tested()
        self.gh_cfg["checks_sleep"] = 60
        self.pass_suite()
        self.opened_reply()
        p = self.run_driver(env={"CODE_FACTORY_DRIVER_CI_TIMEOUT": "2"})
        self.assertEqual(p.returncode, 10)
        self.assertEqual(self.handoff(), ["h1 ENG-7 ci babysitter - 124 #301"])
        pid = int(self.read(os.path.join(self.stub_dir, "gh-checks.pid")))
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_ci_wait_gets_the_factory_and_its_config_exit_is_an_error_item(self):
        for rid, code, item in (("ENG-1", 0, None),
                                ("ENG-2", 5, r"^h1 ENG-2 error - - 5 #301: autoMerge\.requiredChecks "),
                                ("ENG-3", 8, r"^h1 ENG-3 ci babysitter - 8 #301$")):
            with self.case([rid], code):
                script = self.fake_plugin("ci-wait.py", 'import os, sys\n'
                                          'with open(os.path.join(os.environ["STUB_DIR"], "ci-wait-args"), "w") as f:\n'
                                          '    f.write("".join(a + "\\n" for a in sys.argv[1:]))\n'
                                          f'sys.exit({code})\n')
                self.make_tested(rid)
                self.pass_suite()
                self.opened_reply(rid)
                p = self.run_driver(script=script)
                self.assertEqual(self.logged("ci-wait-args"), ["github.com/owner/name", "301", "--factory", self.s.factory])
                if item is None:
                    self.assertEqual(p.returncode, 0, self.out + self.err)
                    self.assertIn("ci 301: green", self.err)
                else:
                    self.assertEqual(p.returncode, 10, self.out + self.err)
                    self.assertEqual(len(self.handoff()), 1, self.handoff())
                    self.assertRegex(self.handoff()[0], item)

    def test_dry_run(self):
        self.make_tested()
        self.commit_state()
        head = self.s.git("rev-parse", "HEAD", cwd=self.s.factory)
        before = self.cp_text()
        p = self.run_driver("--dry-run")
        self.assertEqual(self.calls(), [])
        self.assertEqual(p.returncode, 0, self.err)
        self.assertEqual([ln for ln in self.out.splitlines() if ln.startswith("plan:")],
                         ["plan: batch suite ENG-7 (haiku)"])
        self.assertTrue(self.state_clean())
        self.assertEqual((self.run_logs(), self.cp_text(), self.s.git("rev-parse", "HEAD", cwd=self.s.factory)),
                         ([], before, head))


MERGE_GH = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
sys.path.insert(0, TESTS_DIR)
import ghstub
d = os.environ["STUB_DIR"]
a = sys.argv[1:]
with open(os.path.join(d, "gh.log"), "a") as f:
    f.write(" ".join(a) + "\\n")
path = os.path.join(d, "prs.json")
prs = json.load(open(path))
url = next((x for x in a if x.startswith("repos/")), "")
parts = url.split("?")[0].split("/")
n = parts[4] if len(parts) > 4 and parts[3] == "pulls" else None
if url.endswith("/ccr/ready_for_review"):
    prs[n]["draft"] = False
elif url.endswith("/merge"):
    if prs[n].get("refuse"):
        sys.exit("gh: Pull Request is not mergeable (HTTP 405)")
    prs[n].update(state="closed", merged=True, merged_at="2027-01-01T00:00:00Z")
    code = open(os.path.join(d, "code-dir")).read()
    for args in (["commit", "-q", "--allow-empty", "-m", "merge " + n], ["push", "-q", "origin", "HEAD:main"]):
        subprocess.run(["git", "-C", code, *args], check=True)
elif n:
    print(json.dumps(prs[n]))
elif "/pulls?" in url:
    print(json.dumps(list(prs.values())))
else:
    counts = os.path.join(d, "check-reads")
    if "/check-runs" in url:
        open(counts, "a").write("x")
    bucket = "pass"
    for k, pr in prs.items():
        if pr["head"]["sha"] in url:
            bucket = pr.get("checks", "pass")
    checks = ghstub.rest_checks([{"name": "ci", "workflow": "", "bucket": bucket}])
    print(json.dumps(next(body for part, body in checks.items() if part in url)))
with open(path, "w") as f:
    json.dump(prs, f)
'''.replace("TESTS_DIR", repr(os.path.dirname(os.path.abspath(__file__))))


class AutoMergeTest(FakePluginCase):
    """autoMerge.maxMergeRisk is set: the driver merges what qualifies, with the real merge and reconcile scripts."""

    def setUp(self):
        super().setUp()
        self.prs = {}
        stub = os.path.join(self.s.root, "bin", "gh")
        self.write(stub, MERGE_GH)
        self.write(os.path.join(self.stub_dir, "code-dir"), self.s.code)
        os.chmod(stub, 0o755)
        self.auto("medium")
        self.reply("suite", SUITE_PASS)

    def auto(self, risk, **fields):
        path = os.path.join(self.s.factory, "REPO.md")
        text = re.sub(r"(?m)^babysit:.*$", "babysit: false", self.read(path))
        for k, v in dict(fields, maxMergeRisk=risk).items():
            text, n = re.subn(rf"(?m)^  {k}:.*$", f"  {k}: {v}", text)
            self.assertEqual(n, 1, k)
        self.write(path, text)

    def pr(self, n, tip, risk="low", **kw):
        body = f"## Summary\nA widget.\n\n## Merge risk\n**{risk}** - small\n"
        self.prs[str(n)] = dict(ghstub.rest_pr(number=n, sha=tip, title="feat: widget", body=body), **kw)

    def tested(self, rid="ENG-7", n=301, risk="low", view=None, **kw):
        """A tested row whose tech-lead opens PR n."""
        tip = self.built_row(rid, status="tested", **kw)
        self.pr(n, tip, risk, **(view or {}))
        push = f"git push -q \"$(git remote get-url origin)\" HEAD:refs/heads/eng-{rid.split('-')[1]}-add-widget"
        self.reply(f"tech-lead {rid}", {"report": opened(f"{rid} {n} {{branchTip}} new"), "run": push})
        return tip

    def waiting_pr(self, rid="ENG-7", n=301, **kw):
        """A PR an earlier pass opened and left with an auto-merge line."""
        tip = self.built_row(rid, status="in_review", pr=str(n), **kw)
        self.pr(n, tip)
        self.checkpoint({"openPRs": {str(n): {"headSha": tip}}})
        self.write(os.path.join(self.s.project, "reports", "driver-handoff.md"), f"h1 {rid} auto-merge - - - #{n}\n")
        return tip

    def decide(self, *lines):
        path = os.path.join(self.s.project, "PROJECT.md")
        self.write(path, self.read(path).split("## Decisions\n")[0] + "## Decisions\n\n" + "".join(f"{x}\n" for x in lines))

    def run_driver(self, *args, env=None, **kw):
        self.write(os.path.join(self.stub_dir, "prs.json"), json.dumps(self.prs))
        env = {"CLAUDE_CODE_REMOTE": "true", "CODE_FACTORY_DRIVER_RECHECK": "0", **(env or {})}
        return super().run_driver(*args, env=env, **kw)

    def merges(self):
        log = os.path.join(self.stub_dir, "gh.log")
        return re.findall(r"pulls/(\d+)/merge\b", self.read(log)) if os.path.exists(log) else []

    def merge_calls(self):
        return [x for x in self.read(os.path.join(self.stub_dir, "gh.log")).splitlines() if "/merge " in x + " "]

    def open_prs(self):
        return json.loads(self.read(os.path.join(self.s.project, "checkpoint.json")))["openPRs"]

    def assert_left(self, why, rid="ENG-7", n=301):
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.merges(), [])
        self.assertRegex(self.err, rf"not merged #{n}: {why}")
        self.assertNotIn("needs-you:", self.err)
        self.assertEqual(self.get(rid)["status"], "in_review")
        self.assertEqual(self.handoff(), [f"h1 {rid} auto-merge - - - #{n}"])
        self.assertTrue(self.state_clean())

    def test_a_tested_ticket_is_merged_and_recorded_with_no_manager(self):
        tip = self.tested()
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(self.field("headline"), "ENG-7 integrated")
        self.assertEqual(self.merges(), ["301"])
        self.assertIn(f"sha={tip}", self.merge_calls()[0])
        self.assertIn("merge_method=squash", self.merge_calls()[0])
        self.assertIn(f"merged #301 at {tip}", self.err)
        self.assertEqual(self.open_prs(), {})
        self.assertEqual(self.handoff(), ["h1 ENG-7 merged - - - #301"])
        self.assertTrue(self.state_clean())
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual(self.merges(), ["301"])

    def test_every_pr_of_the_pass_is_merged_and_recorded_once(self):
        self.tested("ENG-7", 301)
        self.tested("ENG-8", 302)
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(self.merges(), ["301", "302"])
        self.assertEqual(self.field("headline"), "ENG-7 integrated; ENG-8 integrated")
        self.assertEqual(self.open_prs(), {})

    def test_one_declined_pr_does_not_stop_the_next(self):
        self.tested("ENG-7", 301, risk="high")
        self.tested("ENG-8", 302)
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.merges(), ["302"])
        self.assertEqual(list(self.open_prs()), ["301"])
        self.assertEqual(self.get("ENG-7")["status"], "in_review")
        self.assertEqual(sorted(x.split(" ", 1)[1] for x in self.handoff()),
                         ["ENG-7 auto-merge - - - #301", "ENG-8 merged - - - #302"])
        self.assertIn(BASE_MOVED, self.field("reason"))

    def test_unset_max_merge_risk_merges_nothing(self):
        self.auto('""')
        self.tested()
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual((self.merges(), self.handoff()), ([], []))

    def test_risk_above_the_maximum(self):
        self.tested(risk="high")
        self.assert_left("risk ")

    def test_failed_checks_are_asked_twice(self):
        self.tested(view={"checks": "fail"})
        self.assert_left("checks-failed ")
        self.assertEqual(len(self.read(os.path.join(self.stub_dir, "check-reads"))), 2)

    def test_checks_are_not_read_when_not_required(self):
        self.auto("medium", requireChecks="false")
        self.tested(view={"checks": "fail"})
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual(self.merges(), ["301"])
        self.assertFalse(os.path.exists(os.path.join(self.stub_dir, "check-reads")))

    def test_pending_checks_end_at_the_bound(self):
        self.tested(view={"checks": "pending"})
        p = self.run_driver(env={"CODE_FACTORY_DRIVER_CI_TIMEOUT": "1"})
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertIn("not merged #301: checks-pending", self.err)
        self.assertEqual(self.merges(), [])

    def test_github_refuses_the_merge(self):
        self.tested(view={"refuse": True})
        p = self.run_driver()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertIn("not merged #301: declined #301 merge-failed: merge: gh: Pull Request is not mergeable", self.err)
        self.assertEqual(self.merges(), ["301"])
        self.assertEqual(self.handoff(), ["h1 ENG-7 auto-merge - - - #301"])
        self.assertEqual(self.get()["status"], "in_review")

    def test_a_lost_lock_ends_the_merging(self):
        script = self.fake_plugin("merge.py", "import sys\n"
                                  "if sys.argv[1] == 'qualify': print('qualified #%s abcdef1' % sys.argv[3])\n"
                                  "else: print('stopped #%s: lock lost' % sys.argv[3]); sys.exit(5)\n")
        self.tested("ENG-7", 301)
        self.tested("ENG-8", 302)
        self.assertEqual(self.run_driver(script=script).returncode, 10)
        for n in (301, 302):
            self.assertIn(f"not merged #{n}: stopped #301: lock lost", self.err)

    def test_on_merge_work_is_left_to_the_manager(self):
        self.tested()
        path = os.path.join(self.s.project, self.get()["ticket"])
        self.write(path, self.read(path).replace("- **On merge**: none", "- **On merge**: none. Owner sets a key first"))
        self.assert_left("it needs a manager once merged")

    def test_owner_holds(self):
        """Each item leaves the PR; a hold on another task or milestone does not."""
        mod = load_module()
        ps = mod.Pass(self.s.project)
        for item, held in (("- merge hold ENG-7: check the preview first", True),
                           ("- **merge hold M1**: until the owner looks", True),
                           ("- merge hold: nothing until Monday", True),
                           ("- The PR for the number corrections\n  is never auto-merged (owner)", True),
                           ("- Other things are never merged, ENG-9 included", True),
                           ("- merge hold ENG-8, M2: later", False),
                           ("- Widgets are blue; emergency colors are red", False),
                           ("<!-- merge nothing -->", False)):
            with self.subTest(item):
                self.decide(item)
                self.assertEqual(bool(ps.owner_hold("ENG-7", "M1")), held)
        self.decide()
        ps.asked = {"M1"}
        self.assertTrue(ps.owner_hold("ENG-7", "M1"))
        self.assertIsNone(ps.owner_hold("ENG-7", "M2"))

    def test_a_held_pr_merges_once_the_hold_is_gone(self):
        self.tested()
        self.decide("- merge hold ENG-7: check the preview first")
        self.assert_left("PROJECT.md Decisions: merge hold ENG-7: check the preview first")
        self.decide()
        self.assertEqual(self.run_driver().returncode, 0, self.out + self.err)
        self.assertEqual(self.merges(), ["301"])

    def test_an_open_board_question_holds(self):
        self.tested()
        self.write(os.path.join(self.s.project, "QUESTIONS.md"), "\n\nnext: Q2\n\n## Q1: q\nkind: decision\nblocks: M1\n")
        self.assert_left("a question on the board")

    def test_a_pr_left_by_an_earlier_pass_merges_before_the_work_that_waits_on_it(self):
        self.waiting_pr()
        self.row("ENG-8", status="spec_ready", dependsOn="ENG-7")
        self.run_driver()
        self.assertEqual(self.merges(), ["301"])
        self.assertEqual(len(self.calls("implementer", "ENG-8")), 1, self.err)
        self.assertEqual([x.split()[2] for x in self.handoff()], ["merged", "return"])

    def test_the_ticket_steps_alone_merge_nothing(self):
        self.waiting_pr()
        self.run_driver("--tickets")
        self.run_driver("--dry-run")
        self.assertEqual(self.merges(), [])
        self.assertEqual(self.handoff(), ["h1 ENG-7 auto-merge - - - #301"])


def load_module():
    spec = importlib.util.spec_from_file_location("run_pass", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_pass"] = mod
    spec.loader.exec_module(mod)
    return mod


FIXED_CLOCK = """
import datetime, importlib.util, sys
spec = importlib.util.spec_from_file_location("run_pass", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
sys.modules["run_pass"] = mod
spec.loader.exec_module(mod)
fixed = datetime.datetime(2026, 11, 28, 10, 15, 30)
mod.Pass.now = lambda self, fmt="%H:%M": fixed.strftime(fmt)
sys.exit(mod.main(sys.argv[2:]))
"""


class LogNameTest(RunPassCase):
    STAMP = "20261128-101530"

    def setUp(self):
        super().setUp()
        self.row(status="draft", risk="low")
        self.reports = os.path.join(self.s.project, "reports")
        os.makedirs(self.reports, exist_ok=True)
        self.wrapper = os.path.join(self.s.root, "fixed_clock.py")
        self.write(self.wrapper, FIXED_CLOCK)

    def run_fixed(self):
        self.commit_state()
        self.write(os.path.join(self.stub_dir, "table.json"), json.dumps(self.table))
        p = subprocess.run([sys.executable, self.wrapper, SCRIPT, self.s.project],
                           env=dict(self.s.env, STUB_DIR=self.stub_dir), capture_output=True, text=True, timeout=180)
        self.out, self.err = p.stdout, p.stderr
        return p

    def taken(self, *names):
        for name in names:
            self.write(os.path.join(self.reports, name), f"taken {name}\n")

    def test_name_has_seconds(self):
        self.run_driver()
        self.assertEqual(len(self.run_logs()), 1)
        self.assertRegex(self.run_logs()[0], r"^run-\d{8}-\d{6}\.md$")

    def test_taken_name_is_not_appended_to(self):
        self.taken(f"run-{self.STAMP}.md")
        p = self.run_fixed()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.read(os.path.join(self.reports, f"run-{self.STAMP}.md")),
                         f"taken run-{self.STAMP}.md\n")
        self.assertEqual(self.run_logs(), [f"run-{self.STAMP}.md", f"run-{self.STAMP}_01.md"])
        self.assertTrue(self.read(os.path.join(self.reports, f"run-{self.STAMP}_01.md")).startswith("mode: run"))

    def test_taken_suffix_moves_to_the_next(self):
        self.taken(f"run-{self.STAMP}.md", f"run-{self.STAMP}_01.md")
        p = self.run_fixed()
        self.assertEqual(p.returncode, 10, self.out + self.err)
        self.assertEqual(self.read(os.path.join(self.reports, f"run-{self.STAMP}_01.md")),
                         f"taken run-{self.STAMP}_01.md\n")
        self.assertTrue(self.read(os.path.join(self.reports, f"run-{self.STAMP}_02.md")).startswith("mode: run"))

    def test_every_name_taken_is_a_driver_error(self):
        names = [f"run-{self.STAMP}.md"] + [f"run-{self.STAMP}_{n:02d}.md" for n in range(1, 100)]
        self.taken(*names)
        p = self.run_fixed()
        self.assertEqual(p.returncode, 1, self.out + self.err)
        self.assertEqual(self.field("result"), "error")
        self.assertIn("driver error", self.field("reason"))
        self.assertEqual(self.run_logs(), sorted(names))
        for name in names:
            self.assertEqual(self.read(os.path.join(self.reports, name)), f"taken {name}\n")

    def test_names_sort_by_second_then_counter(self):
        m = load_module()
        plain, suffixed, later = m.log_name(self.STAMP), m.log_name(self.STAMP, 1), m.log_name("20261128-101531")
        self.assertEqual(sorted([later, suffixed, plain]), [plain, suffixed, later])
        self.assertEqual(m.log_name(self.STAMP, 12), f"run-{self.STAMP}_12.md")


class ConfigTest(RunPassCase):
    def test_models_forms(self):
        self.row(status="draft")
        good = ["models: {}", "models: {implementer: haiku}", "models: {review: {high: sonnet}}",
                "models:\n  review: sonnet\n  implementer: {high: sonnet}\n"]
        bad = ["models: {review: {high: {x: y}}}", "models:\n    review: sonnet\n"]
        path = os.path.join(self.s.factory, "REPO.md")
        original = self.read(path)
        for m in good + bad:
            with self.subTest(m):
                self.write(path, original)
                self.repo_md(models=m)
                p = self.run_driver("--dry-run")
                if m in good:
                    self.assertEqual(p.returncode, 0, self.out + self.err)
                else:
                    self.assertEqual(p.returncode, 10)
                    self.assertEqual(self.field("reason"), "config models")

    def test_unexpected_config_exception(self):
        mod = load_module()
        buf = io.StringIO()
        with mock.patch.dict(os.environ, self.s.env, clear=True), \
                mock.patch.object(mod.Pass, "read_config", side_effect=RuntimeError("boom")), \
                contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = mod.main([self.s.project])
        self.assertEqual(rc, 1)
        out = buf.getvalue()
        self.assertIn("result: error", out)
        self.assertIn("changed: no", out)
        self.assertRegex(out, r"(?m)^reason: driver error at config: RuntimeError: boom$")
        self.assertEqual(self.run_logs(), [])


class ModelTableTest(unittest.TestCase):
    ROWS = [
        (("implementer", "low"), {}, ("sonnet", False)),
        (("implementer", "standard"), {}, ("sonnet", False)),
        (("implementer", "high"), {}, ("opus", False)),
        (("implementer", "standard"), {"rework_text": False}, ("opus", False)),
        (("implementer", "standard"), {"rework_text": True}, ("sonnet", False)),
        (("docs", "high"), {}, ("opus", False)),
        (("review", "low"), {}, ("sonnet", False)),
        (("review", "standard"), {}, ("opus", False)),
        (("review", "high"), {"delta_text": True}, ("sonnet", False)),
        (("spec-gate", "high"), {}, ("sonnet", False)),
        (("acceptance-test", "high"), {}, ("sonnet", False)),
        (("ticket", "standard"), {"respec": "mechanical"}, ("sonnet", False)),
        (("ticket", "standard"), {}, ("opus", False)),
        (("implementer", "high", {"implementer": "haiku"}), {}, ("haiku", True)),
        (("review", "high", {"review": {"high": "sonnet"}}), {}, ("sonnet", True)),
        (("review", "standard", {"review": {"high": "sonnet"}}), {}, ("opus", False)),
    ]

    def test_table(self):
        cm = load_module().choose_model
        for args, kwargs, expected in self.ROWS:
            with self.subTest(args=args, kwargs=kwargs):
                self.assertEqual(cm(*args, **kwargs), expected)


if __name__ == "__main__":
    unittest.main()

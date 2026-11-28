"""Acceptance cases for scripts/run-pass.py, on a scratch factory with a stub claude."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "run-pass.py")
HANDOFF_LINE = re.compile(r"^h\d+ \S+ (return|error|state|ci|auto-merge) \S+ \S+ \S+ \S.*$")

STUB = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys, time
argv = sys.argv[1:]
prompt = argv[argv.index("-p") + 1]
agent = argv[argv.index("--agent") + 1].split(":", 1)[1]
model = argv[argv.index("--model") + 1]
rid = re.search(r"^Ticket (\S+):", prompt, re.M).group(1)
report = re.search(r"Your report at (\S+) is", prompt).group(1)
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
if e.get("barrier"):
    open(os.path.join(d, "arrive-" + rid), "w").close()
    while len([f for f in os.listdir(d) if f.startswith("arrive-")]) < e["barrier"]:
        time.sleep(0.05)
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
       "drive_pass": os.environ.get("CODE_FACTORY_DRIVE_PASS"), "prompt": prompt}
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
        self.table = {"implementer": [{"report": BLOCKED}]}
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
        self.s.run("scripts/checkout.sh", "task", self.s.project, name, "origin/main", check=True)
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

    def get(self, rid="ENG-7"):
        out = self.s.run("scripts/graph.sh", os.path.join(self.s.project, "TASK-GRAPH.md"), "get", rid,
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
        return lines

    def state_clean(self):
        return self.s.git("status", "--porcelain", cwd=self.s.factory) == ""

    def run_logs(self):
        d = os.path.join(self.s.project, "reports")
        return sorted(f for f in os.listdir(d) if f.startswith("run-"))

    def ticket_of(self, rid="ENG-7"):
        return self.read(os.path.join(self.s.project, self.get(rid)["ticket"]))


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

    def test_answered_board_item(self):
        self.write(os.path.join(self.s.project, "QUESTIONS.md"),
                   "\n\nnext: Q2\n\n## Q1: q\nkind: decision\nanswered: 2026-11-18T00:00Z test\n\n### Answer\nyes\n")
        self.assert_refused("answered board item Q1")

    def test_backlog_item_not_milestone(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "# Backlog\n\n- (milestone) fine\n- an idea\n")
        self.assert_refused("backlog")

    def test_backlog_tagged_standalone(self):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "- (standalone bug) broken (milestone)\n")
        self.assert_refused("backlog")

    def test_base_moved(self):
        self.s.commit(self.s.code, "new.txt", "x\n", "moved")
        self.s.git("push", "-q", "origin", "main")
        self.assert_refused("moved since lastBaseSha")

    def test_pr_reads(self):
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}})
        for gh, reason in [({"stdout": '{"isDraft":false,"state":"OPEN"}'}, "PR #12"),
                           ({"stdout": '{"isDraft":true,"state":"MERGED"}'}, "PR #12"),
                           ({"code": 1}, "read failed")]:
            with self.subTest(gh=gh):
                self.s.stub_gh(**gh)
                self.assert_refused(reason)

    def test_open_draft_pr_passes(self):
        self.checkpoint({"openPRs": {"12": {"headSha": "abc"}}})
        self.s.stub_gh(stdout='{"isDraft":true,"state":"OPEN"}')
        self.run_driver()
        self.assertIn("pick: run (driver)", self.err)

    def test_side_states(self):
        for st in ("blocked", "bounced", "in_progress"):
            with self.subTest(st):
                self.s.add_row(id=f"ENG-{st}", title="t", milestone="M1", status=st)
                self.assert_refused(f"row ENG-{st} {st}")
                self.s.run("scripts/graph.sh", os.path.join(self.s.project, "TASK-GRAPH.md"), "set",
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
        for args in ([], ["--max-parallel", "0"], ["--bogus"]):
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

    def test_mechanical_gaps_respec_on_sonnet(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("name the flag [mechanical]"))
        self.reply("ticket", WRITTEN.format(risk="standard"))
        p = self.run_driver()
        self.assertEqual(p.returncode, 0, self.out + self.err)
        self.assertEqual(self.calls("ticket")[0]["model"], "sonnet")
        self.assertEqual(self.get()["status"], "needs_spec")
        self.assertIn(self.calls("spec-gate")[0]["report"], self.calls("ticket")[0]["prompt"])

    def test_unmarked_gap_respec_on_opus(self):
        self.row(status="draft")
        self.reply("spec-gate", needs_spec("name the flag [mechanical]", "which order?"))
        self.reply("ticket", WRITTEN.format(risk="standard"))
        self.run_driver()
        self.assertEqual(self.calls("ticket")[0]["model"], "opus")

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
        self.run_driver()
        got = {c["id"]: c["model"] for c in self.calls("implementer")}
        self.assertEqual(got, {"ENG-1": "opus", "ENG-2": "sonnet", "ENG-3": "opus"})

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
        self.assertEqual(self.handoff(), ["h1 ENG-7 state - - - tested, awaiting Batch gate"])
        self.assertEqual(self.calls("review")[0]["model"], "opus")
        self.assertIn("Risk: standard", self.calls("review")[0]["prompt"])

    def test_skips(self):
        self.built_row("ENG-1", risk="low")
        self.built_row("ENG-2", ttype="Chore", milestone="none")
        self.reply("review", APPROVE)
        self.run_driver()
        self.assertEqual(self.calls("acceptance-test"), [])
        self.assertIn("acceptance-test ENG-1: skipped (low risk)", self.err)
        self.assertIn("acceptance-test ENG-2: skipped (Chore)", self.err)
        self.assertEqual(self.calls("review", "ENG-1")[0]["model"], "sonnet")
        for rid in ("ENG-1", "ENG-2"):
            self.assertEqual(self.get(rid)["status"], "tested")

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

    def test_graph_failure(self):
        script = self.fake_plugin("graph.sh", '#!/usr/bin/env bash\n'
                                  'if [[ " $* " == *" status=needs_review "* ]]; then exit 1; fi\n'
                                  'exec bash REAL "$@"\n')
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
        self.assertEqual(self.s.run("scripts/lock.sh", "status", self.s.project).stdout.strip(), "")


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
        self.reply("spec-gate", {"report": READY, "sleep": 1})
        self.run_driver("--max-parallel", "2")
        spans = [(c["start"], c["end"]) for c in self.calls("spec-gate")]
        self.assertEqual(len(spans), 4)
        for t, _ in spans:
            self.assertLessEqual(sum(1 for s, e in spans if s <= t < e), 2)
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
        self.s.run("scripts/graph.sh", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-7",
                   "status=superseded", check=True)
        self.row("ENG-8", status="draft")
        self.run_driver(env={"CODE_FACTORY_DRIVE_CLAUDE_ARGS": '["--foo", "bar"]'})
        c = self.calls("spec-gate", "ENG-8")[0]
        self.assertEqual(c["argv"][-2:], ["--foo", "bar"])
        self.assertNotIn("--plugin-dir", c["argv"])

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
        self.s.run("scripts/lock.sh", "acquire", self.s.project, "run", env={"CODE_FACTORY_LOCK_OWNER": "other"},
                   check=True)
        p = self.run_driver()
        self.assertEqual(p.returncode, 1)
        self.assertIn("lock held", self.field("reason"))
        self.assertEqual(self.calls(), [])
        self.run_driver(env={"CODE_FACTORY_DRIVE_PASS": "1"})
        self.assertIn("pick: run (driver)", self.err)

    def test_session_lock_refused_and_kept(self):
        self.s.run("scripts/lock.sh", "acquire", self.s.project, "run", check=True)
        p = self.run_driver()
        self.assertEqual(p.returncode, 1, self.out + self.err)
        self.assertIn("lock held", self.field("reason"))
        self.assertEqual(self.calls(), [])
        held = json.loads(self.s.run("scripts/lock.sh", "status", self.s.project).stdout)
        self.assertEqual(held["owner"], "acceptance-session")

    def test_owner_not_session_id(self):
        self.reply("spec-gate", {"report": READY,
                                 "run": f"bash {PLUGIN_ROOT}/scripts/lock.sh status {self.s.project}"})
        self.run_driver()
        held = json.loads(self.calls()[0]["ran"])
        self.assertTrue(held["owner"].startswith("run-pass-"), held)
        self.assertEqual(self.s.run("scripts/lock.sh", "status", self.s.project).stdout.strip(), "")

    def test_explicit_owner_used(self):
        self.reply("spec-gate", {"report": READY,
                                 "run": f"bash {PLUGIN_ROOT}/scripts/lock.sh status {self.s.project}"})
        self.run_driver(env={"CODE_FACTORY_LOCK_OWNER": "chosen"})
        self.assertEqual(json.loads(self.calls()[0]["ran"])["owner"], "chosen")

    def test_lock_renewed_and_released(self):
        self.reply("spec-gate", {"report": READY, "sleep": 7,
                                 "run": f"bash {PLUGIN_ROOT}/scripts/lock.sh status {self.s.project}"})
        self.run_driver(env={"CODE_FACTORY_LOCK_LEASE": "3"})
        self.assertIn("acceptance-session", self.calls()[0]["ran"])
        self.assertEqual(self.s.run("scripts/lock.sh", "status", self.s.project).stdout.strip(), "")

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
        (("ticket", "standard"), {"mechanical_only": True}, ("sonnet", False)),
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

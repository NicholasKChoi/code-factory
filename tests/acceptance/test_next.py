import itertools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

from fixture import PLUGIN_ROOT, ScratchCase

A = "a1b2c3d" + "4" * 33
B = "b" * 40
C = "c" * 40
LOG = "run-20261128-090000.md"


def scanners_off(factory):
    path = os.path.join(factory, "REPO.md")
    with open(path) as f:
        text = f.read()
    for scanner in ("docs", "standalone", "milestone"):
        text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', r'\1 ""', text, count=1)
    with open(path, "w") as f:
        f.write(text)


class NextTest(ScratchCase):
    def setUp(self):
        super().setUp()
        scanners_off(self.s.factory)

    def pick(self, env=None):
        done = self.s.run("scripts/next.py", self.s.project, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return dict(line.split(": ", 1) for line in done.stdout.splitlines())

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)

    def backlog(self, text):
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "# Backlog\n\n" + text)

    def checkpoint(self, data):
        self.write(os.path.join(self.s.project, "checkpoint.json"), json.dumps(data))

    def test_nothing_continues(self):
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("continue", "no"))

    def test_tagged_backlog_item_forces_run(self):
        self.backlog("- (standalone bug) Priority: low. something breaks.\n- untagged idea\n")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"))

    def test_tag_after_other_text_in_first_line_counts(self):
        for text, want in (
            ("- [follow-up ENG-12] (standalone bug) broken\n", "run"),
            ("- see page (debug) blank\n", "debug item"),
        ):
            with self.subTest(text=text):
                self.backlog(text)
                got = self.pick()
                self.assertEqual((got["pick"], got["forced"]), (want, "yes"))

    def test_tag_off_the_first_line_or_bullet_is_not_an_item(self):
        for text in (
            "- idea\n  (standalone bug) continued\n",
            "- idea\n  (debug) continued\n",
            "(standalone bug) no bullet\n",
            "(debug) no bullet\n",
        ):
            with self.subTest(text=text):
                self.backlog(text)
                self.assertEqual(self.pick()["pick"], "continue")

    def test_lean_reads_a_non_leading_tag(self):
        self.backlog("- [follow-up ENG-12] (standalone bug) broken\n")
        self.assertEqual(self.lean()["pick"], "run")
        self.backlog("- see page (debug) blank\n")
        got = self.lean()
        self.assertEqual(got["pick"], "drained")
        self.assertIn("lean defers the (debug) item", got["why"])

    def test_each_tagged_bullet_counts_once_and_skips_unknown_parentheses(self):
        self.backlog(
            "- [follow-up ENG-12] (docs) update (standalone bug) wording\n"
            "- note (maybe) later (standalone chore)\n"
            "- trailing (standalone chore)\n"
            "- see page (docs) update\n"
            "- note (maybe) only\n"
        )
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"))
        self.assertIn("4 tagged", got["why"])

    def test_untagged_item_alone_continues(self):
        self.backlog("- untagged idea\n")
        self.assertEqual(self.pick()["pick"], "continue")

    def test_debug_item_beats_run(self):
        self.backlog("- (standalone chore) tidy\n- (debug) page blank\n")
        self.assertEqual(self.pick()["pick"], "debug item")

    def test_due_discovery_forces_discover(self):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        self.write(path, re.sub(r'(?m)^(  standalone:)\s*\S+', r'\1 24h', text, count=1))
        self.backlog("- (standalone bug) x\n")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("discover", "yes"))

    def test_live_milestone_record_resumes(self):
        self.checkpoint({"milestone": {"id": "M2", "step": "2 plan", "waiting": []}})
        self.backlog("- (standalone bug) x\n")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("milestone M2", "no"))

    def test_stale_milestone_record_is_ignored(self):
        self.checkpoint({"milestone": {"id": "M1", "step": "delivery", "waiting": []}})
        self.backlog("- (standalone bug) x\n")
        got = self.pick()
        self.assertEqual(got["pick"], "run")
        self.assertIn("stale checkpoint milestone record", got["why"])

    def test_standalone_row_in_gate_status_runs_unforced(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="ready")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "no"))

    def test_standalone_row_in_review_continues(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="in_review")
        self.assertEqual(self.pick()["pick"], "continue")

    def test_investigating_rca_forces_debug(self):
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)
        self.write(os.path.join(self.s.project, "reports", "BUG-1-rca.md"),
                   "# RCA\n\nStatus: investigating\n")
        self.assertEqual(self.pick()["pick"], "debug BUG-1")

    def reports(self, *names):
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)
        for name in names:
            self.write(os.path.join(self.s.project, "reports", name), "x\n")

    def test_respecced_needs_spec_row_forces_run(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-1.md", "ENG-001-spec-gate-2.md", "ENG-001-ticket-3.md")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"))
        self.assertIn("ENG-001", got["why"])

    def test_needs_spec_row_waiting_on_owner_continues(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-1.md", "ENG-001-spec-gate-2.md")
        self.assertEqual(self.pick()["pick"], "continue")

    def test_report_numbers_compare_as_numbers(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-9.md", "ENG-001-spec-gate-10.md")
        self.assertEqual(self.pick()["pick"], "continue")

    def test_needs_spec_row_with_ticket_report_and_no_gate_forces_run(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-1.md")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"))
        self.assertIn("ENG-001", got["why"])

    def board(self, *items):
        """items: (id, answered?) board entries, numbered Q1.. in order."""
        text = "\n\nnext: Q%d\n" % (len(items) + 1)
        for qid, answered in items:
            text += f"\n## {qid}: q\nkind: decision\n"
            text += f"answered: 2026-11-18T00:00Z test\n\n### Answer\nyes\n" if answered else "\n### Answer\n"
        self.write(os.path.join(self.s.project, "QUESTIONS.md"), text)

    def blocked_m2(self):
        self.checkpoint({"milestone": {"id": "M2", "step": "1b design approval", "waiting": ["Q1", "Q2"]}})

    def test_milestone_waiting_on_open_items_waits(self):
        self.blocked_m2()
        self.s_board_open()
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("wait", "no"), got)
        self.assertIn("Q1, Q2", got["why"])

    def test_answered_item_resumes_the_milestone(self):
        self.blocked_m2()
        self.board(("Q1", True), ("Q2", False))
        self.assertEqual(self.pick()["pick"], "milestone M2")

    def test_answered_items_force_the_pick_and_are_named_on_why(self):
        def gate_row():
            self.s.add_row(id="ENG-001", title="t", milestone="none", status="spec_ready")

        def low_risk_row():
            self.s.add_row(id="ENG-001", title="t", milestone="M1", status="spec_ready", risk="low")

        # name, setup, form, pick, text the why names before the answered ids
        rows = [
            ("gate-status row", gate_row, "plain", "run", "standalone row(s) in a gate status: ENG-001"),
            ("nothing else", lambda: None, "plain", "continue", "no early pick"),
            ("lean low-risk row", low_risk_row, "lean", "run", "low-risk row(s) in a gate status: ENG-001"),
            ("lean pass", lambda: None, "lean", "run", "lean: no low-risk work; pass for"),
        ]
        for name, setup, form, want, head in rows:
            with self.subTest(name):
                shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"),
                            os.path.join(self.s.project, "TASK-GRAPH.md"))
                setup()
                self.board(("Q1", True), ("Q2", False), ("Q10", True), ("Q3", True))
                got = self.lean() if form == "lean" else self.pick()
                self.assertEqual((got["pick"], got["forced"]), (want, "yes"), got)
                self.assertIn(head, got["why"])
                self.assertEqual(re.findall(r"answered (Q[\d, Q]+)", got["why"]), ["Q1, Q3, Q10"], got)

    def test_open_and_queued_items_leave_forced_and_why_alone(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="spec_ready")
        self.s_board_open()
        queued = "\n## Q3: q\nkind: decision\nqueued: yes\n\n### Answer\n"
        with open(os.path.join(self.s.project, "QUESTIONS.md"), "a") as f:
            f.write(queued)
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "no"), got)
        self.assertNotIn("answered", got["why"])
        self.assertEqual(got["why"], "standalone row(s) in a gate status: ENG-001")

    def test_blocked_milestone_lets_tagged_work_run(self):
        self.blocked_m2()
        self.s_board_open()
        self.backlog("- (standalone chore) tidy\n")
        self.assertEqual(self.pick()["pick"], "run")

    def test_blocked_milestone_with_open_prs_or_live_rows_keeps_the_pick(self):
        self.checkpoint({"milestone": {"id": "M2", "step": "2 plan", "waiting": ["Q1"]}, "openPRs": {"12": {}}})
        self.s_board_open()
        self.assertEqual(self.pick()["pick"], "milestone M2")
        self.blocked_m2()
        self.s.add_row(id="ENG-001", title="t", milestone="M1", status="reviewed")
        self.assertEqual(self.pick()["pick"], "milestone M2")

    def test_blocked_milestone_with_untagged_item_and_free_slots_keeps_the_pick(self):
        self.blocked_m2()
        self.s_board_open()
        self.backlog("- untagged idea\n")
        self.assertEqual(self.pick()["pick"], "milestone M2")

    def test_waiting_item_gone_from_board_resumes(self):
        self.blocked_m2()
        self.board(("Q1", False))
        self.assertEqual(self.pick()["pick"], "milestone M2")

    def s_board_open(self):
        self.board(("Q1", False), ("Q2", False))

    def lean(self, env=None):
        done = self.s.run("scripts/next.py", self.s.project, "lean", env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return dict(line.split(": ", 1) for line in done.stdout.splitlines())

    def test_lean_with_nothing_drains(self):
        got = self.lean()
        self.assertEqual((got["pick"], got["forced"]), ("drained", "no"))

    def test_lean_defers_milestone_record_and_debug(self):
        self.checkpoint({"milestone": {"id": "M2", "step": "2 plan", "waiting": []}})
        self.backlog("- (debug) page blank\n")
        got = self.lean()
        self.assertEqual(got["pick"], "drained")
        self.assertIn("lean defers milestone M2", got["why"])
        self.assertIn("lean defers the (debug) item", got["why"])

    def test_lean_runs_tagged_backlog_items(self):
        self.backlog("- (standalone chore) tidy\n")
        self.assertEqual((self.lean()["pick"], self.lean()["forced"]), ("run", "yes"))

    def test_lean_takes_low_rows_of_any_milestone_only(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", risk="standard", status="ready")
        self.assertEqual(self.lean()["pick"], "drained")
        self.s.add_row(id="ENG-002", title="t", milestone="M1", risk="low", status="ready")
        got = self.lean()
        self.assertEqual((got["pick"], got["forced"]), ("run", "no"))
        self.assertIn("ENG-002", got["why"])
        self.assertNotIn("ENG-001", got["why"])

    def test_lean_rejects_extra_args(self):
        done = self.s.run("scripts/next.py", self.s.project, "lean", "x")
        self.assertEqual(done.returncode, 2)

    def scanner_on(self, scanner, interval="24h"):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        self.write(path, re.sub(rf'(?m)^(  {scanner}:)\s*\S+', rf'\1 {interval}', text, count=1))

    def test_drive_pass_env_skips_only_under_1(self):
        self.scanner_on("standalone")
        self.backlog("- (standalone bug) x\n")
        # env value (None: unset), form, expected pick and forced
        for value, form, want in [
            (None, "plain", ("discover", "yes")),
            (None, "lean", ("discover", "yes")),
            ("1", "plain", ("run", "yes")),
            ("1", "lean", ("run", "yes")),
            ("0", "plain", ("discover", "yes")),
            ("true", "lean", ("discover", "yes")),
        ]:
            with self.subTest(value=value, form=form):
                env = {} if value is None else {"CODE_FACTORY_DRIVE_PASS": value}
                got = (self.lean if form == "lean" else self.pick)(env=env)
                self.assertEqual((got["pick"], got["forced"]), want, got)

    def test_drive_pass_env_runs_no_due_check(self):
        # standalone is not due by its interval, so due asks gh for a newer issue.
        self.scanner_on("standalone")
        self.write(os.path.join(self.s.factory, "discovery.json"),
                   json.dumps({"standalone": {"at": int(time.time())}}))
        log = os.path.join(self.s.root, "gh-calls")
        gh = os.path.join(self.s.root, "bin", "gh")
        self.write(gh, '#!/usr/bin/env bash\necho "$*" >> %s\necho 0\n' % shlex.quote(log))
        os.chmod(gh, 0o755)
        for value, calls in ((None, 1), ("1", 0)):
            with self.subTest(value=value):
                if os.path.exists(log):
                    os.remove(log)
                env = {} if value is None else {"CODE_FACTORY_DRIVE_PASS": value}
                self.assertEqual(self.pick(env=env)["pick"], "continue")
                made = []
                if os.path.exists(log):
                    with open(log) as f:
                        made = f.read().splitlines()
                self.assertEqual(len([c for c in made if c.startswith("issue list")]), calls, made)

    def pick_from_root(self, drop=()):
        """Runs next.py from a plugin root whose `discovery` exists only as discovery.py."""
        root = os.path.join(self.s.root, "plugin")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), os.path.join(root, "scripts"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        for name in drop:
            os.remove(os.path.join(root, "scripts", name))
        self.assertTrue(os.path.isfile(os.path.join(root, "scripts", "discovery.py")))
        self.assertFalse(os.path.exists(os.path.join(root, "scripts", "discovery.sh")))
        env = dict(self.s.env)
        done = subprocess.run(
            [sys.executable, os.path.join(root, "scripts", "next.py"), self.s.project],
            cwd=self.s.code, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return dict(line.split(": ", 1) for line in done.stdout.splitlines())

    def test_next_reads_due_from_a_root_holding_only_discovery_py(self):
        self.scanner_on("standalone")
        self.backlog("- (standalone bug) x\n")
        got = self.pick_from_root()
        self.assertEqual((got["pick"], got["forced"]), ("discover", "yes"), got)

    def test_failing_due_in_a_discovery_py_root_is_not_due(self):
        self.scanner_on("standalone")
        self.backlog("- (standalone bug) x\n")
        got = self.pick_from_root(drop=("code-repo.py",))
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"), got)

    def board_cap(self, cap):
        self.write(os.path.join(self.s.project, "PROJECT.md"), "---\nmaxOpenQuestions: %s\n---\n" % cap)

    def test_lean_drains_only_when_nothing_a_pass_can_act_on_remains(self):
        # name, board items (None: no QUESTIONS.md), maxOpenQuestions (None: no PROJECT.md),
        # checkpoint, backlog, expected pick, text the why must name
        rows = [
            ("nothing", None, None, {}, "", "drained", None),
            ("answered board item", [("Q1", False), ("Q2", True)], None, {}, "", "run", "answered Q2"),
            ("several answered items", [("Q10", True), ("Q2", True), ("Q3", False), ("Q1", True)], None, {}, "",
             "run", "answered Q1, Q2, Q10"),
            ("open PRs", None, None, {"openPRs": {"12": {}}}, "", "run", "open PRs"),
            ("untagged item, free slot 1", [("Q1", False)], 2, {}, "- idea\n", "run", "untagged backlog items"),
            ("untagged item, no cap", [("Q1", False)], None, {}, "- idea\n", "run", "untagged backlog items"),
            ("untagged item, free slot 0", [("Q1", False)], 1, {}, "- idea\n", "drained", None),
            ("untagged item, no QUESTIONS.md", None, None, {}, "- idea\n", "drained", None),
            ("open PRs and an untagged item", [], None, {"openPRs": {"3": {}}}, "- idea\n", "run",
             "open PRs; untagged backlog items"),
        ]
        for name, items, cap, checkpoint, backlog, want, why in rows:
            with self.subTest(name):
                for path in ("QUESTIONS.md", "PROJECT.md", "checkpoint.json"):
                    if os.path.exists(os.path.join(self.s.project, path)):
                        os.remove(os.path.join(self.s.project, path))
                if items is not None:
                    self.board(*items)
                if cap is not None:
                    self.board_cap(cap)
                self.checkpoint(checkpoint)
                self.backlog(backlog)
                got = self.lean()
                has_answered = any(done for _, done in items or [])
                self.assertEqual((got["pick"], got["forced"]), (want, "yes" if has_answered else "no"), got)
                if why:
                    self.assertIn("lean: no low-risk work; pass for " + why, got["why"])
                if has_answered:
                    self.assertEqual(got["why"].count("answered"), 1, "the ids are named once")

    def test_untagged_means_no_known_tag_anywhere_on_the_bullet(self):
        # form, backlog, expected pick: a non-leading known tag is tagged, an unknown leading
        # parenthesis is not; each board has a free slot
        for form, backlog, want in [
            ("lean", "- see page (debug) blank\n", "drained"),
            ("lean", "- (maybe) idea\n", "run"),
            ("plain", "- later idea (milestone)\n", "wait"),
            ("plain", "- (maybe) idea\n", "milestone M2"),
        ]:
            with self.subTest(form=form, backlog=backlog):
                if form == "lean":
                    self.checkpoint({})
                    self.board()
                else:
                    self.blocked_m2()
                    self.s_board_open()
                self.backlog(backlog)
                got = self.lean() if form == "lean" else self.pick()
                self.assertEqual(got["pick"], want, got)

    def sub(self, *args):
        return self.s.run("scripts/next.py", self.s.project, *args)

    def path_of(self, *args):
        done = self.sub(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertLessEqual(len(lines), 1, done.stdout)
        return lines[0] if lines else None

    def report_path(self, name):
        return os.path.join(self.s.project, "reports", name)

    def test_report_numbers_past_every_kind_of_the_id_only(self):
        cases = [
            ("none yet", [], "ENG-1-ticket-1.md"),
            ("counts across kinds", ["ENG-1-ticket-1.md", "ENG-1-spec-gate-2.md"], "ENG-1-ticket-3.md"),
            ("compares as numbers", ["ENG-1-ticket-9.md", "ENG-1-spec-gate-10.md"], "ENG-1-ticket-11.md"),
            ("skips a prefix-sharing id", ["ENG-1-ticket-1.md", "ENG-10-ticket-5.md"], "ENG-1-ticket-2.md"),
            ("skips names without an n tail",
             ["ENG-1-ticket-1.md", "ENG-1-rca.md", "drive-20261116-0930.md"], "ENG-1-ticket-2.md"),
            ("skips a longer id with the id as a - prefix", ["ENG-1-ticket-1.md", "ENG-1-2-x-9.md"],
             "ENG-1-ticket-2.md"),
        ]
        for label, names, want in cases:
            with self.subTest(label):
                shutil.rmtree(os.path.join(self.s.project, "reports"), ignore_errors=True)
                self.reports(*names)
                before = sorted(os.listdir(os.path.join(self.s.project, "reports")))
                self.assertEqual(self.path_of("report", "ENG-1", "ticket"), self.report_path(want))
                self.assertEqual(sorted(os.listdir(os.path.join(self.s.project, "reports"))), before)

    def test_report_creates_no_reports_dir(self):
        self.assertFalse(os.path.exists(os.path.join(self.s.project, "reports")))
        self.assertEqual(self.path_of("report", "ENG-1", "review"), self.report_path("ENG-1-review-1.md"))
        self.assertFalse(os.path.exists(os.path.join(self.s.project, "reports")))

    def test_report_count_prints_consecutive_paths_from_the_one_path_n(self):
        self.reports("ENG-1-ticket-1.md", "ENG-1-spec-gate-4.md")
        before = sorted(os.listdir(os.path.join(self.s.project, "reports")))
        first = self.path_of("report", "ENG-1", "research")
        self.assertEqual(first, self.report_path("ENG-1-research-5.md"))
        done = self.sub("report", "ENG-1", "research", "3")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), [first] + [
            self.report_path("ENG-1-research-%d.md" % n) for n in (6, 7)])
        self.assertEqual(sorted(os.listdir(os.path.join(self.s.project, "reports"))), before)

    def test_report_rejects_an_agent_the_counter_never_counts(self):
        for agent in ("Review", "review2", "-review", "2fa", "re_view", "re view"):
            with self.subTest(agent):
                done = self.sub("report", "ENG-1", agent)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertIn(agent, done.stderr)

    def test_report_accepts_a_hyphenated_agent_and_numbers_it_as_before(self):
        self.reports("ENG-1-ticket-1.md")
        self.assertEqual(self.path_of("report", "ENG-1", "spec-gate"), self.report_path("ENG-1-spec-gate-2.md"))

    def test_gaps_names_the_latest_gate_only_while_no_ticket_report_is_newer(self):
        cases = [
            ("no reports", [], None),
            ("ticket only", ["ENG-1-ticket-1.md"], None),
            ("gate newest", ["ENG-1-ticket-1.md", "ENG-1-spec-gate-2.md"], "ENG-1-spec-gate-2.md"),
            ("latest of two gates", ["ENG-1-spec-gate-9.md", "ENG-1-spec-gate-10.md", "ENG-1-ticket-8.md"],
             "ENG-1-spec-gate-10.md"),
            ("newer ticket", ["ENG-1-spec-gate-2.md", "ENG-1-ticket-3.md"], None),
            ("other id's gate", ["ENG-1-ticket-1.md", "ENG-10-spec-gate-4.md"], None),
            ("rca and drive names", ["ENG-1-spec-gate-1.md", "ENG-1-rca.md", "drive-20261116-0930.md"],
             "ENG-1-spec-gate-1.md"),
            ("longer id with the id as a - prefix", ["ENG-1-spec-gate-2.md", "ENG-1-2-spec-gate-9.md"],
             "ENG-1-spec-gate-2.md"),
        ]
        for label, names, want in cases:
            with self.subTest(label):
                shutil.rmtree(os.path.join(self.s.project, "reports"), ignore_errors=True)
                self.reports(*names)
                self.assertEqual(self.path_of("gaps", "ENG-1"), want and self.report_path(want))

    def test_shared_counter_sequence_routes_pick_and_gaps_together(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)

        def write(agent):
            path = self.path_of("report", "ENG-001", agent)
            self.write(path, "x\n")
            return os.path.basename(path)

        def step(want_pick):
            got, gaps = self.pick(), self.path_of("gaps", "ENG-001")
            self.assertEqual(got["pick"], want_pick)
            names_row = "ENG-001" in got["why"]
            self.assertEqual(names_row, want_pick == "run")
            self.assertNotEqual(names_row, gaps is not None)
            return got, gaps

        self.assertEqual([write("ticket"), write("ticket")], ["ENG-001-ticket-1.md", "ENG-001-ticket-2.md"])
        step("run")
        self.assertEqual(write("spec-gate"), "ENG-001-spec-gate-3.md")
        _, gaps = step("continue")
        self.assertEqual(gaps, self.report_path("ENG-001-spec-gate-3.md"))
        self.assertEqual(write("ticket"), "ENG-001-ticket-4.md")
        got, _ = step("run")
        self.assertEqual(got["forced"], "yes")

    def test_usage_errors_exit_2_with_empty_stdout(self):
        cases = {
            "unknown subcommand": ("bogus",),
            "report without agent": ("report", "ENG-1"),
            "report without id": ("report",),
            "gaps without id": ("gaps",),
            "id with a slash": ("gaps", "../ENG-1"),
            "empty id": ("report", "", "ticket"),
            "empty agent": ("report", "ENG-1", ""),
            "extra argument to gaps": ("gaps", "ENG-1", "x"),
            "extra argument past report's count": ("report", "ENG-1", "ticket", "2", "x"),
            "extra argument to the pick form": ("",),
            "extra argument to candidates": ("candidates", "x"),
            "count 0": ("report", "ENG-1", "ticket", "0"),
            "negative count": ("report", "ENG-1", "ticket", "-1"),
            "count not a number": ("report", "ENG-1", "ticket", "abc"),
        }
        for label, args in cases.items():
            with self.subTest(label):
                done = self.sub(*args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertTrue(done.stderr.strip())

    def test_missing_project_exits_1_and_non_directory_exits_2(self):
        self.assertEqual(self.s.run("scripts/next.py").returncode, 1)
        self.assertEqual(self.s.run("scripts/next.py", os.path.join(self.s.project, "nope")).returncode, 2)


class MergePickTest(ScratchCase):
    """The merge rule: an open PR of any milestone whose latest Auto-merge decline can change on a retry."""

    def setUp(self):
        super().setUp()
        scanners_off(self.s.factory)
        self.risk("high")

    pick = NextTest.pick
    lean = NextTest.lean
    write = NextTest.write
    backlog = NextTest.backlog
    checkpoint = NextTest.checkpoint
    board = NextTest.board
    s_board_open = NextTest.s_board_open

    def repo_md(self, edit):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        self.write(path, edit(text))

    def risk(self, value):
        self.repo_md(lambda text: re.sub(r"(?m)^(  maxMergeRisk:).*$", lambda m: m.group(1) + " " + value,
                                         text, count=1))

    def log(self, *lines, name=LOG):
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)
        with open(os.path.join(self.s.project, "reports", name), "a") as f:
            f.write("".join("09:%02d %s\n" % (i, line) for i, line in enumerate(lines)))

    def declined(self, rest, pr="232"):
        return "needs-you: #%s not auto-merged: %s" % (pr, rest)

    def fresh(self):
        for name in ("checkpoint.json", "QUESTIONS.md", os.path.join("reports", LOG)):
            path = os.path.join(self.s.project, name)
            if os.path.exists(path):
                os.remove(path)
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"),
                    os.path.join(self.s.project, "TASK-GRAPH.md"))

    def candidate(self, line, pr="232", status="in_review", milestone="none", heads=None):
        """A row with PR cell pr, one run-log line, and checkpoint openPRs heads (None: no checkpoint)."""
        self.s.add_row(id="ENG-001", title="t", milestone=milestone, status=status, pr=pr)
        if line:
            self.log(*([line] if isinstance(line, str) else line))
        if heads is not None:
            self.checkpoint({"openPRs": heads})

    def assert_merge(self, got, *prs, forced="no"):
        self.assertEqual((got["pick"], got["forced"]), ("merge", forced), got)
        for pr in prs:
            self.assertRegex(got["why"], r"#%s\b" % pr)

    def test_retryable_and_new_head_declines_pick_merge(self):
        # name, decline line, row status, openPRs value
        rows = [
            ("checks-pending", self.declined("checks-pending checks still pending"), "in_review", None),
            ("merge-failed", self.declined("merge-failed gh pr merge: x"), "in_review", None),
            ("stack", self.declined("stack #11 open"), "in_review", None),
            ("awaiting_merge row", self.declined("checks-pending x"), "awaiting_merge", None),
            ("risk at a new head", self.declined("risk medium > low head " + A), "in_review",
             {"232": {"headSha": B}}),
            ("gate at a new head", self.declined("gate x head " + A[:7]), "in_review", {"232": {"headSha": B}}),
            ("stale-body at a new head", self.declined("stale-body head " + A), "in_review",
             {"232": {"headSha": B[:7]}}),
            ("retryable with openPRs not an object", self.declined("checks-pending x"), "in_review", ["232"]),
            ("retryable with a malformed entry", self.declined("merge-failed x"), "in_review", {"232": "x"}),
            ("retryable with a bad headSha", self.declined("stack x"), "in_review", {"232": {"headSha": 7}}),
            ("no decline line", None, "in_review", {"232": {"headSha": B}}),
            ("no decline line, no checkpoint", None, "in_review", None),
            ("no decline line, awaiting_merge row", None, "awaiting_merge", None),
            ("only another PR's decline", self.declined("checks-failed x", pr="2320"), "in_review", None),
            ("checks-failed at a new head", self.declined("checks-failed x head " + A), "in_review",
             {"232": {"headSha": B}}),
            ("checks-failed at the same head", self.declined("checks-failed x head " + A), "in_review",
             {"232": {"headSha": A}}),
            ("checks-failed at the same head, carried abbreviated", self.declined("checks-failed x head " + A[:7]),
             "in_review", {"232": {"headSha": A}}),
            ("checks-failed with no carried head", self.declined("checks-failed x"), "in_review",
             {"232": {"headSha": B}}),
            ("checks-failed with no recorded head", self.declined("checks-failed x head " + A), "in_review",
             {"13": {}}),
        ]
        for (name, line, status, heads), milestone in itertools.product(rows, ("none", "M1")):
            with self.subTest(name, milestone=milestone):
                self.fresh()
                self.candidate(line, status=status, milestone=milestone, heads=heads)
                self.assert_merge(self.pick(), "232")

    def test_declines_that_cannot_change_on_a_retry_keep_the_base_pick(self):
        # name, decline line(s), row cells, openPRs value
        rows = [
            ("needs_spec row", self.declined("checks-pending x"), {"status": "needs_spec"}, None),
            ("integrated row", self.declined("checks-pending x"), {"status": "integrated"}, None),
            ("pr cell with a #", self.declined("checks-pending x"), {"pr": "#232"}, None),
            ("pr cell 0", self.declined("checks-pending x", pr="0"), {"pr": "0"}, None),
            ("pr cell not a number", self.declined("checks-pending x", pr="23a"), {"pr": "23a"}, None),
            ("final at the same head", self.declined("risk head " + A), {}, {"232": {"headSha": A}}),
            ("final at the same head, carried abbreviated", self.declined("risk head " + A[:7]), {},
             {"232": {"headSha": A}}),
            ("final at the same head, recorded abbreviated", self.declined("gate head " + A), {},
             {"232": {"headSha": A[:9]}}),
            ("final with no carried head", self.declined("risk medium > low"), {}, {"232": {"headSha": B}}),
            ("final, openPRs not an object", self.declined("risk head " + A), {}, [B]),
            ("final, entry not an object", self.declined("gate head " + A), {}, {"232": B}),
            ("final, headSha not a string", self.declined("risk head " + A), {}, {"232": {"headSha": 12345678}}),
            ("final, headSha not hex", self.declined("risk head " + A), {}, {"232": {"headSha": "zzzzzzzz"}}),
            ("final, headSha upper-case", self.declined("risk head " + A), {}, {"232": {"headSha": B.upper()}}),
            ("final, headSha too short", self.declined("risk head " + A), {}, {"232": {"headSha": "bbbbbb"}}),
            ("no-head", self.declined("no-head x head " + A), {}, {"232": {"headSha": B}}),
            ("unreadable class", self.declined("flaky x head " + A), {}, {"232": {"headSha": B}}),
            ("another PR's decline", [self.declined("risk x"), self.declined("checks-pending x", pr="2320")],
             {}, None),
            ("resolved merged", [self.declined("checks-pending x"), "resolved: PR #232 ENG-001 (merged)"], {}, None),
            ("resolved closed", [self.declined("stack x"), "resolved: PR #232 ENG-001 (closed)"], {}, None),
            ("later non-firing class", [self.declined("checks-pending x"), self.declined("risk y")],
             {}, None),
        ]
        for (name, line, cells, heads), milestone in itertools.product(rows, ("none", "M1")):
            with self.subTest(name, milestone=milestone):
                self.fresh()
                self.candidate(line, heads=heads, milestone=milestone, **cells)
                got = self.pick()
                self.assertEqual(got["pick"], "continue", got)
                self.assertNotIn("then", got)

    def test_max_merge_risk_reader(self):
        def unset(text):
            return text

        def block(old, new):
            return lambda text: text.replace(old, new, 1)
        # name, REPO.md edit (None: no REPO.md), maxMergeRisk value (None: leave the edit's), expected
        rows = [
            ("REPO.md missing", None, None, "continue"),
            ("no autoMerge block", block("\nautoMerge:", "\nmerging:"), "high", "continue"),
            ("indented autoMerge line", block("\nautoMerge:", "\n  autoMerge:"), "high", "continue"),
            ("no maxMergeRisk key", block("  maxMergeRisk:", "  maxRisk:"), "high", "continue"),
            ("key under another block",
             lambda text: block("\ndiscovery:", "\ndiscovery:\n  maxMergeRisk: high")(
                 block("  maxMergeRisk:", "  maxRisk:")(text)), None, "continue"),
            ("past the frontmatter",
             lambda text: block("\n---\n", "\n---\nautoMerge:\n  maxMergeRisk: high\n")(
                 block("\nautoMerge:", "\nmerging:")(text)), None, "continue"),
            ("empty value", unset, "", "continue"),
            ("quoted empty value", unset, '""', "continue"),
            ("empty value with a comment", unset, "  # none", "continue"),
            ("low", unset, "low", "merge"),
            ("medium", unset, "medium", "merge"),
            ("high", unset, "high", "merge"),
            ("quoted low", unset, '"low"', "merge"),
            ("single-quoted medium", unset, "'medium'", "merge"),
            ("high with a comment", unset, "high   # the most", "merge"),
            ("quoted high with a comment", unset, '"high" # x', "merge"),
        ]
        with open(os.path.join(self.s.factory, "REPO.md")) as f:
            template = f.read()
        for name, edit, value, want in rows:
            with self.subTest(name):
                self.fresh()
                self.candidate(self.declined("checks-pending x"))
                path = os.path.join(self.s.factory, "REPO.md")
                if edit is None:
                    os.remove(path)
                else:
                    self.write(path, edit(template))
                    if value is not None:
                        self.risk(value)
                got = self.pick()
                self.assertEqual(got["pick"], want, got)
        self.write(os.path.join(self.s.factory, "REPO.md"), template)
        self.risk("hgh")
        done = self.s.run("scripts/next.py", self.s.project)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("hgh", done.stderr)
        self.fresh()
        self.assertEqual(self.pick()["pick"], "continue", "the value is read only when a candidate fires")

    def test_unreadable_file_exit_ignores_an_answered_board_item(self):
        self.fresh()
        self.candidate(self.declined("checks-pending x"))
        self.risk("hgh")
        self.board(("Q1", True))
        done = self.s.run("scripts/next.py", self.s.project)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("hgh", done.stderr)

    def test_earlier_picks_come_before_merge(self):
        def tagged():
            self.backlog("- (standalone chore) tidy\n")

        def due():
            NextTest.scanner_on(self, "standalone")

        def live_milestone():
            self.checkpoint({"milestone": {"id": "M2", "step": "2 plan", "waiting": []}})

        for name, setup, want in [("tagged item", tagged, ("run", "yes")),
                                  ("due scanner", due, ("discover", "yes")),
                                  ("live milestone record", live_milestone, ("milestone M2", "no"))]:
            with self.subTest(name):
                self.fresh()
                self.backlog("")
                scanners_off(self.s.factory)
                self.risk("high")
                self.candidate(self.declined("checks-pending x"))
                self.assertEqual(self.pick()["pick"], "merge", "the candidate fires on its own")
                setup()
                got = self.pick()
                self.assertEqual((got["pick"], got["forced"]), want, got)
                self.assertNotIn("then", got)

    def test_merge_comes_before_a_gate_status_run(self):
        # A ready row waiting on the very PRs a merge would land must not starve the merge.
        self.candidate(self.declined("checks-pending x"))
        self.s.add_row(id="ENG-002", title="t", milestone="none", status="spec_ready")
        got = self.pick()
        self.assert_merge(got, "232")
        self.assertEqual(got["then"], "run")
        self.risk("")
        off = self.pick()
        self.assertEqual((off["pick"], off["forced"]), ("run", "no"), off)
        self.assertNotIn("then", off)

    def test_unconsidered_pr_is_named_and_stops_firing_once_declined_final(self):
        self.candidate(None, heads={"232": {"headSha": B}})
        got = self.pick()
        self.assert_merge(got, "232")
        self.assertIn("#232 unconsidered", got["why"])
        self.log(self.declined("risk high > medium head " + B))
        self.assertEqual(self.pick()["pick"], "continue")

    def test_then_is_the_pick_with_the_rule_off(self):
        def blocked(extra=None):
            def setup():
                self.checkpoint({"milestone": {"id": "M2", "step": "1b design approval", "waiting": ["Q1", "Q2"]},
                                 **(extra or {})})
                self.s_board_open()
            return setup

        def blocked_live_row():
            blocked()()
            self.s.add_row(id="ENG-003", title="t", milestone="M1", status="reviewed")

        def answered():
            self.board(("Q1", True))

        # name, form, setup, the pick with the rule off, forced (an answered item forces every pick)
        rows = [
            ("nothing else", "plain", lambda: None, "continue", "no"),
            ("blocked milestone, nothing else moving", "plain", blocked(), "wait", "no"),
            ("blocked milestone with open PRs", "plain", blocked({"openPRs": {"232": {"headSha": B}}}),
             "milestone M2", "no"),
            ("blocked milestone with a live row", "plain", blocked_live_row, "milestone M2", "no"),
            ("lean with an answered item", "lean", answered, "run", "yes"),
            ("plain with an answered item", "plain", answered, "continue", "yes"),
            ("lean with nothing else", "lean", lambda: None, "drained", "no"),
        ]
        for (name, form, setup, base, forced), milestone in itertools.product(rows, ("none", "M1")):
            with self.subTest(name, milestone=milestone):
                self.fresh()
                self.risk("high")
                self.candidate(self.declined("checks-pending x"), milestone=milestone)
                setup()
                run = self.lean if form == "lean" else self.pick
                got = run()
                self.assert_merge(got, "232", forced=forced)
                self.risk("")
                off = run()
                self.assertNotIn("then", off)
                self.assertEqual((off["pick"], off["forced"]), (base, forced), off)
                self.assertEqual(got["then"], off["pick"])

    def test_why_names_every_firing_pr(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="in_review", pr="224")
        self.s.add_row(id="ENG-002", title="t", milestone="none", status="awaiting_merge", pr="228")
        self.s.add_row(id="ENG-003", title="t", milestone="none", status="in_review", pr="227")
        self.log(self.declined("checks-pending x", pr="224"), self.declined("merge-failed y", pr="228"),
                 self.declined("risk z", pr="227"))
        got = self.pick()
        self.assert_merge(got, "224", "228")
        self.assertNotRegex(got["why"], r"#227\b")

    def test_convergence_a_retry_at_a_new_head_logs_once_and_only_a_final_class_stops_firing(self):
        # checks-failed keeps firing at the same head (a rerun can turn it green), still logged once
        for cls, after in (("risk", "continue"), ("checks-failed", "merge")):
            with self.subTest(cls):
                self.fresh()
                later = os.path.join(self.s.project, "reports", "run-20261128-100000.md")
                if os.path.exists(later):
                    os.remove(later)
                self.candidate(self.declined(cls + " x head " + A), heads={"232": {"headSha": B}})
                self.assert_merge(self.pick(), "232")
                done = self.s.run("scripts/merge.py", "decline", self.s.project, "232", cls, "x", B)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), [self.declined(cls + " x head " + B)])
                self.log(done.stdout.strip(), name="run-20261128-100000.md")
                got = self.pick()
                self.assertEqual(got["pick"], after, got)
                again = self.s.run("scripts/merge.py", "decline", self.s.project, "232", cls, "x", B)
                self.assertEqual((again.returncode, again.stdout), (0, ""), again.stderr)

    def test_shared_parsing_merge_and_next_agree(self):
        """Each run-log fixture through merge.py decline (same class, head C) and next.py (recorded C)."""
        rows = []
        for cls in ("risk", "gate", "stale-body", "checks-failed"):
            rows.append((cls + " carrying a head", [self.declined(cls + " x head " + A)], cls, True, "merge"))
            rows.append((cls + " carrying none", [self.declined(cls + " x")], cls, True,
                         "merge" if cls == "checks-failed" else "continue"))
        for cls in ("stack", "checks-pending", "merge-failed"):
            rows.append((cls + " carrying a head", [self.declined(cls + " x head " + A)], cls, False, "merge"))
            rows.append((cls + " carrying none", [self.declined(cls + " x")], cls, False, "merge"))
        rows.append(("no-head carrying a head", [self.declined("no-head x head " + A)], "no-head", False, "continue"))
        rows.append(("no-head carrying none", [self.declined("no-head x")], "no-head", False, "continue"))
        rows += [
            ("later resolved line", [self.declined("checks-pending x head " + A),
                                     "resolved: PR #232 ENG-001 (merged)"], "checks-pending", True, "continue"),
            ("unreadable class", [self.declined("flaky head " + A)], "gate", True, "continue"),
            ("head moved in the detail", [self.declined("gate gh pr merge: x; head moved from %s to %s" % (A, B))],
             "gate", True, "continue"),
        ]
        for name, lines, cls, prints, want in rows:
            with self.subTest(name):
                self.fresh()
                self.candidate(lines, heads={"232": {"headSha": C}})
                head = B if name == "head moved in the detail" else C
                done = self.s.run("scripts/merge.py", "decline", self.s.project, "232", cls, "", head)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.strip() != "", prints, done.stdout)
                got = self.pick()
                self.assertEqual(got["pick"], want, got)

    def rows(self, *rows):
        """rows: (id, milestone, status, pr, dependsOn)."""
        for tid, milestone, status, pr, deps in rows:
            self.s.add_row(id=tid, title="t", milestone=milestone, status=status, pr=pr, dependsOn=deps)

    def set_status(self, tid, status):
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", tid,
                   "status=" + status, check=True)

    def candidates(self):
        done = self.s.run("scripts/next.py", self.s.project, "candidates")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def test_unconsidered_milestone_row_fires_only_with_max_merge_risk_set(self):
        self.candidate(None, milestone="M1")
        got = self.pick()
        self.assert_merge(got, "232")
        self.assertIn("#232 unconsidered", got["why"])
        self.risk("")
        self.assertNotEqual(self.pick()["pick"], "merge")

    def test_depends_on_holds_a_child_back_until_its_parent_row_is_integrated(self):
        self.rows(("ENG-001", "M1", "in_review", "231", ""),
                  ("ENG-002", "M1", "in_review", "232", "ENG-009, ENG-001"))
        got = self.pick()
        self.assert_merge(got, "231")
        self.assertNotRegex(got["why"], r"#232\b", "the child of an open parent is not named")
        self.log(self.declined("risk x", pr="231"))
        got = self.pick()
        self.assertEqual(got["pick"], "continue", got)
        self.set_status("ENG-001", "integrated")
        got = self.pick()
        self.assert_merge(got, "232")
        self.assertIn("#232 unconsidered", got["why"])

    def test_a_depends_on_id_with_no_graph_row_holds_nothing_back(self):
        self.rows(("ENG-002", "M1", "in_review", "232", "ENG-099"))
        self.assert_merge(self.pick(), "232")
        self.assertEqual(self.candidates(), ["#232"])

    def test_candidates_prints_open_prs_of_every_milestone_in_row_order(self):
        self.risk("")
        self.rows(("ENG-001", "none", "integrated", "221", ""), ("ENG-002", "M1", "ready", "222", ""),
                  ("ENG-003", "M1", "in_review", "23a", ""))
        done = self.s.run("scripts/next.py", self.s.project, "candidates")
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.rows(("ENG-004", "none", "in_review", "224", ""), ("ENG-005", "M1", "awaiting_merge", "225", ""),
                  ("ENG-006", "M1", "in_review", "227", "ENG-005"), ("ENG-007", "none", "in_review", "228", "ENG-099"))
        self.log(self.declined("checks-failed x", pr="224"))
        self.assertEqual(self.candidates(), ["#224", "#225", "#228"])
        self.set_status("ENG-005", "integrated")
        self.assertEqual(self.candidates(), ["#224", "#227", "#228"])

    def test_candidates_graph_error_exits_1_with_empty_stdout(self):
        self.rows(("ENG-004", "M1", "in_review", "224", ""))
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "a") as f:
            f.write("| ENG-005 | x |\n")
        done = self.s.run("scripts/next.py", self.s.project, "candidates")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("has 2 cells", done.stderr)

    def test_merge_rule_and_candidates_select_the_same_rows(self):
        states = {
            "milestone child of an open parent": [
                ("ENG-001", "M1", "in_review", "231", ""), ("ENG-002", "M1", "in_review", "232", "ENG-001"),
                ("ENG-003", "none", "awaiting_merge", "233", ""), ("ENG-004", "M2", "tested", "234", "")],
            "milestone child of an integrated parent": [
                ("ENG-001", "M1", "integrated", "231", ""), ("ENG-002", "M1", "in_review", "232", "ENG-001"),
                ("ENG-003", "M2", "in_review", "2x", "")],
            "standalone child of an open milestone parent": [
                ("ENG-001", "none", "in_review", "231", "ENG-002"), ("ENG-002", "M1", "awaiting_merge", "232", ""),
                ("ENG-003", "M1", "needs_spec", "233", "")],
        }
        for name, rows in states.items():
            with self.subTest(name):
                self.fresh()
                self.rows(*rows)
                listed = {c.lstrip("#") for c in self.candidates()}
                self.assertTrue(0 < len(listed) < len(rows), listed)
                got = self.pick()
                self.assertEqual(set(re.findall(r"#(\d+)", got["why"])), listed, got)

import json
import os
import re
import shlex
import shutil
import time

from fixture import ScratchCase


class NextTest(ScratchCase):
    def setUp(self):
        super().setUp()
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        for scanner in ("docs", "standalone", "milestone"):
            text = re.sub(rf'(?m)^(  {scanner}:)\s*\S+', r'\1 ""', text, count=1)
        with open(path, "w") as f:
            f.write(text)

    def pick(self, env=None):
        done = self.s.run("scripts/next.sh", self.s.project, env=env)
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
        done = self.s.run("scripts/next.sh", self.s.project, "lean", env=env)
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
        done = self.s.run("scripts/next.sh", self.s.project, "lean", "x")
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

    def board_cap(self, cap):
        self.write(os.path.join(self.s.project, "PROJECT.md"), "---\nmaxOpenQuestions: %s\n---\n" % cap)

    def test_lean_drains_only_when_nothing_a_pass_can_act_on_remains(self):
        # name, board items (None: no QUESTIONS.md), maxOpenQuestions (None: no PROJECT.md),
        # checkpoint, backlog, expected pick, text the why must name
        rows = [
            ("nothing", None, None, {}, "", "drained", None),
            ("answered board item", [("Q1", False), ("Q2", True)], None, {}, "", "run", "answered Q2"),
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
                self.assertEqual((got["pick"], got["forced"]), (want, "no"), got)
                if why:
                    self.assertIn("lean: no low-risk work; pass for " + why, got["why"])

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
        return self.s.run("scripts/next.sh", self.s.project, *args)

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
        self.assertEqual(self.s.run("scripts/next.sh").returncode, 1)
        self.assertEqual(self.s.run("scripts/next.sh", os.path.join(self.s.project, "nope")).returncode, 2)

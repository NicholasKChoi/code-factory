import json
import os
import re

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

    def pick(self):
        done = self.s.run("scripts/next.sh", self.s.project)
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
        self.reports("ENG-001-ticket-1.md", "ENG-001-spec-gate-1.md", "ENG-001-ticket-2.md")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"))
        self.assertIn("ENG-001", got["why"])

    def test_needs_spec_row_waiting_on_owner_continues(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-1.md", "ENG-001-spec-gate-1.md")
        self.assertEqual(self.pick()["pick"], "continue")

    def test_report_numbers_compare_as_numbers(self):
        self.s.add_row(id="ENG-001", title="t", milestone="none", status="needs_spec")
        self.reports("ENG-001-ticket-9.md", "ENG-001-spec-gate-10.md")
        self.assertEqual(self.pick()["pick"], "continue")

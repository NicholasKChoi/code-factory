import json
import os
import threading
import unittest

from fixture import ScratchCase

BOB = {"CLAUDE_CODE_SESSION_ID": "bob"}
GRAPH = ("| id | title | milestone | status | dependsOn | pr |\n"
         "|----|-------|-----------|--------|-----------|----|\n")


def section(mid, *statuses):
    rows = "".join("| %s.%d | c | code | | %s |\n" % (mid, n, st) for n, st in enumerate(statuses, 1))
    return ("## %s: outcome\n\n### Exit criteria\n\n| id | criterion | kind | covered by | status |\n"
            "|----|-----------|------|------------|--------|\n%s\n" % (mid, rows))


class DesignAheadCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.write("MILESTONES.md", "# T: Milestones\n\n" + section("M1", "done", "open"))
        self.write("TASK-GRAPH.md", GRAPH + "| T-001 | a | M1 | ready | | |\n")
        self.write("checkpoint.json", json.dumps({"openPRs": {"7": {"headSha": "abc1234"}}, "retro": {}}))
        self.s.git("add", "-A", cwd=self.s.factory)
        self.s.git("commit", "-q", "-m", "state", cwd=self.s.factory)

    def path(self, name):
        return os.path.join(self.s.project, name)

    def write(self, name, text):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), "w") as f:
            f.write(text)

    def load(self, name):
        with open(self.path(name)) as f:
            return json.load(f)

    def da(self, *args, env=None):
        return self.s.run("scripts/design-ahead.py", args[0], self.s.project, *args[1:], env=env)

    def ok(self, *args):
        done = self.da(*args)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def refused(self, *args):
        done = self.da(*args)
        self.assertEqual(done.returncode, 3, done.stdout + done.stderr)
        self.assertTrue(done.stdout.startswith("refused: "), done.stdout)
        return done.stdout


class StartTest(DesignAheadCase):
    def test_targets_the_milestone_after_the_one_in_delivery(self):
        self.assertEqual(self.ok("start"), "milestone: M2\nstep: 0 criteria\n")
        self.assertEqual(self.ok("start", "M2"), "milestone: M2\nstep: 0 criteria\n")
        self.assertIn("not M3", self.refused("start", "M3"))

    def test_an_existing_next_section_is_the_target(self):
        with open(self.path("MILESTONES.md"), "a") as f:
            f.write(section("M5"))
        self.assertEqual(self.ok("start"), "milestone: M5\nstep: 0 criteria\n")

    def test_resumes_at_the_recorded_step(self):
        self.ok("record", "M2", "1b design approval")
        self.assertEqual(self.ok("start"), "milestone: M2\nstep: 1b design approval\n")

    def test_checkpoint_record_decides_the_delivery_milestone(self):
        self.write("checkpoint.json", json.dumps({"milestone": {"id": "M1", "step": "4 questions"}}))
        self.assertEqual(self.ok("start"), "milestone: M2\nstep: 0 criteria\n")
        self.write("checkpoint.json", json.dumps({"milestone": {"id": "M1", "step": "1 design"}}))
        self.assertIn("M1 is at step 1 design", self.refused("start"))

    def test_with_nothing_in_delivery_the_target_is_the_milestone_that_waits(self):
        self.write("TASK-GRAPH.md", GRAPH)
        self.assertEqual(self.ok("start"), "milestone: M1\nstep: 0 criteria\n")
        self.write("MILESTONES.md", section("M1", "done"))
        self.assertEqual(self.ok("start"), "milestone: M2\nstep: 0 criteria\n")

    def test_an_old_milestone_with_an_open_criterion_does_not_hold_back_the_next(self):
        self.write("MILESTONES.md", section("M1", "done", "open") + section("M2", "done") + section("M3", "open"))
        self.write("TASK-GRAPH.md", GRAPH)
        self.write("ARCHIVE.md", GRAPH + "| T-001 | a | M1 | integrated | | |\n| T-002 | a | M3 | integrated | | |\n")
        self.assertEqual(self.ok("start"), "milestone: M4\nstep: 0 criteria\n")

    def test_refusals(self):
        self.write("checkpoint.json", json.dumps({"milestone": {"id": "M1", "step": "3 tickets"}}))
        self.write("TASK-GRAPH.md", GRAPH + "| T-001 | a | M1 | ready | | |\n| T-002 | b | M2 | draft | | |\n")
        self.assertIn("M2 already has tickets", self.refused("start"))
        self.write("TASK-GRAPH.md", GRAPH + "| T-001 | a | M1 | ready | | |\n")
        self.write("design-ahead.json", json.dumps({"id": "M7", "step": "1 design"}))
        self.assertIn("records design ahead of M7", self.refused("start"))
        self.write("MILESTONES.md", "# T: Milestones\n")
        self.assertIn("no milestone yet", self.refused("start"))

    def test_bad_state_and_usage(self):
        self.write("checkpoint.json", "[]")
        done = self.da("start")
        self.assertEqual(done.returncode, 1)
        self.assertIn("checkpoint.json is not a JSON object", done.stderr)
        self.assertEqual(self.da("record", "M2", "4 questions").returncode, 2)
        self.assertEqual(self.s.run("scripts/design-ahead.py", "start").returncode, 2)
        self.assertEqual(self.s.run("scripts/design-ahead.py", "start", "/nonexistent").returncode, 2)


class RecordTest(DesignAheadCase):
    def test_writes_the_record_and_refuses_another_milestone(self):
        self.ok("record", "M2", "1 design")
        self.assertEqual(self.load("design-ahead.json"), {"id": "M2", "step": "1 design"})
        self.assertIn("records design ahead of M2", self.refused("record", "M3", "1 design"))
        self.assertEqual(self.load("design-ahead.json"), {"id": "M2", "step": "1 design"})


    def test_leaving_0_criteria_needs_a_decision_on_every_backlog_item(self):
        self.write("../../BACKLOG.md", "# Backlog\n- (milestone) A thing\n")
        self.ok("record", "M2", "0 criteria")
        out = self.da("record", "M2", "1 design")
        self.assertEqual(out.returncode, 3)
        self.assertRegex(out.stdout, r"\Aundecided: B-[0-9a-f]{6} no decision .*A thing\nrefused: 1 backlog items ")
        self.assertEqual(self.load("design-ahead.json")["step"], "0 criteria")


class AdoptTest(DesignAheadCase):
    def test_without_a_record_for_the_milestone_starts_at_stage_0(self):
        self.assertEqual(self.ok("adopt", "M2"), "step: 0 criteria\n")
        self.ok("record", "M3", "2 plan")
        self.assertEqual(self.ok("adopt", "M2"), "step: 0 criteria\n")
        self.assertTrue(os.path.exists(self.path("design-ahead.json")))

    def test_moves_the_record_into_the_checkpoint(self):
        self.ok("record", "M2", "2 plan")
        self.assertEqual(self.ok("adopt", "M2"), "step: 2 plan\n")
        self.assertFalse(os.path.exists(self.path("design-ahead.json")))
        self.assertEqual(self.load("checkpoint.json"),
                         {"openPRs": {"7": {"headSha": "abc1234"}}, "retro": {},
                          "milestone": {"id": "M2", "step": "2 plan", "waiting": []}})

    def test_a_live_design_lane_lock_holds_it_back(self):
        self.ok("record", "M2", "1 design")
        self.s.run("scripts/lock.py", "acquire", "--lane", "design", self.s.project, "design-ahead M2",
                   env=BOB, check=True)
        done = self.da("adopt", "M2")
        self.assertEqual((done.returncode, done.stdout), (3, "held design-ahead M2 phase starting\n"))
        self.assertTrue(os.path.exists(self.path("design-ahead.json")))
        self.assertNotIn("milestone", self.load("checkpoint.json"))

    def test_a_failed_lane_lock_read_exits_1_naming_lock_py(self):
        self.ok("record", "M2", "1 design")
        blocker = os.path.join(self.s.root, "blocker")
        with open(blocker, "w") as f:
            f.write("")
        done = self.da("adopt", "M2", env={"XDG_STATE_HOME": os.path.join(blocker, "state")})
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("lock.py status failed", done.stderr)


class CommitTest(DesignAheadCase):
    def git(self, *args):
        return self.s.git(*args, cwd=self.s.factory)

    def committed(self):
        return sorted(self.git("show", "--name-only", "--format=", "HEAD").split())

    def test_commits_only_the_lane_files(self):
        self.ok("record", "M2", "1 design")
        self.write("design/M2.md", "# M2 design\n")
        self.write("design/M2-backlog.md", "# decisions\n")
        with open(self.path("MILESTONES.md"), "a") as f:
            f.write(section("M2", "open"))
        self.write("TASK-GRAPH.md", GRAPH + "| T-001 | a | M1 | needs_review | | |\n")
        self.write("checkpoint.json", "{}")
        self.git("add", "--", "projects/test/checkpoint.json")
        out = self.ok("commit", "code-factory: design ahead M2: 1 design")
        self.assertTrue(out.startswith("committed "), out)
        self.assertEqual(self.committed(), ["projects/test/MILESTONES.md", "projects/test/design-ahead.json",
                                            "projects/test/design/M2-backlog.md", "projects/test/design/M2.md"])
        self.assertEqual(self.git("diff", "--cached", "--name-only").split(), ["projects/test/checkpoint.json"])
        self.assertEqual(self.git("diff", "--name-only").split(), ["projects/test/TASK-GRAPH.md"])
        self.assertEqual(self.ok("commit", "again"), "nothing to commit\n")

    def test_commits_the_record_removal(self):
        self.ok("record", "M2", "2 plan")
        self.ok("commit", "rec")
        os.remove(self.path("design-ahead.json"))
        done = self.da("commit", "gone")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no design-ahead.json", done.stderr)

    def test_waits_out_a_held_index_lock(self):
        self.ok("record", "M2", "1 design")
        lock = os.path.join(self.s.factory, ".git", "index.lock")
        open(lock, "w").close()
        timer = threading.Timer(1.5, os.remove, (lock,))
        timer.start()
        self.addCleanup(timer.join)
        out = self.ok("commit", "rec")
        self.assertTrue(out.startswith("committed "), out)


if __name__ == "__main__":
    unittest.main()

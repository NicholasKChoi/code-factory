"""scripts/start-design.py: a design session starts from the shared state and every save reaches origin."""
import json
import os
import re
import shutil

from fixture import PLUGIN_ROOT, ScratchCase

BRANCH = "code-factory-state"
SCRIPT = "scripts/start-design.py"


class StartDesignTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.addCleanup(self.release)
        version = max(int(n[:3]) for n in os.listdir(os.path.join(PLUGIN_ROOT, "migrations")) if n[:3].isdigit())
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            lines = [x for x in f.read().splitlines() if not x.startswith(("stateVersion:", "pushState:"))]
        self.write(path, "\n".join([lines[0], "stateVersion: %d" % version, "pushState: true", *lines[1:]]) + "\n")
        self.write(self.path("MILESTONES.md"), "# T\n\n" + self.section("M1", "done"))
        self.write(self.path("TASK-GRAPH.md"), "| id | title | milestone | status |\n|---|---|---|---|\n")
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "# Backlog\n- (milestone) An idea\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "state")
        self.git("push", "-q", "origin", BRANCH)

    def release(self):
        self.s.run("scripts/lock.py", "release", "--lane", "design", self.s.project)

    @staticmethod
    def section(mid, status):
        return ("## %s: Goal\n\n| id | criterion | kind | covered by | status |\n|---|---|---|---|---|\n"
                "| %s.1 | c | code | | %s |\n\n" % (mid, mid, status))

    def path(self, *names):
        return os.path.join(self.s.project, *names)

    def write(self, path, text):
        with open(path, "w") as f:
            f.write(text)

    def git(self, *args, cwd=None):
        return self.s.git(*args, cwd=cwd or self.s.factory)

    def run_script(self, *args, code=0, env=None):
        p = self.s.run(SCRIPT, *args, env=env)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout

    def save(self, step, **kw):
        return self.run_script("save", self.s.project, "M2", step, **kw)

    def decide(self):
        path = self.path("design", "M2-backlog.md")
        with open(path) as f:
            text = f.read()
        self.write(path, re.sub(r"(B-\w{6}) \|  \|  \|", r"\1 | take | M2.1 |", text))
        with open(self.path("MILESTONES.md"), "a") as f:
            f.write(self.section("M2", "open"))

    def lane(self):
        return self.s.run("scripts/lock.py", "status", "--lane", "design", self.s.project).stdout.strip()

    def other_machine(self, name, path, text):
        other = os.path.join(self.s.root, name)
        self.git("clone", "-q", "-b", BRANCH, self.s.origin, other, cwd=self.s.root)
        self.s.commit(other, path, text, "from the other machine")
        self.git("push", "-q", "origin", BRANCH, cwd=other)

    def test_from_a_new_machine_to_an_approved_design(self):
        shutil.rmtree(self.s.factory)
        self.s.git("worktree", "prune")
        out = self.run_script("start")
        self.assertRegex(out, r"(?m)^milestone: M2\nstep: 0 criteria\ndecisions: .*design/M2-backlog\.md$")
        self.assertIn("An idea", out)
        self.assertEqual(json.loads(self.lane())["mode"], "design-ahead M2")
        self.assertIn("stopped: refused: 1 backlog items need a decision", self.save("1 design", code=3))
        self.decide()
        self.assertEqual(self.save("1 design"), "saved: 1 design\npushed\n")
        self.assertIn("## Backlog items this milestone takes\n\n- B-", self.run_script("start", "test", "M2"))
        self.write(self.path("design", "M2.md"), "# M2\n")
        self.assertEqual(self.save("2 plan"), "saved: 2 plan\npushed\n")
        self.assertEqual(self.lane(), "")
        pushed = self.git("ls-tree", "-r", "--name-only", BRANCH, cwd=self.s.origin)
        for name in ("design/M2.md", "design/M2-backlog.md", "design-ahead.json"):
            self.assertIn("projects/test/" + name, pushed)
        self.assertTrue(self.run_script("start").endswith("milestone: M2\nstep: 2 plan\n"))
        self.assertEqual(self.lane(), "")

    def test_an_approved_plan_is_saved_and_an_open_one_is_not(self):
        self.run_script("start")
        self.decide()
        self.save("1 design")
        self.save("2 plan")
        os.makedirs(self.path("plans"))
        plan = ("## Outlines\n\n| key | title | criteria | dependsOn | risk |\n|---|---|---|---|---|\n| A | T | M2.1 | none | low |\n\n"
                "## Spec gaps\n\n%s\n")
        self.write(self.path("plans", "M2-20270101.md"), plan % "- which?")
        self.assertTrue(self.run_script("start").endswith("step: 2 plan\nplan: " + self.path("plans", "M2-20270101.md") + "\n"))
        self.assertEqual(self.save("3 tickets", code=3),
                         "plan: spec gap: which?\nstopped: refused: the plan is not ready to become tickets\n")
        self.assertEqual(self.lane(), "", "planning must not find the lock held")
        self.write(self.path("plans", "M2-20270101.md"), plan % "None")
        with open(os.path.join(self.s.factory, "BACKLOG.md"), "a") as f:
            f.write("- filed after the design\n")
        self.git("commit", "-qam", "filed")
        self.assertEqual(self.save("3 tickets"), "saved: 3 tickets\npushed\n")
        self.assertIn("plans/M2-20270101.md", self.git("ls-tree", "-r", "--name-only", BRANCH, cwd=self.s.origin))
        self.s.add_row(id="ENG-1", title="t", milestone="M2", status="draft")
        self.assertIn("milestone: M2\nstep: 3 tickets\n", self.run_script("start"))

    def test_a_save_goes_on_top_of_what_another_machine_pushed(self):
        self.run_script("start")
        self.other_machine("other", "note.md", "x\n")
        self.assertEqual(self.save("0 criteria"), "saved: 0 criteria\npushed\n")
        self.assertIn("note.md", self.git("ls-tree", "--name-only", BRANCH, cwd=self.s.origin))

    def test_a_conflicting_save_is_kept_here_and_says_so(self):
        self.run_script("start")
        self.other_machine("other", "projects/test/MILESTONES.md", "# Rewritten\n")
        self.decide()
        self.assertEqual(self.save("1 design"), "saved: 1 design\nnot pushed: another machine changed the same lines\n")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=no"), "")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "code-factory: design M2: 1 design")

    def test_the_state_is_not_moved_under_a_running_manager(self):
        self.s.run("scripts/lock.py", "acquire", self.s.project, "run", env={"CLAUDE_CODE_SESSION_ID": "boss"}, check=True)
        self.other_machine("other", "note.md", "x\n")
        self.assertIn("state: in use here, not pulled", self.run_script("start"))
        self.assertIn("not pushed: origin has newer state", self.save("0 criteria"))
        self.s.run("scripts/lock.py", "release", self.s.project, env={"CLAUDE_CODE_SESSION_ID": "boss"})

    def test_stops(self):
        self.assertIn("stopped: refused: the next milestone to design is M2, not M7", self.run_script("start", "test", "M7", code=3))
        self.assertIn("stopped: no project nope", self.run_script("start", "nope", code=3))
        self.s.run("scripts/lock.py", "acquire", "--lane", "design", self.s.project, "design-ahead M2",
                   env={"CLAUDE_CODE_SESSION_ID": "bob"}, check=True)
        self.assertIn("stopped: HELD", self.run_script("start", code=3))
        self.assertIn("stopped: HELD", self.save("0 criteria", code=3))
        self.s.run("scripts/lock.py", "release", "--lane", "design", self.s.project, env={"CLAUDE_CODE_SESSION_ID": "bob"})
        self.run_script(code=2)
        self.run_script("save", self.s.project, "M2", code=2)

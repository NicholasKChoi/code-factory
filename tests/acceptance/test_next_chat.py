"""next.py in a drive pass under PROJECT.md `designQuestions: chat`: a design-stage milestone record
whose handoff is still open is blocked, so other work runs first and an idle loop waits. Also the
property module's guard for a missing hypothesis package, and where a malformed graph row stops
the pick."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import test_next
from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

ACCEPTANCE = os.path.join(PLUGIN_ROOT, "tests", "acceptance")
DRIVE = {"CODE_FACTORY_DRIVE_PASS": "1"}
HANDOFF = ("Q1", "handoff", "M5 (search page)", "open")


class ChatDesignStageTest(ScratchCase):
    def setUp(self):
        super().setUp()
        test_next.scanners_off(self.s.factory)
        self.design_questions("chat")
        self.record("1 design")
        self.board(HANDOFF)

    write = test_next.NextTest.write
    backlog = test_next.NextTest.backlog

    def design_questions(self, value):
        """PROJECT.md frontmatter with this designQuestions line (None: no line)."""
        line = "" if value is None else "designQuestions: %s\n" % value
        self.write(os.path.join(self.s.project, "PROJECT.md"), "---\nslug: test\n%s---\n" % line)

    def record(self, step):
        self.write(os.path.join(self.s.project, "checkpoint.json"),
                   json.dumps({"milestone": {"id": "M5", "step": step, "waiting": []}}))

    def board(self, *items):
        """items: (id, kind, blocks, state) with state open, queued, or answered."""
        text = "\n\nnext: Q%d\n" % (len(items) + 1)
        for qid, kind, blocks, state in items:
            text += "\n## %s: q\nkind: %s\nblocks: %s\n" % (qid, kind, blocks)
            if state == "queued":
                text += "queued: yes\n"
            if state == "answered":
                text += "answered: 2026-12-12T00:00Z test\n\n### Answer\ndone\n"
            else:
                text += "\n### Answer\n"
        self.write(os.path.join(self.s.project, "QUESTIONS.md"), text)

    def next(self, env=DRIVE, *args):
        return self.s.run("scripts/next.py", self.s.project, *args, env=env)

    def pick(self, env=DRIVE):
        done = self.next(env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return dict(line.split(": ", 1) for line in done.stdout.splitlines())

    def test_open_handoff_lets_a_tagged_item_run(self):
        self.backlog("- (standalone chore) tidy\n")
        got = self.pick()
        self.assertEqual((got["pick"], got["forced"]), ("run", "yes"), got)

    def test_open_handoff_with_nothing_else_waits_naming_milestone_step_and_handoff(self):
        for step in ("0 criteria", "1 design", "1b design approval", "2 plan", "2b design questions"):
            with self.subTest(step):
                self.record(step)
                got = self.pick()
                self.assertEqual((got["pick"], got["forced"]), ("wait", "no"), got)
                for name in ("M5", "step %s" % step, "Q1"):
                    self.assertIn(name, got["why"])

    def test_handoff_blocks_forms_that_name_the_milestone(self):
        # blocks cell, state, designQuestions line value
        for blocks, state, value in [
            ("M5", "open", "chat"),
            ("M5, M7 (other)", "open", "chat"),
            ("M5,M7", "open", "chat"),
            ("M5 (search page)", "queued", "chat"),
            ("M5 (search page)", "open", '"chat"'),
            ("M5 (search page)", "open", "'chat'"),
            ("M5 (search page)", "open", "chat   # ask in the terminal"),
        ]:
            with self.subTest(blocks=blocks, state=state, value=value):
                self.design_questions(value)
                self.board(("Q1", "handoff", blocks, state))
                done = self.next()
                self.assertEqual((done.returncode, done.stdout.splitlines()[:1]), (0, ["pick: wait"]), done.stderr)

    def test_milestone_pick_stands_when_any_condition_fails(self):
        def env(value):
            return lambda: {} if value is None else {"CODE_FACTORY_DRIVE_PASS": value}

        def setting(value):
            return lambda: self.design_questions(value)

        def step(name):
            return lambda: self.record(name)

        def items(*entries):
            return lambda: self.board(*entries)

        # name, setup (a function returning the env, or None for the drive-pass env)
        rows = [
            ("drive pass unset", env(None)),
            ("drive pass 0", env("0")),
            ("drive pass true", env("true")),
            ("designQuestions board", setting("board")),
            ("designQuestions absent", setting(None)),
            ("no PROJECT.md", lambda: os.remove(os.path.join(self.s.project, "PROJECT.md"))),
            ("step 3 tickets", step("3 tickets")),
            ("step 4 questions", step("4 questions")),
            ("no board item", items()),
            ("longer id sharing the prefix", items(("Q1", "handoff", "M50 (other)", "open"))),
            ("milestone only as a later token", items(("Q1", "handoff", "M7, M5", "open"))),
            ("decision item blocking it", items(("Q1", "decision", "M5 (search page)", "open"))),
            ("answered handoff", items(("Q1", "handoff", "M5 (search page)", "answered"))),
        ]
        for name, setup in rows:
            forced = "yes" if name == "answered handoff" else "no"
            with self.subTest(name):
                self.design_questions("chat")
                self.record("1 design")
                self.board(HANDOFF)
                self.assertEqual(self.pick()["pick"], "wait", "the base state is blocked")
                changed = setup()
                got = self.pick(DRIVE if changed is None else changed)
                self.assertEqual((got["pick"], got["forced"]), ("milestone M5", forced), got)
                self.assertNotIn("handoff", got["why"], "the chat rule fired")

    def test_unknown_design_questions_value_fails_only_when_the_rule_reads_it(self):
        self.design_questions("slack")
        done = self.next()
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("slack", done.stderr)
        # name, env, step, extra arguments
        for name, env, step, args in [
            ("drive pass unset", {}, "1 design", ()),
            ("step 3 tickets", DRIVE, "3 tickets", ()),
            ("lean form", DRIVE, "1 design", ("lean",)),
        ]:
            with self.subTest(name):
                self.record(step)
                done = self.next(env, *args)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines()[0],
                                 "pick: drained" if args else "pick: milestone M5")


class PropertyGuardTest(unittest.TestCase):
    """The property module with hypothesis unimportable: skipped locally, failed under CI=true."""

    def run_properties(self, ci):
        with tempfile.TemporaryDirectory() as stub:
            os.mkdir(os.path.join(stub, "hypothesis"))
            with open(os.path.join(stub, "hypothesis", "__init__.py"), "w") as f:
                f.write('raise ImportError("hypothesis made unimportable")\n')
            env = {k: v for k, v in os.environ.items() if k != "CI"}
            env["PYTHONPATH"] = os.pathsep.join([stub, ACCEPTANCE])
            if ci:
                env["CI"] = "true"
            return subprocess.run([sys.executable, "-m", "unittest", "-v", "test_next_property"],
                                  cwd=ACCEPTANCE, env=env, capture_output=True, text=True, timeout=TIMEOUT)

    def test_missing_hypothesis_skips_locally_naming_the_package_and_requirements(self):
        done = self.run_properties(ci=False)
        self.assertIn("OK (skipped=2)", done.stderr)
        self.assertIn("hypothesis", done.stderr)
        self.assertIn("tests/acceptance/requirements.txt", done.stderr)

    def test_missing_hypothesis_fails_under_ci(self):
        done = self.run_properties(ci=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("FAILED (failures=2)", done.stderr)


class GraphErrorTest(ScratchCase):
    """A malformed TASK-GRAPH.md row exits 1, but only once the rules before the graph read found
    no pick."""

    def test_malformed_graph_row_exits_1_after_the_tagged_item_rule(self):
        test_next.scanners_off(self.s.factory)
        path = os.path.join(self.s.project, "TASK-GRAPH.md")
        with open(path, "a") as f:
            f.write("| ENG-001 | t | none | extra |\n")
        done = self.s.run("scripts/next.py", self.s.project)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("TASK-GRAPH.md", done.stderr)
        with open(os.path.join(self.s.factory, "BACKLOG.md"), "w") as f:
            f.write("- (standalone chore) tidy\n")
        done = self.s.run("scripts/next.py", self.s.project)
        self.assertEqual((done.returncode, done.stdout.splitlines()[0]), (0, "pick: run"), done.stderr)

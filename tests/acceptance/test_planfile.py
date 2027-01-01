"""scripts/planfile.py: what makes a milestone plan ready to become tickets, and the edits made from it."""
import importlib.util
import os
import sys

from fixture import PLUGIN_ROOT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
spec = importlib.util.spec_from_file_location("planfile", os.path.join(PLUGIN_ROOT, "scripts", "planfile.py"))
planfile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planfile)

HEAD = ("| key | title | component | criteria | contracts (defines / uses) | dependsOn | size | risk | notes |\n"
        "|---|---|---|---|---|---|---|---|---|\n")


def outline(key, criteria="M2.1", deps="none", risk="standard", title="Do it", notes=""):
    return f"| {key} | {title} | web | {criteria} | - | {deps} | 100 | {risk} | {notes} |\n"


def plan(*rows, questions="None.", gaps="None", after=""):
    return (f"# Plan: M2\n\n## Outlines\n\n{HEAD}{''.join(rows)}\n## Design questions\n\n"
            f"| # | outline(s) | question | why the design does not settle it |\n|---|---|---|---|\n{questions}\n\n"
            f"## Spec gaps\n\n{gaps}\n{after}")


class PlanFileTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.p = self.s.project
        self.write("MILESTONES.md", "# T\n\n## M1: Old\n\n| id | criterion | kind | covered by | status |\n|---|---|---|---|---|\n"
                   "| M1.1 | a | code | ENG-1 | done |\n\n## M2: New\n\n| id | criterion | kind | covered by | status |\n"
                   "|---|---|---|---|---|\n| M2.1 | a \\| b | code |  | open |\n| M2.2 | c | code |  | open |\n"
                   "| M2.3 | d | ops |  | open |\n")

    def write(self, name, text):
        path = os.path.join(self.p, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def read(self, name):
        with open(os.path.join(self.p, name)) as f:
            return f.read()

    def plan(self, *rows, **kw):
        self.write("plans/M2-20270101.md", plan(*rows, **kw))

    def check(self, code):
        p = self.s.run("scripts/planfile.py", "check", self.p, "M2")
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout.splitlines()

    def test_a_good_plan(self):
        self.plan(outline("A"), outline("B", "M2.2", "A"))
        self.assertEqual(self.check(0), ["outlines: 2"])

    def test_the_newest_plan_counts_and_none_is_a_problem(self):
        self.assertEqual(self.check(3)[0], "problem: no plan in plans/ for M2")
        self.write("plans/M2-20261231.md", "junk")
        self.plan(outline("A", "M2.1, M2.2"))
        self.assertEqual(self.check(0), ["outlines: 1"])

    def test_each_problem(self):
        good = outline("B", "M2.2")
        for rows, said in (
                ((outline("A"),), "criterion M2.2 is covered by no outline"),
                ((outline("A"), outline("A", "M2.2")), "outline A: its key is used twice"),
                ((outline("A", risk="medium"), good), "outline A: risk 'medium' is not low, standard, or high"),
                ((outline("A", title=""), good), "outline A: no title"),
                ((outline("A", "M1.1, M2.1"), good), "outline A: M2 has no criterion M1.1"),
                ((outline("A", deps="Z"), good), "outline A: dependsOn Z is no outline or ticket"),
                ((outline("A", deps="B"), outline("B", "M2.2", "A")), "dependsOn goes in a loop: A, B"),
                ((), "the plan has no outline")):
            with self.subTest(said):
                self.plan(*rows)
                self.assertIn("problem: " + said, self.check(3))

    def test_questions_are_for_the_owner_and_excuse_the_criterion_they_name(self):
        self.plan(outline("A", notes="blocked-on: which color?"), questions="| 1 | A | Which name? | two fit |",
                  gaps="- M2.2: nothing in the code does this")
        self.assertEqual(self.check(0), ["question: design: 1 | A | Which name? | two fit",
                                         "question: spec gap: M2.2: nothing in the code does this",
                                         "question: outline A waits for: which color?", "outlines: 1"])

    def test_a_malformed_row_fails(self):
        self.plan(outline("A") + "| B | too | short |\n")
        self.check(1)

    def test_tickets_are_recorded_in_their_table(self):
        self.plan(outline("A"), outline("B", "M2.2"), after="\n## Human actions\n\nNone\n")
        planfile.add_ticket(self.p, "M2", "A", "ENG-2")
        self.write("plans/M2-20270101.md", self.read("plans/M2-20270101.md") + "\n## Notes\n\n| x |\n|---|\n| y |\n")
        planfile.add_ticket(self.p, "M2", "B", "ENG-3")
        self.assertEqual(planfile.tickets(self.p, "M2"), {"A": "ENG-2", "B": "ENG-3"})
        self.assertIn("| A | ENG-2 |\n| B | ENG-3 |\n\n## Notes", self.read("plans/M2-20270101.md"))

    def test_cover_changes_only_its_cells(self):
        before = self.read("MILESTONES.md")
        for rid in ("ENG-2", "ENG-3", "ENG-3"):
            planfile.cover(self.p, "M2", ["M2.1", "M1.1"], rid)
        self.assertEqual(self.read("MILESTONES.md"),
                         before.replace("| a \\| b | code |  |", "| a \\| b | code | ENG-2, ENG-3 |"))

    def test_an_answer_is_used_once(self):
        self.write("design/M2-answers.md", "# A\n\n## ENG-2\n\nUse blue.\n\n## ENG-3\n\n## ENG-4\nNo.\n")
        self.assertEqual(planfile.answers(self.p, "M2"), {"ENG-2": "Use blue.", "ENG-4": "No."})
        planfile.applied(self.p, "M2", "ENG-2")
        self.assertEqual(planfile.answers(self.p, "M2"), {"ENG-4": "No."})

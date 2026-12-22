"""State-machine model of scripts/simplify-proof (tests/acceptance/models/simplify-proof.json).

The script keeps no state, so a state is the simplify report the call reads, over a scratch clone that
holds the stacked branches a, b, c and an unrelated branch `other`. A predicate compares the report to
the text its builder wrote, so it also fails when the script changed the report.
"""
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")


class SimplifyProofModel(ModelCase):
    MODEL = "simplify-proof"
    with_state = False

    def state_all_proved(self):
        self.build("all-proved")

    def is_all_proved(self):
        return self.holds("all-proved")

    def state_gap_middle(self):
        self.build("gap-middle")

    def is_gap_middle(self):
        return self.holds("gap-middle")

    def state_gap_top(self):
        self.build("gap-top")

    def is_gap_top(self):
        return self.holds("gap-top")

    def state_bad_commit(self):
        self.build("bad-commit")

    def is_bad_commit(self):
        return self.holds("bad-commit")

    def state_empty_value(self):
        self.build("empty-value")

    def is_empty_value(self):
        return self.holds("empty-value")

    def state_unnamed_no_change(self):
        self.build("unnamed-no-change")

    def is_unnamed_no_change(self):
        return self.holds("unnamed-no-change")

    def state_stray(self):
        self.build("stray")

    def is_stray(self):
        return self.holds("stray")

    def report_path(self):
        return os.path.join(self.s.root, "tmp", "report.md")

    def build(self, kind):
        s = self.s
        tips, base = {}, "main"
        for name in ("a", "b", "c"):
            s.git("checkout", "-q", "-b", name, base)
            tips[name] = s.commit(s.code, f"{name}.txt", name, f"trim {name}")
            base = name
        s.git("checkout", "-q", "-b", "other", "main")
        tips["other"] = s.commit(s.code, "other.txt", "x", "other")
        s.git("checkout", "-q", "main")
        self.texts = {
            "all-proved": (f"simplify-proof: a commit {tips['a']}\n"
                           "- simplify-proof: b no-change /simplify found nothing to trim\n"
                           "simplify-proof: c skill Simplified 1 file\n"),
            "gap-middle": "simplify-proof: a skill Simplified 2 files\nsimplify-proof: c skill Simplified 1 file\n",
            "gap-top": "simplify-proof: a skill Simplified 2 files\nsimplify-proof: b skill Simplified 1 file\n",
            "bad-commit": (f"simplify-proof: a commit {tips['other']}\n"
                           "simplify-proof: b skill Simplified 1 file\nsimplify-proof: c skill Simplified 1 file\n"),
            "empty-value": ("simplify-proof: a skill ...\n"
                            "simplify-proof: b skill Simplified 1 file\nsimplify-proof: c skill Simplified 1 file\n"),
            "unnamed-no-change": ("simplify-proof: a skill Simplified 2 files\n"
                                  "simplify-proof: b no-change reviewed the diff\n"
                                  "simplify-proof: c skill Simplified 1 file\n"),
            "stray": "simplify-proof: other skill Simplified 1 file\n",
        }
        with open(self.report_path(), "w") as f:
            f.write(self.texts[kind])

    def holds(self, kind):
        with open(self.report_path()) as f:
            return f.read() == self.texts.get(kind)

    def members(self, marks="trim trim trim"):
        return [x for name, mark in zip("abc", marks.split()) for x in (name, self.s.code, mark)]

    def input_first(self):
        return ["first", self.report_path(), *self.members()], {}

    def input_relaunch(self):
        return ["relaunch", self.report_path(), *self.members()], {}

    def input_first_top_skipped(self):
        return ["first", self.report_path(), *self.members("trim trim skip")], {}

    def input_bad_run(self):
        return ["again", self.report_path(), *self.members()], {}

    def input_no_arguments(self):
        return [], {}

    def input_no_report(self):
        return ["first"], {}

    def input_empty_report(self):
        return ["first", "", *self.members()], {}

    def input_no_members(self):
        return ["first", self.report_path()], {}

    def input_partial_member(self):
        return ["first", self.report_path(), "a", self.s.code], {}

    def input_missing_report(self):
        return ["first", os.path.join(self.s.root, "tmp", "gone.md"), *self.members()], {}

    def input_bad_mark(self):
        return ["first", self.report_path(), "a", self.s.code, "maybe"], {}

    def input_duplicate_branch(self):
        return ["first", self.report_path(), "a", self.s.code, "trim", "a", self.s.code, "skip"], {}

    def input_checkout_not_a_directory(self):
        return ["first", self.report_path(), "a", os.path.join(self.s.root, "nope"), "trim"], {}


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "simplify-proof.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "simplify-proof.py")))


if __name__ == "__main__":
    unittest.main()

import json
import os
import re
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "open-pr.py")
REPO = "github.com/o/r"
S1 = "1" * 40


class OpenPRCase(ScratchCase):
    """Three merge candidates (#11, #12, #13), #11's head recorded, maxMergeRisk medium,
    requireChecks true. #14 is in a gate status, so it is not a candidate."""

    def setUp(self):
        super().setUp()
        self.repo_md = os.path.join(self.s.factory, "REPO.md")
        self.log = os.path.join(self.s.project, "reports", "run-1.md")
        os.makedirs(os.path.dirname(self.log), exist_ok=True)
        with open(self.log, "w") as f:
            f.write("mode: drive\n")
        for i, (pr, status) in enumerate(((11, "in_review"), (12, "awaiting_merge"), (13, "in_review"),
                                          (14, "tested")), 1):
            self.s.add_row(id=f"T-{i}", branch=f"t-{i}", pr=pr, status=status)
        with open(os.path.join(self.s.project, "checkpoint.json"), "w") as f:
            json.dump({"openPRs": {"11": {"headSha": S1}}}, f)
        self.set_merge("medium")

    def set_merge(self, risk, require="true"):
        with open(self.repo_md) as f:
            text = f.read()
        text = re.sub(r'(?m)^  maxMergeRisk:.*$', f'  maxMergeRisk: "{risk}"', text)
        text = re.sub(r'(?m)^  requireChecks:.*$', f'  requireChecks: {require}', text)
        with open(self.repo_md, "w") as f:
            f.write(text)

    def call(self, sub, *rest):
        return subprocess.run([sys.executable, SCRIPT, sub, self.s.project, self.log, REPO, *rest],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def ok(self, sub, *rest):
        done = self.call(sub, *rest)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def action(self, lines):
        return next(line for line in lines if line.startswith("action: "))[len("action: "):]

    def then(self, lines):
        return next((line[len("then: "):] for line in lines if line.startswith("then: ")), None)

    def follow(self, lines, exit_code=0, line="green"):
        """Make the then: call the way the manager does, filling <exit> and <line>."""
        argv = self.then(lines).split(" ")
        self.assertEqual(argv[:6], ["python3", SCRIPT, argv[2], self.s.project, self.log, REPO])
        rest = [str(exit_code) if a == "<exit>" else line if a == "<line>" else a for a in argv[6:]]
        return self.ok(argv[2], *rest)

    def logged(self):
        with open(self.log) as f:
            return [line[6:] for line in f.read().splitlines()[1:]]


class WalkTest(OpenPRCase):
    def test_each_candidate_gets_evidence_then_qualify_in_row_order(self):
        out = self.ok("start")
        seen = []
        while self.action(out) != "done":
            act = self.action(out)
            if act.startswith("wait foreground "):
                self.assertRegex(act, r"^wait foreground python3 \S+/checks-evidence\.py github\.com/o/r \d+ ")
                out = self.follow(out, 0, "GREEN at x")
            else:
                pr = act.split(" ")[1]
                seen.append(pr)
                self.assertRegex(act, rf"^qualify {pr} python3 \S+/merge\.py qualify github\.com/o/r {pr} \S+ "
                                      rf"open-pr \S+ <gate> '0:GREEN at x'$")
                out = self.follow(out)
        self.assertEqual(seen, ["11", "12", "13"])
        self.assertIsNone(self.then(out))

    def test_evidence_uses_the_recorded_head_or_empty(self):
        self.assertTrue(self.action(self.ok("start")).endswith(f" 11 {S1} {self.s.project}"))
        self.assertTrue(self.action(self.ok("next", "12")).endswith(f" 12 '' {self.s.project}"))

    def test_require_checks_false_qualifies_with_none(self):
        self.set_merge("medium", require="false")
        out = self.ok("start")
        self.assertTrue(self.action(out).startswith("qualify 11 "))
        self.assertTrue(self.action(out).endswith(" <gate> none"))
        self.assertTrue(self.then(out).endswith(f" {REPO} 12 13") and " next " in self.then(out))

    def test_empty_max_merge_risk_ends_at_once(self):
        self.set_merge("")
        out = self.ok("start")
        self.assertEqual(out, ["action: done"])
        self.assertEqual(self.logged(), ["open-pr: no Auto-merge (maxMergeRisk empty)"])

    def test_no_candidates_is_done(self):
        out = self.ok("start", "--", "99")
        self.assertEqual(out, ["action: done"])
        self.assertEqual(self.logged(), [])


class SkipTest(OpenPRCase):
    def test_skips_are_logged_and_left_out_of_the_walk(self):
        out = self.ok("start", "11:babysit", "12:merge", "77:merge")
        self.assertTrue(self.action(out).endswith(f" 13 '' {self.s.project}"))
        self.assertEqual(self.logged(), ["open-pr: #11 skipped (babysit in flight)",
                                         "open-pr: #12 skipped (merge considered)"])

    def test_merge_mode_considers_only_the_named_prs_in_candidate_order(self):
        out = self.ok("start", "--", "13", "11")
        self.assertIn(" 11 ", self.action(out))
        self.assertTrue(self.then(out).endswith(" 11 13"))


class EvidenceTest(OpenPRCase):
    def test_config_exit_logs_an_issue_and_still_qualifies(self):
        out = self.ok("evidence", "5", "bad  requiredChecks", "11", "12")
        self.assertRegex(out[0], r"^needs-you: #11: fix autoMerge\.requiredChecks in \S+/REPO\.md$")
        self.assertTrue(self.action(out).endswith(" <gate> '5:bad requiredChecks'"))
        self.assertTrue(self.then(out).endswith(f" {REPO} 12") and " next " in self.then(out))
        self.assertEqual(len([line for line in self.logged() if line.startswith("issue: #11 open-pr:")]), 1)

    def test_other_exits_pass_through_as_checks(self):
        out = self.ok("evidence", "124", "still pending", "11")
        self.assertTrue(self.action(out).endswith(" <gate> '124:still pending'"))
        self.assertTrue(self.then(out).endswith(f" next {self.s.project} {self.log} {REPO}"))
        self.assertEqual(self.logged(), [])


class FailTest(OpenPRCase):
    def test_usage_and_state_errors_exit_2_with_no_output(self):
        cases = [
            ("no subcommand", []),
            ("unknown subcommand", ["route"]),
            ("bad skip kind", ["start", "11:other"]),
            ("bad pr in next", ["next", "x"]),
            ("evidence without pr", ["evidence", "0", "line"]),
            ("evidence with a non-integer exit", ["evidence", "x", "line", "11"]),
        ]
        for name, argv in cases:
            with self.subTest(name):
                done = self.call(*argv) if argv else subprocess.run(
                    [sys.executable, SCRIPT], env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertEqual(self.logged(), [])

    def test_an_unreadable_checkpoint_exits_2(self):
        with open(os.path.join(self.s.project, "checkpoint.json"), "w") as f:
            f.write("{not json")
        done = self.call("start", "12:merge")
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertEqual(self.logged(), [])


if __name__ == "__main__":
    unittest.main()

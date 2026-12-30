import json
import os
import re
import subprocess
import sys
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "babysit.py")
REPO = "github.com/o/r"
S1, S2, NEW = "1" * 40, "2" * 40, "a" * 40
STACK = (("eng-1-low", 11, S1), ("eng-2-top", 12, S2))


class BabysitCase(ScratchCase):
    """Two stacked PRs (#12 based on #11's branch), both heads recorded, maxMergeRisk empty."""

    def setUp(self):
        super().setUp()
        self.repo_md = os.path.join(self.s.factory, "REPO.md")
        self.checkpoint = os.path.join(self.s.project, "checkpoint.json")
        self.log = os.path.join(self.s.project, "reports", "run-1.md")
        os.makedirs(os.path.dirname(self.log), exist_ok=True)
        with open(self.log, "w") as f:
            f.write("mode: babysit\n")
        for i, (branch, pr, _) in enumerate(STACK, 1):
            self.s.add_row(id=f"T-{i}", branch=branch, pr=pr, status="in_review")
        self.record({pr: {"headSha": sha} for _, pr, sha in STACK})
        self.gh({"eng-1-low": [12], "eng-2-top": []}, view=NEW)

    def record(self, prs):
        with open(self.checkpoint, "w") as f:
            json.dump({"openPRs": {str(k): v for k, v in prs.items()}}, f)

    def entry(self, pr):
        with open(self.checkpoint) as f:
            return json.load(f)["openPRs"][str(pr)]

    def gh(self, bases, view="", code=0, checks=(), **fields):
        """GitHub with bases[b] the open PRs into branch b, and every PR read alone at head `view`, with
        `fields` over its own; `checks` are (name, bucket) pairs on every head."""
        def pr(n, base):
            return dict(number=n, state="OPEN", isDraft=True, headRefName="b%d" % n, headRefOid=view, baseRefName=base,
                        mergeStateStatus="CLEAN")
        listed = [pr(n, b) for b, ns in bases.items() for n in ns]
        bin_dir = os.path.join(self.s.root, "bin")
        ghstub.install(bin_dir)
        views = {n: [code, ""] if code else dict(pr(n, "main"), **fields) for _, n, _ in STACK}
        ghstub.answer(bin_dir, listed, views, code, [{"name": n, "workflow": "", "bucket": b} for n, b in checks])

    def ci(self, *checks, **fields):
        """PR #11 at its recorded head with these checks, and #12 based on it."""
        self.gh({"eng-1-low": [12], "eng-2-top": []}, view=S1, checks=checks, **fields)

    def require(self, *names):
        with open(self.repo_md) as f:
            text = f.read()
        text, n = re.subn(r"(?m)^  requiredChecks:.*$", "  requiredChecks: [%s]" % ", ".join(names), text)
        self.assertEqual(n, 1)
        with open(self.repo_md, "w") as f:
            f.write(text)

    def set_merge(self, risk, require="true"):
        with open(self.repo_md) as f:
            text = f.read()
        text = re.sub(r'(?m)^  maxMergeRisk:.*$', f'  maxMergeRisk: "{risk}"', text)
        text = re.sub(r'(?m)^  requireChecks:.*$', f'  requireChecks: {require}', text)
        with open(self.repo_md, "w") as f:
            f.write(text)

    def call(self, sub, pr, *rest, drive=False):
        env = dict(self.s.env)
        if drive:
            env["CODE_FACTORY_DRIVE_PASS"] = "1"
        # No wait between the reads of a head that has no checks yet.
        fast = ("import sys; sys.path.insert(0, %r); import babysit; babysit.NO_CHECKS_WAIT = 0; "
                "sys.exit(babysit.main(sys.argv[1:]))" % os.path.dirname(SCRIPT))
        done = subprocess.run([sys.executable, "-c", fast, sub, self.s.project, self.log, REPO, str(pr), *rest],
                              env=env, capture_output=True, text=True, timeout=TIMEOUT)
        return done

    def ok(self, sub, pr, *rest, drive=False):
        done = self.call(sub, pr, *rest, drive=drive)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def action(self, lines):
        return next(line for line in lines if line.startswith("action: "))[len("action: "):]

    def then(self, lines):
        return next((line[len("then: "):] for line in lines if line.startswith("then: ")), None)

    def logged(self):
        with open(self.log) as f:
            return [line[6:] for line in f.read().splitlines()[1:]]

    def report(self, block):
        path = os.path.join(self.s.project, "reports", "pr-11-babysitter-1.md")
        with open(path, "w") as f:
            f.write("# Babysitter\n\n## Verdict\n" + block)
        return path


class StartTest(BabysitCase):
    def test_background_wait_outside_a_drive_pass(self):
        out = self.ok("start", 11)
        self.assertRegex(self.action(out), r"^wait background python3 \S+/ci-wait\.py github\.com/o/r 11 60 "
                                           r"--factory \S+ --bound 3600$")
        self.assertIn(" waited ", self.then(out))
        self.assertTrue(self.then(out).endswith(" 11 <exit> <line>"))

    def test_foreground_checks_evidence_in_a_drive_pass(self):
        out = self.ok("start", 11, drive=True)
        self.assertRegex(self.action(out), r"^wait foreground python3 \S+/checks-evidence\.py github\.com/o/r 11 "
                                           + S1 + r" \S+$")

    def test_fills_an_absent_head_from_gh(self):
        self.record({11: {}})
        self.ok("start", 11, drive=True)
        self.assertEqual(self.entry(11)["headSha"], NEW)

    def test_failed_head_read_is_exit_2_and_writes_nothing(self):
        self.record({11: {}})
        self.gh({}, code=1)
        done = self.call("start", 11)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertNotIn("headSha", self.entry(11))


class WaitedTest(BabysitCase):
    def test_green_logs_and_moves_up_when_merging_is_off(self):
        out = self.ok("waited", 11, "0", "ok")
        self.assertIn("#11 babysit: GREEN at " + S1, self.logged())
        self.assertRegex(self.action(out), r"^wait background python3 \S+ github\.com/o/r 12 ")

    def test_green_at_the_top_is_done(self):
        out = self.ok("waited", 12, "0", "ok")
        self.assertEqual(out, ["action: done"])

    def test_green_qualifies_with_the_waits_evidence(self):
        self.set_merge("low")
        out = self.ok("waited", 11, "0", "#11: qualified at x")
        self.assertRegex(self.action(out), r"^qualify python3 \S+/merge\.py qualify github\.com/o/r 11 \S+ babysit "
                                           r"\S+ <gate> '0:#11: qualified at x'$")
        self.assertTrue(self.then(out).split()[2] == "up")

    def test_green_with_require_checks_false_passes_none(self):
        self.set_merge("low", "false")
        out = self.ok("waited", 11, "0", "ok")
        self.assertTrue(self.action(out).endswith("<gate> none"))

    def test_bound_ends_the_walk(self):
        out = self.ok("waited", 11, "124", "pending: test")
        self.assertEqual(out, ["action: done"])
        self.assertIn("#11 babysit: pending at bound (pending: test)", self.logged())

    def test_config_exit_is_an_issue_and_a_handoff(self):
        out = self.ok("waited", 11, "5", "unreadable")
        self.assertTrue(out[0].startswith("needs-you: #11 not babysat"))
        self.assertEqual(out[-1], "action: done")
        self.assertTrue(any(line.startswith("issue: #11") for line in self.logged()))

    def test_failure_launches_the_babysitter(self):
        self.record({11: {"headSha": S1, "rerunTally": {"test": 2}}})
        self.ci(("lint", "pass"), ("e2e / chrome", "fail"), ("slow", "pending"), ("old", "cancel"))
        out = self.ok("waited", 11, "1", "fail")
        report = os.path.join(self.s.project, "reports", "pr-11-babysitter-1.md")
        self.assertEqual(out[:-1], [f'action: launch babysitter 11 {S1} {{"test":2}} {report}', "brief: branch: b11",
                                    "brief: failed: e2e / chrome (fail) run 101 job 201"])
        self.assertTrue(self.then(out).endswith(" 11 <report>"))

    def test_a_required_check_that_was_cancelled_or_skipped_failed(self):
        self.require("ci", "e2e")
        self.ci(("ci", "cancel"), ("e2e", "skipping"), ("docs", "skipping"))
        out = self.ok("waited", 11, "1", "fail")
        self.assertEqual(out[2:4], ["brief: failed: ci (cancel) run 100 job 200", "brief: failed: e2e (skipping) run 101 job 201"])
        self.assertEqual(len(out), 5)

    def test_a_pr_that_is_no_longer_the_one_watched_moves_the_walk_up(self):
        for fields, log in (({"state": "CLOSED"}, "closed (PR is CLOSED)"), ({"state": "MERGED"}, "closed (PR is MERGED)"),
                            ({"isDraft": False}, "ready (PR is no longer a draft)"),
                            ({"headRefOid": NEW}, f"moved (head is {NEW}, expected {S1})")):
            with self.subTest(log):
                self.ci(("ci", "fail"), **fields)
                out = self.ok("waited", 11, "1", "fail")
                self.assertRegex(self.action(out), r"^wait background \S+ \S+ github\.com/o/r 12 ")
                self.assertEqual(self.logged()[-1], "#11 babysit: STOPPED " + log)
                self.assertEqual(self.entry(11)["headSha"], S1)

    def test_checks_still_going_or_a_required_one_absent_wait_again(self):
        for names, checks in (((), [("ci", "pending"), ("lint", "pass")]), (("ci",), [("lint", "pass")]), (("ci",), [])):
            with self.subTest(names=names, checks=checks):
                self.require(*names)
                self.ci(*checks)
                out = self.ok("waited", 11, "1", "x")
                self.assertRegex(self.action(out), r"^wait background \S+ \S+ github\.com/o/r 11 ")
                self.assertNotIn("GREEN", " ".join(self.logged()))

    def test_checks_that_pass_after_all_are_green_without_evidence(self):
        self.ci(("ci", "pass"), ("docs", "skipping"))
        self.assertRegex(self.action(self.ok("waited", 11, "1", "x")), r"^wait background \S+ \S+ github\.com/o/r 12 ")
        self.assertEqual(self.logged()[-1], "#11 babysit: GREEN at " + S1)
        self.set_merge("low")
        out = self.ok("waited", 11, "1", "x")
        self.assertRegex(self.action(out), r"^wait foreground python3 \S+/checks-evidence\.py ")
        self.assertIn(" evidence ", self.then(out))

    def test_a_head_with_no_checks_is_read_five_times_then_handed_off(self):
        self.ci()
        out = self.ok("waited", 11, "1", "x")
        self.assertEqual(out, ["needs-you: #11 not babysat: GitHub shows no checks on its head", "action: done"])
        reads = [c for c in ghstub.calls(os.path.join(self.s.root, "bin")) if "/check-runs?" in c[-1]]
        self.assertEqual(len(reads), 5)

    def test_unreadable_required_checks_are_a_config_exit(self):
        self.require("[")
        self.ci(("ci", "fail"))
        out = self.ok("waited", 11, "1", "x")
        self.assertTrue(out[0].startswith("needs-you: #11 not babysat: fix autoMerge.requiredChecks"))

    def test_a_failed_read_is_exit_2(self):
        self.gh({}, code=1)
        done = self.call("waited", 11, "1", "x")
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("gh api pulls/11", done.stderr)

    def test_bad_exit_is_usage(self):
        self.assertEqual(self.call("waited", 11, "x", "y").returncode, 2)


class VerdictTest(BabysitCase):
    def test_evidence_is_passed_to_qualify(self):
        self.set_merge("low")
        out = self.ok("evidence", 11, "124", "pending")
        self.assertTrue(self.action(out).endswith("<gate> 124:pending"))

    def test_evidence_config_exit(self):
        self.set_merge("low")
        self.assertEqual(self.ok("evidence", 11, "5", "bad")[-1], "action: done")

    def test_reran_stores_the_tally_and_waits(self):
        out = self.ok("verdict", 11, self.report('verdict: RERAN\ntally: {"test": 1}\n'))
        self.assertEqual(self.entry(11)["rerunTally"], {"test": 1})
        self.assertTrue(self.action(out).startswith("wait background "))

    def test_fixed_with_a_pr_above_goes_to_rebases(self):
        out = self.ok("verdict", 11, self.report(f"verdict: FIXED\nhead: {NEW}\n"))
        self.assertEqual(out, [f"action: rebases fixed eng-1-low {S1}"])
        self.assertEqual(self.entry(11)["headSha"], NEW)

    def test_fixed_at_the_top_waits_on_the_new_head(self):
        out = self.ok("verdict", 12, self.report(f"verdict: FIXED\nhead: {NEW}\n"), drive=True)
        self.assertIn(f" 12 {NEW} ", self.action(out))

    def test_scoped_escalate_is_rework(self):
        path = self.report("verdict: ESCALATE\nscope: scoped\nreason: a.py:3\n")
        self.assertEqual(self.ok("verdict", 11, path), [f"action: rework T-1 {path}"])

    def test_unscoped_escalate_is_a_handoff(self):
        out = self.ok("verdict", 11, self.report("verdict: ESCALATE\nscope: unscoped\nreason: infra\n"))
        self.assertTrue(out[0].startswith("needs-you: #11 CI: infra"))
        self.assertEqual(out[-1], "action: done")

    def test_unparsed_relaunches_once_then_hands_off(self):
        path = self.report("verdict: MAYBE\n")
        self.ci(("ci", "fail"))
        out = self.ok("verdict", 11, path)
        self.assertTrue(self.action(out).startswith("launch babysitter 11 "))
        self.assertIn("brief: failed: ci (fail) run 100 job 200", out)
        self.assertTrue(self.then(out).endswith("<report> --retry"))
        out = self.ok("verdict", 11, path, "--retry")
        self.assertTrue(out[0].startswith("needs-you: #11 babysitter report unparsed twice"))
        self.assertEqual(out[-1], "action: done")


class UpTest(BabysitCase):
    def test_two_prs_above_is_exit_2(self):
        self.gh({"eng-1-low": [12, 13]})
        done = self.call("up", 11)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("more than one open PR", done.stderr)

    def test_a_failed_list_is_exit_2_and_never_the_end_of_the_walk(self):
        self.gh({}, code=1)
        done = self.call("up", 11)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("gh api pulls?state=open&base=eng-1-low", done.stderr)

    def test_no_row_is_exit_2(self):
        self.assertEqual(self.call("up", 99).returncode, 2)


if __name__ == "__main__":
    unittest.main()

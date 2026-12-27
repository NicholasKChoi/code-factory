import json
import os
import re
import shutil
import subprocess
import sys
import types
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, WORKTREE_ROOT, ScratchCase
import ghstub

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import gate  # noqa: E402

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "gate.py")
REPO = "github.com/owner/repo"
GROUP = "M1"
GH_STUB = """#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
listing = sys.argv[1] == "api" and "/pulls?" in sys.argv[-1]
sys.stdout.write("[]" if listing else "")
sys.exit(0 if listing else 1)
"""


class GateCase(ScratchCase):
    """Two new tested tasks, ENG-2 on ENG-1, each with a task checkout one commit ahead of main."""

    def setUp(self):
        super().setUp()
        with open(os.path.join(self.s.root, "bin", "gh"), "w") as f:
            f.write(GH_STUB)
        os.chmod(os.path.join(self.s.root, "bin", "gh"), 0o755)
        self.log = os.path.join(self.s.project, "reports", "run-1.md")
        os.makedirs(os.path.dirname(self.log), exist_ok=True)
        with open(self.log, "w") as f:
            f.write("mode: run\n")
        self.repo_md = os.path.join(self.s.factory, "REPO.md")

    def row(self, tid, risk="low", deps="", status="tested"):
        branch = tid.lower()
        self.s.add_row(id=tid, title="t", milestone=GROUP, status=status, branch=branch, risk=risk,
                       dependsOn=deps)
        path = self.checkout(branch)
        base = re.split(r"[\s,]+", deps)[-1].lower() if deps else "origin/main"
        self.s.run("scripts/checkout.py", "task", self.s.project, branch, base, check=True)
        self.s.commit(path, "own-" + branch, "own\n", "own " + branch)
        return self.tip(branch)

    def two(self, risk="low"):
        self.row("ENG-1", risk)
        self.row("ENG-2", risk, deps="ENG-1")

    def checkout(self, branch):
        return os.path.join(self.s.factory, WORKTREE_ROOT, branch)

    def tip(self, branch):
        return self.s.git("rev-parse", "refs/heads/" + branch, cwd=self.checkout(branch))

    def cells(self, tid):
        done = self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "list",
                          "status", "pr", "branchTip", check=True)
        for line in done.stdout.splitlines():
            f = line.split("\t")
            if f[0] == tid:
                return dict(zip(("id", "status", "pr", "branchTip"), f))
        raise AssertionError(tid)

    def set_repo(self, key, value):
        with open(self.repo_md) as f:
            text = f.read()
        text = re.sub(r"(?m)^(\s*)%s:.*$" % key, lambda m: "%s%s: %s" % (m.group(1), key, value), text)
        with open(self.repo_md, "w") as f:
            f.write(text)

    def gate(self, *args, code=0, script=SCRIPT):
        done = subprocess.run(["python3", script, *args], cwd=self.s.code, env=self.s.env,
                              capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout.splitlines()

    def start(self, script=SCRIPT):
        return self.gate("start", self.s.project, self.log, REPO, GROUP, script=script)

    def call(self, sub, *args):
        return self.gate(sub, self.s.project, GROUP, *args)

    def action(self, lines):
        return next(line for line in lines if line.startswith("action: "))[len("action: "):]

    def brief(self, lines):
        return [line[len("brief: "):] for line in lines if line.startswith("brief: ")]

    def report(self, name, body):
        path = os.path.join(self.s.project, "reports", name)
        with open(path, "w") as f:
            f.write(body)
        return path

    def suite_pass(self):
        return self.report("s.md", "## Verdict\nverdict: PASS\nsha: %s\nenvironment: ok\n" % self.tip("eng-2"))

    def logged(self):
        with open(self.log) as f:
            return f.read()


class StartTest(GateCase):
    def test_no_candidate_is_done(self):
        self.assertEqual(self.start(), ["action: done"])

    def test_low_batch_skips_simplify_and_launches_the_suite_on_the_top(self):
        self.two()
        out = self.start()
        report = os.path.join(self.s.project, "reports", "batch-ENG-1-ENG-2-suite-1.md")
        self.assertEqual(self.action(out), "launch suite haiku %s %s" % (self.tip("eng-2"), report))
        self.assertRegex(out[-1], r"^then: python3 \S+/gate\.py suited \S+ M1 <report>$")
        self.assertEqual(self.cells("ENG-1")["branchTip"], self.tip("eng-1"))
        self.assertIn("batch-ENG-1-ENG-2: ENG-1(new) ENG-2(new), risk low, simplify none", self.logged())

    def test_high_batch_launches_simplify_with_the_members_bottom_up(self):
        self.two("high")
        out = self.start()
        self.assertTrue(self.action(out).startswith("launch simplify sonnet "))
        self.assertEqual(self.brief(out), ["eng-1 %s trim" % self.checkout("eng-1"),
                                           "eng-2 %s trim base=eng-1" % self.checkout("eng-2")])

    def test_independent_members_carry_no_base(self):
        self.row("ENG-1", "high")
        self.row("ENG-2", "high")
        out = self.start()
        self.assertEqual(self.brief(out), ["eng-1 %s trim" % self.checkout("eng-1"),
                                           "eng-2 %s trim" % self.checkout("eng-2")])

    def test_base_is_the_member_depended_on_not_the_one_below(self):
        self.row("ENG-1", "high")
        self.row("ENG-2", "high")
        self.row("ENG-3", "high", deps="ENG-1")
        out = self.start()
        self.assertEqual(self.brief(out), ["eng-1 %s trim" % self.checkout("eng-1"),
                                           "eng-2 %s trim" % self.checkout("eng-2"),
                                           "eng-3 %s trim base=eng-1" % self.checkout("eng-3")])

    def test_base_is_the_last_dependency_bottom_up(self):
        self.row("ENG-1", "high")
        self.row("ENG-2", "high")
        self.row("ENG-3", "high", deps="ENG-2, ENG-1")
        out = self.start()
        self.assertEqual(self.brief(out)[2], "eng-3 %s trim base=eng-2" % self.checkout("eng-3"))

    def stubbed_gate(self, body, name="batch-risk.py"):
        root = os.path.join(self.s.root, "plugin")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), os.path.join(root, "scripts"))
        with open(os.path.join(root, "scripts", name), "w") as f:
            f.write(body)
        return os.path.join(root, "scripts", "gate.py")

    def failing_checkout(self, from_call):
        """A gate copy whose checkout.py runs the real one until call `from_call`, which exits 4."""
        counter = os.path.join(self.s.root, "checkout-calls")
        real = os.path.join(PLUGIN_ROOT, "scripts", "checkout.py")
        return self.stubbed_gate(
            "import os, sys\n"
            f"n = (int(open({counter!r}).read()) if os.path.exists({counter!r}) else 0) + 1\n"
            f"open({counter!r}, 'w').write(str(n))\n"
            f"if n >= {from_call}:\n"
            "    print('checkout.py: stub refusal', file=sys.stderr)\n"
            "    sys.exit(4)\n"
            f"os.execv(sys.executable, [sys.executable, {real!r}, *sys.argv[1:]])\n", "checkout.py")

    def open_pr_member(self):
        """ENG-1, tested, with an open PR whose recorded head is not its tip: a member the gate syncs."""
        self.s.add_row(id="ENG-1", title="t", milestone=GROUP, status="tested", branch="eng-1", risk="low", pr="21")
        self.s.run("scripts/checkout.py", "task", self.s.project, "eng-1", "origin/main", check=True)
        self.s.commit(self.checkout("eng-1"), "own-eng-1", "own\n", "own eng-1")
        with open(os.path.join(self.s.project, "checkpoint.json"), "w") as f:
            json.dump({"openPRs": {"21": {"headSha": "0" * 40}}}, f)

    def test_a_failed_sync_stop_names_checkout_py(self):
        self.open_pr_member()
        out = self.start(self.failing_checkout(1))
        stops = [line for line in out + self.logged().splitlines() if "sync of eng-1" in line]
        self.assertTrue(stops, out)
        for line in stops:
            self.assertIn("ENG-1 sync of eng-1 stopped (checkout.py exit 4): checkout.py: stub refusal", line)
            self.assertNotIn("checkout.sh", line)

    def test_a_failed_re_check_names_checkout_py(self):
        self.open_pr_member()
        script = self.failing_checkout(2)
        self.assertTrue(self.action(self.start(script)).startswith("launch suite "))
        report = self.report("s.md", "## Verdict\nverdict: PASS\nsha: %s\nenvironment: ok\n" % self.tip("eng-1"))
        out = self.gate("suited", self.s.project, GROUP, report, script=script)
        stops = [line for line in out + self.logged().splitlines() if "re-check" in line]
        self.assertTrue(stops, out)
        for line in stops:
            self.assertIn("ENG-1 re-check: checkout.py task exit 4: checkout.py: stub refusal", line)
            self.assertNotIn("checkout.sh", line)

    def test_failing_batch_risk_treats_every_member_as_high(self):
        self.two("low")
        out = self.start(self.stubbed_gate("import sys\nprint('boom', file=sys.stderr)\nsys.exit(3)\n"))
        self.assertIn("issue: batch-risk.py exit 3: boom; every member treated as high", self.logged())
        self.assertIn("risk high, simplify run", self.logged())
        self.assertEqual(self.brief(out), ["eng-1 %s trim" % self.checkout("eng-1"),
                                           "eng-2 %s trim base=eng-1" % self.checkout("eng-2")])

    def test_unknown_risk_word_warning_names_the_script(self):
        self.row("ENG-1", "hgih")
        out = self.start()
        self.assertIn("issue: batch-risk.py: batch-risk.py: unknown risk 'hgih' for eng-1; counted as high", self.logged())
        self.assertTrue(self.action(out).startswith("launch simplify "))


class SimplifyTest(GateCase):
    def setUp(self):
        super().setUp()
        self.two("high")
        self.start()

    def test_stop_line_ends_the_gate(self):
        out = self.call("simplified", self.report("p.md", "simplify-stop: eng-2 rebase of own eng-2\n"))
        self.assertTrue(out[0].startswith("needs-you: batch-ENG-1-ENG-2 simplify stopped at eng-2"))
        self.assertEqual(out[-1], "action: done")

    def test_proof_pass_goes_to_the_suite(self):
        body = "".join("simplify-proof: %s commit %s\n" % (b, self.tip(b)) for b in ("eng-1", "eng-2"))
        out = self.call("simplified", self.report("p.md", body))
        self.assertTrue(self.action(out).startswith("launch suite "))

    def test_relaunch_of_both_members_keeps_the_upper_members_base(self):
        out = self.call("simplified", self.report("p.md", ""))
        self.assertTrue(self.action(out).startswith("launch simplify "))
        self.assertEqual(self.brief(out), ["eng-1 %s trim" % self.checkout("eng-1"),
                                           "eng-2 %s trim base=eng-1" % self.checkout("eng-2")])

    def test_missing_proof_relaunches_once_then_stops(self):
        body = "simplify-proof: eng-1 commit %s\n" % self.tip("eng-1")
        out = self.call("simplified", self.report("p.md", body))
        self.assertTrue(self.action(out).startswith("launch simplify "))
        self.assertEqual(self.brief(out), ["eng-2 %s trim" % self.checkout("eng-2")])
        out = self.call("simplified", self.report("p2.md", ""))
        self.assertTrue(out[0].startswith("needs-you: batch-ENG-1-ENG-2 simplify: no proof for eng-2"))
        self.assertEqual(out[-1], "action: done")


class SuiteTest(GateCase):
    def setUp(self):
        super().setUp()
        self.two()
        self.start()

    def test_pass_launches_tech_lead_with_the_brief(self):
        out = self.call("suited", self.suite_pass())
        self.assertTrue(self.action(out).startswith("launch tech-lead sonnet "))
        self.assertEqual(self.brief(out), ["batch ENG-1-ENG-2 (scratch tech-lead-ENG-1-ENG-2)",
                                           "ENG-1 eng-1 -> main new risk low",
                                           "ENG-2 eng-2 -> eng-1 new risk low"])

    def test_spec_gap_sets_needs_spec_and_ends(self):
        body = ("## Verdict\nverdict: FAIL\nsha: abc1234\nenvironment: ok\nfail: ENG-2 spec-gap\n")
        out = self.call("suited", self.report("s.md", body))
        self.assertEqual(out, ["action: done"])
        self.assertEqual(self.cells("ENG-2")["status"], "needs_spec")
        self.assertEqual(self.cells("ENG-1")["status"], "tested")

    def test_environmental_reruns_once(self):
        body = "## Verdict\nverdict: FAIL\nsha: abc1234\nenvironment: ok\nfail: ENG-1 environmental\n"
        self.assertTrue(self.action(self.call("suited", self.report("s.md", body))).startswith("launch suite "))
        out = self.call("suited", self.report("s2.md", body))
        self.assertTrue(out[0].startswith("needs-you: batch-ENG-1-ENG-2 suite: environmental"))

    def test_blocker_blocks_every_member(self):
        self.call("suited", self.report("s.md", "## Verdict\nverdict: BLOCKER\n"))
        self.assertEqual([self.cells(t)["status"] for t in ("ENG-1", "ENG-2")], ["blocked", "blocked"])

    def test_unparsed_reruns_once_then_stops(self):
        path = self.report("s.md", "nothing\n")
        self.assertTrue(self.action(self.call("suited", path)).startswith("launch suite "))
        self.assertEqual(self.call("suited", path)[-1], "action: done")


class TechLeadTest(GateCase):
    def setUp(self):
        super().setUp()
        self.two()
        self.start()
        self.call("suited", self.suite_pass())
        for b in ("eng-1", "eng-2"):
            self.s.git("push", "-q", "origin", b, cwd=self.checkout(b))

    def opened(self):
        return self.report("t.md", "## Verdict\nverdict: OPENED\npr: ENG-1 21 %s new\npr: ENG-2 22 %s new\n" % (
            self.tip("eng-1"), self.tip("eng-2")))

    def test_opened_records_heads_rows_and_starts_babysitting(self):
        out = self.call("led", self.opened())
        self.assertEqual(out, ["action: babysit 21"])
        self.assertEqual((self.cells("ENG-1")["status"], self.cells("ENG-1")["pr"]), ("in_review", "21"))
        with open(os.path.join(self.s.project, "checkpoint.json")) as f:
            self.assertEqual(json.load(f)["openPRs"]["22"]["headSha"], self.tip("eng-2"))

    def test_merge_queue_without_babysit(self):
        self.set_repo("babysit", "false")
        self.set_repo("maxMergeRisk", '"low"')
        self.set_repo("requireChecks", "false")
        out = self.call("led", self.opened())
        self.assertRegex(self.action(out), r"^qualify python3 \S+/merge\.py qualify \S+ 21 \S+ batch \S+ <gate> none$")
        out = self.call("next")
        self.assertIn(" 22 ", self.action(out))
        self.assertEqual(self.call("next"), ["action: done"])

    def test_merge_queue_with_checks_waits_first(self):
        self.set_repo("babysit", "false")
        self.set_repo("maxMergeRisk", '"low"')
        out = self.call("led", self.opened())
        self.assertRegex(self.action(out), r"^wait foreground python3 \S+/checks-evidence\.py \S+ 21 ")
        out = self.call("checked", "0", "#21: qualified at x")
        self.assertTrue(self.action(out).endswith("<gate> '0:#21: qualified at x'"))

    def test_needs_spec_names_the_gap_task(self):
        body = "## Spec gaps\n\n- ENG-2 has no test for x [owner]\n\n## Verdict\nverdict: NEEDS_SPEC\n"
        self.assertEqual(self.call("led", self.report("t.md", body)), ["action: done"])
        self.assertEqual((self.cells("ENG-1")["status"], self.cells("ENG-2")["status"]), ("tested", "needs_spec"))

    def test_human_review_without_push_is_a_stop(self):
        out = self.call("led", self.report("t.md", "## Verdict\nverdict: NEEDS_HUMAN_REVIEW\n"))
        self.assertTrue(out[0].startswith("needs-you: batch-ENG-1-ENG-2 tech-lead NEEDS_HUMAN_REVIEW"))
        self.assertEqual(self.cells("ENG-1")["status"], "tested")

    def test_unparsed_continues_once(self):
        path = self.report("t.md", "no block\n")
        self.assertTrue(self.action(self.call("led", path)).startswith("continue tech-lead %s " % path))
        self.assertEqual(self.call("led", path)[-1], "action: done")


class UsageTest(GateCase):
    def test_no_state_is_exit_2(self):
        self.gate("suited", self.s.project, GROUP, "x", code=2)

    def test_bad_arguments(self):
        self.gate("start", "relative", self.log, REPO, GROUP, code=2)
        self.gate("bogus", self.s.project, GROUP, code=2)



class PrsAboveTest(ScratchCase):
    def test_only_open_prs_into_the_branch_and_none_when_the_read_fails(self):
        def pr(n, head, base, state="OPEN"):
            return dict(number=n, state=state, isDraft=True, mergedAt=None, headRefName=head, baseRefName=base)
        bin_dir = os.path.join(self.s.root, "bin")
        ghstub.install(bin_dir)
        g = types.SimpleNamespace(d={"repo": REPO})
        prs = [pr(4, "up", "eng-1"), pr(3, "shut", "eng-1", "CLOSED"), pr(2, "eng-1", "main")]
        with mock.patch.dict(os.environ, {"PATH": bin_dir + os.pathsep + os.environ["PATH"]}):
            ghstub.answer(bin_dir, prs)
            self.assertEqual(gate.gh_above(g, "eng-1"), [(4, "up")])
            self.assertEqual(gate.gh_above(g, "up"), [])
            ghstub.answer(bin_dir, [], code=1)
            self.assertEqual(gate.gh_above(g, "eng-1"), [])


if __name__ == "__main__":
    unittest.main()

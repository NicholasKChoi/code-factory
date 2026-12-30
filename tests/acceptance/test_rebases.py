import json
import os
import re
import shutil
import stat
import subprocess
import sys
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT, WORKTREE_ROOT, ScratchCase

REPO = "github.com/o/r"
OLD, NEW1, NEW2, NEW3 = "0" * 40, "1" * 40, "2" * 40, "3" * 40
# A stack on eng-1: #12 eng-2 and #13 eng-3 above #11 eng-1.
STACK = (("T-1", "eng-1", 11), ("T-2", "eng-2", 12), ("T-3", "eng-3", 13))
REBASE_STUB = """#!/usr/bin/env python3
import json, os, sys
here = %r
with open(os.path.join(here, "rebase-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.path.join(here, "rebase-out.json")) as f:
    out = json.load(f)
sys.stdout.write(out.get("stdout", ""))
sys.stderr.write(out.get("stderr", ""))
sys.exit(out.get("code", 0))
"""
GH_STUB = """#!/usr/bin/env python3
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
if "/pulls?" in sys.argv[-1]:
    with open(os.path.join(here, "gh-prs.json")) as f:
        sys.stdout.write(f.read())
    sys.exit(0)
if "PATCH" not in sys.argv and "/pulls/" in sys.argv[-1]:
    with open(os.path.join(here, "gh-prs.json")) as f:
        prs = {str(p["number"]): p for p in json.load(f)}
    sys.stdout.write(json.dumps(prs[sys.argv[-1].rsplit("/", 1)[1]]))
sys.exit(0)
"""


class RebasesCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.plugin = os.path.join(self.s.root, "plugin")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), os.path.join(self.plugin, "scripts"))
        shutil.copytree(os.path.join(PLUGIN_ROOT, "agents"), os.path.join(self.plugin, "agents"))
        self.scripts = os.path.join(self.plugin, "scripts")
        self.write_exec(os.path.join(self.scripts, "rebase.py"), REBASE_STUB % self.scripts)
        self.write_exec(os.path.join(self.s.root, "bin", "gh"), GH_STUB)
        self.log = os.path.join(self.s.project, "reports", "run-1.md")
        os.makedirs(os.path.dirname(self.log), exist_ok=True)
        with open(self.log, "w") as f:
            f.write("mode: run\n")
        self.checkpoint = os.path.join(self.s.project, "checkpoint.json")

    def write_exec(self, path, text):
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def stack(self, heads=None):
        for tid, branch, pr in STACK:
            self.s.add_row(id=tid, title="t", branch=branch, pr=pr, status="in_review")
        self.record({pr: {"headSha": (heads or {}).get(pr, OLD)} for _, _, pr in STACK})
        self.prs([(11, "eng-1", "main"), (12, "eng-2", "eng-1"), (13, "eng-3", "eng-2")])

    def prs(self, triples):
        with open(os.path.join(self.s.root, "bin", "gh-prs.json"), "w") as f:
            json.dump([dict(ghstub.rest_pr(number=n), head={"ref": h, "sha": OLD}, base={"ref": b})
                       for n, h, b in triples], f)

    def record(self, prs):
        with open(self.checkpoint, "w") as f:
            json.dump({"openPRs": {str(k): v for k, v in prs.items()}}, f)

    def head(self, pr):
        with open(self.checkpoint) as f:
            return json.load(f)["openPRs"][str(pr)].get("headSha")

    def rebase_out(self, code=0, stdout="", stderr=""):
        with open(os.path.join(self.scripts, "rebase-out.json"), "w") as f:
            json.dump({"code": code, "stdout": stdout, "stderr": stderr}, f)

    def rebase_calls(self):
        path = os.path.join(self.scripts, "rebase-calls")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def gh_calls(self):
        path = os.path.join(self.s.root, "bin", "gh-calls")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return [json.loads(line) for line in f]

    def run_script(self, *args, code=0):
        done = subprocess.run([sys.executable, os.path.join(self.scripts, "rebases.py"), *args],
                              cwd=self.s.code, env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout.splitlines()

    def start(self, *args, code=0):
        return self.run_script("start", self.s.project, self.log, REPO, *args, code=code)

    def then(self, lines, report):
        line = next(x for x in lines if x.startswith("then: "))
        words = line[len("then: "):].split()
        self.assertEqual(words[0], "python3")
        args = [report if w == "<report>" else w for w in words[2:]]
        return self.run_script(*args)

    def action(self, lines):
        return next(x for x in lines if x.startswith("action: "))[len("action: "):]

    def brief(self, lines):
        return dict(x[len("brief: "):].split(": ", 1) for x in lines
                    if x.startswith("brief: ") and not x.startswith("brief: script: "))

    def report(self, body):
        path = os.path.join(self.s.project, "reports", "rebase-report.md")
        with open(path, "w") as f:
            f.write("# Rebase\n\n## Verdict\n" + body)
        return path

    def logged(self):
        with open(self.log) as f:
            return f.read()

    def pushed(self, *pairs):
        return "".join("pushed %s %s from %s\n" % (b, sha, OLD) for b, sha in pairs)


class StackTest(RebasesCase):
    def setUp(self):
        super().setUp()
        self.stack()

    def test_clean_update_push_records_heads_and_starts_babysitting_at_the_pushed_pr(self):
        self.rebase_out(0, self.pushed(("eng-2", NEW2), ("eng-3", NEW3)) + "action: babysit-start\n",
                        "rebase.py: head of eng-3 not recorded\n")
        self.record({11: {"headSha": NEW1}, 12: {"headSha": NEW2}, 13: {"headSha": OLD}})
        out = self.start("update-push", "eng-1", OLD, "--pushed", "eng-1", "eng-2", "eng-3")
        self.assertEqual(out, ["action: babysit 11"])
        call = self.rebase_calls()[0]
        self.assertEqual(call[1:], ["--caller", "update-push", "eng-1", OLD, "eng-2", "eng-3"])
        self.assertEqual(self.head(13), NEW3)

    def test_a_failing_babysit_start_is_an_issue_and_a_needs_you_line_naming_the_py(self):
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        with open(repo_md, "w") as f:
            f.write(re.sub(r"(?m)^babysit:.*$", "babysit: yes", text))
        self.rebase_out(0, self.pushed(("eng-2", NEW2), ("eng-3", NEW3)) + "action: babysit-start\n")
        self.record({11: {"headSha": NEW1}, 12: {"headSha": NEW2}, 13: {"headSha": OLD}})
        out = self.start("update-push", "eng-1", OLD, "--pushed", "eng-1", "eng-2", "eng-3")
        reason = "babysit-start.py exit 1: babysit-start.py: REPO.md babysit is 'yes', not true or false"
        self.assertIn("issue: " + reason, self.logged())
        self.assertIn("needs-you: babysitting not started for #11 #12 #13: " + reason, out)
        self.assertNotIn("action: babysit 11", out)

    def test_a_head_not_recorded_line_of_either_name_records_the_pushed_head(self):
        for name in ("rebase.sh", "rebase.py"):
            with self.subTest(name):
                self.rebase_out(0, self.pushed(("eng-2", NEW2), ("eng-3", NEW3)) + "action: babysit-start\n",
                                "%s: head of eng-3 not recorded\n" % name)
                self.record({11: {"headSha": NEW1}, 12: {"headSha": NEW2}, 13: {"headSha": OLD}})
                out = self.start("update-push", "eng-1", OLD, "--pushed", "eng-1", "eng-2", "eng-3")
                self.assertEqual(out, ["action: babysit 11"])

    def test_unknown_old_tip_launches_the_agent_for_the_whole_stack(self):
        out = self.start("update-push", "eng-1", "none", "eng-2", "eng-3")
        self.assertTrue(self.action(out).startswith("launch rebase sonnet "))
        self.assertEqual(self.brief(out), {"case": "whole-stack", "parent": "eng-1", "old-tip": "unknown",
                                           "children": "eng-2 eng-3"})
        self.assertEqual(self.rebase_calls(), [])
        done = self.then(out, self.report("verdict: DONE\npushed: eng-2 %s\npushed: eng-3 %s\n" % (NEW2, NEW3)))
        self.assertEqual(done, ["action: babysit 11"])
        self.assertEqual((self.head(12), self.head(13)), (NEW2, NEW3))

    def test_conflict_launches_the_agent_from_the_stopped_child(self):
        self.rebase_out(3, self.pushed(("eng-2", NEW2)) + "conflict eng-3: x; unprocessed above: none\n"
                        "action: rebase-agent from eng-3\n")
        out = self.start("direct", "eng-1", OLD, "eng-2", "eng-3")
        b = self.brief(out)
        self.assertEqual((b["case"], b["children"]), ("conflict", "eng-3"))
        self.assertIn("brief: script: conflict eng-3: x; unprocessed above: none", out)

    def test_aborted_agent_is_needs_you_and_babysits_only_the_rebased_children(self):
        self.rebase_out(3, self.pushed(("eng-2", NEW2)) + "action: rebase-agent from eng-3\n",
                        "rebase.py: head of eng-2 not recorded\n")
        out = self.start("direct", "eng-1", OLD, "eng-2", "eng-3")
        done = self.then(out, self.report("verdict: ABORTED\nat: eng-3\nreason: semantic conflict\n"))
        self.assertTrue(done[0].startswith("needs-you: rebase direct aborted at eng-3"))
        self.assertEqual(done[-1], "action: babysit 12")

    def test_unparsed_report_is_resumed_once_then_needs_you(self):
        self.rebase_out(3, "action: rebase-agent from eng-2\n")
        out = self.start("direct", "eng-1", OLD, "eng-2", "eng-3")
        bad = self.report("verdict: MAYBE\n")
        again = self.then(out, bad)
        self.assertTrue(self.action(again).startswith("continue rebase %s " % bad))
        self.assertTrue(again[-1].endswith(" --retry"))
        final = self.then(again, bad)
        self.assertTrue(final[0].startswith("needs-you: "))
        self.assertEqual(final[-1], "action: done")

    def test_script_needs_you_quotes_its_output(self):
        self.rebase_out(1, "failed eng-2: fetch; unprocessed above: eng-3\naction: needs-you\n")
        out = self.start("direct", "eng-1", OLD, "eng-2", "eng-3")
        self.assertIn("failed eng-2: fetch", out[0])
        self.assertEqual(out[-1], "action: done")

    def test_fixed_finds_the_children_and_restarts_the_fixed_pr(self):
        self.rebase_out(0, self.pushed(("eng-2", NEW2), ("eng-3", NEW3)) + "action: babysit-start\n")
        self.record({11: {"headSha": NEW1}, 12: {"headSha": NEW2}, 13: {"headSha": NEW3}})
        out = self.start("fixed", "eng-1", OLD)
        self.assertEqual(self.rebase_calls()[0][1:], ["--caller", "fixed", "eng-1", OLD, "eng-2", "eng-3"])
        self.assertEqual(out, ["action: babysit 11"])

    def test_fixed_with_two_prs_on_one_branch_is_needs_you(self):
        self.prs([(11, "eng-1", "main"), (12, "eng-2", "eng-1"), (13, "eng-3", "eng-1")])
        out = self.start("fixed", "eng-1", OLD)
        self.assertTrue(out[0].startswith("needs-you: "))
        self.assertEqual(self.rebase_calls(), [])

    def merged_below(self):
        """eng-1 is merged; #12 still sits on it, and rebase.py rebases #12 and #13 cleanly."""
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "T-2",
                   "dependsOn=T-1", check=True)
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "T-3",
                   "dependsOn=T-2", check=True)
        self.prs([(12, "eng-2", "eng-1"), (13, "eng-3", "eng-2")])
        self.rebase_out(0, self.pushed(("eng-2", NEW2), ("eng-3", NEW3)) + "action: bookkeeping\n")
        with open(os.path.join(self.s.project, "PROJECT.md"), "w") as f:
            f.write("---\nstackMarker: cf-stack\n---\n")

    def bodies_patched(self):
        return [c[c.index("PATCH") + 1] for c in self.gh_calls() if any(a.startswith("body=@") for a in c)]

    def test_automerge_retargets_runs_bookkeeping_and_walks_from_the_lowest_child(self):
        self.merged_below()
        out = self.start("automerge", "eng-1", NEW1, "--walk")
        self.assertEqual(self.rebase_calls()[0][1:], ["--caller", "automerge", "main", NEW1, "--merged", "eng-1",
                                                      "eng-2", "eng-3"])
        self.assertIn("base=main", [c[-1] for c in self.gh_calls() if "repos/o/r/pulls/12" in c])
        self.assertEqual(self.bodies_patched(), ["repos/o/r/pulls/12", "repos/o/r/pulls/13"])
        self.assertEqual(out, ["action: babysit 12"])
        self.assertNotIn("issue:", self.logged())

    def test_a_reconciled_merge_runs_bookkeeping_and_babysits_the_children(self):
        self.merged_below()
        self.record({12: {"headSha": NEW2}, 13: {"headSha": NEW3}})
        out = self.start("reconcile", "11", "eng-1", NEW1, "eng-2", "eng-3")
        self.assertEqual(self.bodies_patched(), ["repos/o/r/pulls/12", "repos/o/r/pulls/13"])
        self.assertEqual(out, ["action: babysit 12"])

    def test_bookkeeping_after_the_agent_covers_the_prs_below_the_children_too(self):
        self.merged_below()
        self.prs([(11, "eng-1", "main"), (12, "eng-2", "eng-1"), (13, "eng-3", "eng-2")])
        out = self.start("direct", "eng-2", "none", "eng-3")
        for word, patched in (("DONE", 3), ("ABORTED\nat: eng-3\nreason: x", 6), ("FAILED\nat: eng-3\nreason: x", 6)):
            with self.subTest(word):
                self.then(out, self.report("verdict: %s\n" % word))
                self.assertEqual(self.bodies_patched(), ["repos/o/r/pulls/%d" % n for n in (11, 12, 13)] * (patched // 3))
        self.assertNotIn("issue:", self.logged())

    def test_two_prs_on_one_branch_leave_the_footers_alone(self):
        self.merged_below()
        self.prs([(11, "eng-1", "main"), (12, "eng-2", "eng-1"), (13, "eng-3", "eng-1")])
        out = self.start("direct", "eng-1", "none", "eng-2")
        self.then(out, self.report("verdict: DONE\n"))
        self.assertEqual(self.bodies_patched(), [])
        self.assertIn("issue: rebase bookkeeping: the open PRs around eng-1 are not one line", self.logged())

    def test_failed_bookkeeping_is_an_issue_and_the_walk_goes_on(self):
        self.merged_below()
        os.remove(os.path.join(self.s.project, "PROJECT.md"))
        out = self.start("automerge", "eng-1", NEW1, "--walk")
        self.assertEqual(out, ["action: babysit 12"])
        self.assertIn("issue: rebase bookkeeping: failed: cannot read PROJECT.md", self.logged())

    def test_a_failed_pr_list_is_exit_2_and_never_no_children(self):
        with open(os.path.join(self.s.root, "bin", "gh-prs.json"), "w") as f:
            f.write('{"message": "x"}')
        self.assertEqual(self.start("direct", "eng-1", OLD, code=2), [])
        self.assertEqual(self.rebase_calls(), [])

    def test_no_children_is_done(self):
        out = self.start("direct", "eng-3", OLD)
        self.assertEqual(out, ["action: done"])


class BehindTest(RebasesCase):
    BRANCH = "eng-9"

    def setUp(self):
        super().setUp()
        self.s.git("checkout", "-q", "-b", self.BRANCH)
        self.tip = self.s.commit(self.s.code, "own.txt", "own\n", "own")
        self.s.git("push", "-q", "origin", self.BRANCH)
        self.s.git("checkout", "-q", "main")
        tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(tickets, exist_ok=True)
        with open(os.path.join(tickets, "T-9-x.md"), "w") as f:
            f.write("# T-9: x\n\n## Scope\nthing\n")
        self.s.add_row(id="T-9", title="x", branch=self.BRANCH, pr=9, status="in_review", risk="low",
                       ticket="tickets/T-9-x.md")
        self.record({9: {"headSha": self.tip}})
        self.base = self.s.git("rev-parse", "origin/main")

    def behind(self, *flags):
        return self.start("behind", "9", self.BRANCH, self.base, *flags)

    def cell(self, col):
        done = self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "list", col,
                          check=True)
        return next(line.split("\t")[1] for line in done.stdout.splitlines() if line.startswith("T-9\t"))

    def test_fork_form_resyncs_after_a_clean_push_and_logs_the_behind_line(self):
        self.rebase_out(0, self.pushed((self.BRANCH, NEW1)) + "action: resync %s\n" % self.BRANCH)
        out = self.behind()
        self.assertEqual(self.rebase_calls()[0][1:], ["--caller", "behind", "main", "fork", "--expect", self.tip,
                                                      self.BRANCH])
        self.assertEqual(out, ["action: done"])
        self.assertIn("behind: #9 exit 0 pushed at %s" % self.base, self.logged())
        self.assertTrue(os.path.isdir(os.path.join(self.s.factory, WORKTREE_ROOT, self.BRANCH)))

    def test_conflict_launches_the_one_pr_agent_and_an_abort_sets_a_rebase_rework(self):
        self.rebase_out(3, "conflict eng-9: x; unprocessed above: none\naction: rebase-agent one-pr eng-9\n")
        out = self.behind()
        b = self.brief(out)
        self.assertEqual((b["case"], b["parent"], b["children"]), ("base-behind-conflict", "main", "eng-9"))
        self.assertNotIn("old-tip", b)
        done = self.then(out, self.report("verdict: ABORTED\nat: eng-9\nreason: semantic\n"))
        self.assertEqual(done, ["action: done"])
        self.assertEqual(self.cell("status"), "rework")
        with open(os.path.join(self.s.project, "tickets", "T-9-x.md")) as f:
            self.assertRegex(f.read(), r"## Rework 1 - \S+ \(rebase\)\nSource: reports/rebase-report\.md")
        self.assertIn("behind: #9 exit 3 aborted at", self.logged())

    def test_a_third_rebase_rework_is_a_human_stop(self):
        with open(os.path.join(self.s.project, "tickets", "T-9-x.md"), "a") as f:
            f.write("\n## Rework 1 - 2026-01-01 (rebase)\nx\n\n## Rework 2 - 2026-01-02 (rebase)\nx\n")
        self.rebase_out(3, "action: rebase-agent one-pr eng-9\n")
        out = self.behind()
        done = self.then(out, self.report("verdict: ABORTED\nat: eng-9\nreason: semantic\n"))
        self.assertTrue(done[0].startswith("needs-you: T-9 #9: a third (rebase) rework"))
        self.assertEqual(self.cell("status"), "in_review")

    def test_merge_commit_history_uses_the_merge_form(self):
        self.s.git("checkout", "-q", self.BRANCH)
        self.s.commit(self.s.code, "side.txt", "side\n", "side")
        self.s.git("checkout", "-q", "-b", "other", "main")
        self.s.commit(self.s.code, "o.txt", "o\n", "o")
        self.s.git("checkout", "-q", self.BRANCH)
        self.s.git("merge", "-q", "--no-ff", "-m", "merge", "other")
        tip = self.s.git("rev-parse", "HEAD")
        self.s.git("push", "-q", "origin", self.BRANCH)
        self.s.git("checkout", "-q", "main")
        self.record({9: {"headSha": tip}})
        out = self.behind()
        self.assertEqual(self.rebase_calls(), [])
        b = self.brief(out)
        self.assertEqual((b["case"], b["expected-tip"]), ("base-behind-merge", tip))
        done = self.then(out, self.report("verdict: DONE\npushed: eng-9 %s\n" % NEW1))
        self.assertEqual(done, ["action: done"])
        self.assertEqual(self.head(9), NEW1)
        self.assertIn("behind: #9 merge pushed at", self.logged())

    def test_a_failed_task_sync_names_checkout_py(self):
        self.write_exec(os.path.join(self.scripts, "checkout.py"),
                        "import sys\nprint('checkout.py: stub refusal', file=sys.stderr)\nsys.exit(4)\n")
        out = self.behind()
        why = "checkout.py task exit 4: checkout.py: stub refusal"
        self.assertEqual(out[0], f"needs-you: #9 base-behind rebase not run: {why}")
        self.assertIn(f"issue: #9 base-behind: {why}", self.logged())
        self.assertNotIn("checkout.sh", "\n".join(out) + self.logged())

    def test_refusal_is_needs_you_and_a_failed_line(self):
        self.rebase_out(4, "base-mismatch eng-9: not DIRTY; unprocessed above: none\naction: needs-you\n")
        out = self.behind()
        self.assertTrue(out[0].startswith("needs-you: "))
        self.assertIn("behind: #9 exit 4 failed at", self.logged())


class UsageTest(RebasesCase):
    def test_bad_arguments_exit_2(self):
        self.start("sideways", "x", code=2)
        self.start("fixed", "eng-1", code=2)
        self.start("direct", "eng-1", "nothex", "eng-2", code=2)
        self.run_script("agent", self.s.project, "direct-nothing", "/x.md", code=2)


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "verdict.py")
_spec = importlib.util.spec_from_file_location("verdict", SCRIPT)
verdict = importlib.util.module_from_spec(_spec)
sys.modules["verdict"] = verdict
_spec.loader.exec_module(verdict)

TIP = "tip: abc1234"
FIXES = "## Required fixes\n\n- [ ] a.py:1 - fix it\n"
GAPS = "## Spec gaps\n\n- the gap [owner]\n"

# One valid report body (everything before and including the block) per agent and word.
VALID = {
    "spec-gate": {
        "READY": "## Verdict\nverdict: READY\n",
        "NEEDS_SPEC": GAPS + "\n## Verdict\nverdict: NEEDS_SPEC\ngaps: 1 owner=1 mechanical=0\n",
    },
    "ticket": {
        "WRITTEN": "## Verdict\nverdict: WRITTEN\nticket: tickets/ENG-1.md\nrisk: high\nquestions: 0\n",
        "NEEDS_DESIGN": "## Verdict\nverdict: NEEDS_DESIGN\n",
    },
    "implementer": {
        "needs_review": f"## Verdict\nverdict: needs_review\n{TIP}\n",
        "bounced": "## Verdict\nverdict: bounced\nreason: no\n",
        "needs_spec": "## Verdict\nverdict: needs_spec\nreason: no\n",
        "blocked": "## Verdict\nverdict: blocked\nreason: no\n",
    },
    "review": {
        "APPROVE": f"## Verdict\nverdict: APPROVE\n{TIP}\n",
        "REQUEST_CHANGES": FIXES + f"\n## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n",
        "NEEDS_SPEC": GAPS + f"\n## Verdict\nverdict: NEEDS_SPEC\n{TIP}\n",
        "BLOCKER": "## Verdict\nverdict: BLOCKER\n",
    },
    "acceptance-test": {
        "PASS": f"## Verdict\nverdict: PASS\n{TIP}\n",
        "IMPL_DEFECT": FIXES + f"\n## Verdict\nverdict: IMPL_DEFECT\n{TIP}\n",
        "SPEC_GAP": GAPS + "\n## Verdict\nverdict: SPEC_GAP\n",
        "BLOCKER": "## Verdict\nverdict: BLOCKER\n",
        "SKIPPED": "## Verdict\nverdict: SKIPPED\n",
    },
    "suite": {
        "PASS": "## Verdict\nverdict: PASS\nsha: abc1234\nenvironment: ok\n",
        "FAIL": "## Required fixes\n\n### ENG-1\n\n- [ ] a.py:1 - fix\n\n## Verdict\nverdict: FAIL\n"
                "sha: abc1234\nenvironment: ok\nfail: ENG-1 impl-defect\n",
        "BLOCKER": "## Verdict\nverdict: BLOCKER\n",
    },
    "tech-lead": {
        "OPENED": "## Verdict\nverdict: OPENED\npr: ENG-1 12 abc1234 new\n",
        "NEEDS_HUMAN_REVIEW": "## Verdict\nverdict: NEEDS_HUMAN_REVIEW\n",
        "NEEDS_SPEC": GAPS + "\n## Verdict\nverdict: NEEDS_SPEC\n",
        "NOT_LINEAR": "## Verdict\nverdict: NOT_LINEAR\n",
        "EMPTY": "## Verdict\nverdict: EMPTY\n",
    },
    "babysitter": {
        "RERAN": '## Verdict\nverdict: RERAN\ntally: {"test": 1}\n',
        "FIXED": "## Verdict\nverdict: FIXED\nhead: def5678\n",
        "ESCALATE": "## Verdict\nverdict: ESCALATE\nscope: scoped\nreason: a.py:3 assertion\n",
    },
    "rebase": {
        "DONE": "## Verdict\nverdict: DONE\npushed: eng-2 abc1234\npushed: eng-3 def5678\n",
        "ABORTED": "## Verdict\nverdict: ABORTED\nat: eng-3\nreason: semantic conflict\n",
        "FAILED": "## Verdict\nverdict: FAILED\nat: eng-2\nreason: fetch failed\n",
    },
}
VALID["docs"] = VALID["implementer"]

PREFIX = "# Report\n\nSome findings.\n\n"


class VerdictCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.n = 0

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, body):
        self.n += 1
        path = os.path.join(self.tmp.name, f"r{self.n}.md")
        with open(path, "w") as f:
            f.write(body)
        return path

    def cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, timeout=TIMEOUT)

    def ok(self, agent, body):
        r = self.cli(agent, self.write(body))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def bad(self, agent, body, reason=None):
        r = self.cli(agent, self.write(body))
        self.assertEqual(r.returncode, 3, (body, r.stdout))
        self.assertEqual(r.stdout, "")
        self.assertTrue(r.stderr.startswith("verdict.py: unparsed: "), r.stderr)
        if reason:
            self.assertIn(reason, r.stderr)
        return r.stderr


class WordsTest(VerdictCase):
    def test_every_agent_and_word_parses(self):
        self.assertEqual(set(VALID), set(verdict.WORDS))
        for agent, words in verdict.WORDS.items():
            self.assertEqual(set(VALID[agent]), set(words), agent)
            for word in words:
                with self.subTest(agent=agent, word=word):
                    out = self.ok(agent, PREFIX + VALID[agent][word])
                    self.assertEqual(out[0], f"verdict={word}")

    def test_no_trailing_newline_and_trailing_blanks(self):
        self.ok("review", PREFIX + VALID["review"]["APPROVE"].rstrip("\n"))
        self.ok("review", PREFIX + VALID["review"]["APPROVE"] + "\n\n")

    def test_other_agents_word_and_wrong_case(self):
        self.bad("spec-gate", "## Verdict\nverdict: APPROVE\n", "not one of")
        self.bad("spec-gate", "## Verdict\nverdict: ready\n", "not one of")


class StructureTest(VerdictCase):
    def test_unparsed_shapes(self):
        appr = VALID["review"]["APPROVE"]
        cases = {
            "no block": (PREFIX, "no ## Verdict"),
            "two blocks": (appr + "\n" + appr, "more than one ## Verdict"),
            "non-key line after": (appr + "some prose\n", "block: line is not"),
            "heading after": (appr + "## Notes\n", "block: line is not"),
            "verdict not first": (f"## Verdict\n{TIP}\nverdict: APPROVE\n", "block: first line"),
            "key twice": (f"## Verdict\nverdict: APPROVE\n{TIP}\n{TIP}\n", "appears more than once"),
            "two fixes sections": (FIXES + "\n" + FIXES + f"\n## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n",
                               "more than one ## Required fixes"),
            "two gaps sections": (GAPS + GAPS + f"## Verdict\nverdict: NEEDS_SPEC\n{TIP}\n", "more than one ## Spec gaps"),
            "fixes not last": (FIXES + "\n## Notes\n\nx\n\n" + f"## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n",
                           "not the last"),
            "stray in fixes": (FIXES + "prose line\n" + f"## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n",
                           "Required fixes: stray line"),
            "stray in gaps": (GAPS + "prose line\n" + f"## Verdict\nverdict: NEEDS_SPEC\n{TIP}\n", "Spec gaps: stray line"),
        }
        for name, (body, reason) in cases.items():
            with self.subTest(name):
                self.bad("review", body, reason)

    def test_missing_file(self):
        r = self.cli("review", os.path.join(self.tmp.name, "nope.md"))
        self.assertEqual((r.returncode, r.stdout), (3, ""))
        self.assertIn("unparsed:", r.stderr)

    def test_fenced_headings_are_ignored(self):
        body = ("# Report\n\n```\n## Verdict\nverdict: BLOCKER\n## Required fixes\n- [ ] x\n```\n\n"
                + VALID["review"]["APPROVE"])
        self.assertEqual(self.ok("review", body)[0], "verdict=APPROVE")

    def test_unclosed_fence_hides_the_block(self):
        self.bad("review", "# R\n\n~~~\ncode\n" + VALID["review"]["APPROVE"], "no ## Verdict")


class HeadlessTest(VerdictCase):
    BLOCK = f"verdict: APPROVE\n{TIP}\n"
    WARNING = "verdict.py: warning: block has no ## Verdict heading\n"

    def test_headless_block_parses_like_a_headed_one_and_warns(self):
        headed = self.cli("review", self.write(PREFIX + "## Verdict\n" + self.BLOCK))
        self.assertEqual((headed.returncode, headed.stderr), (0, ""))
        for tail in ("", "\n\n", "  \n"):
            with self.subTest(tail=tail):
                r = self.cli("review", self.write(PREFIX + self.BLOCK + tail))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(r.stdout, headed.stdout)
                self.assertEqual(r.stderr, self.WARNING)

    def test_sections_end_where_the_headless_block_starts(self):
        path = self.write(FIXES + f"\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n")
        r = self.cli("review", path)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([f.text for f in verdict.parse(path, "review").fixes], ["- [ ] a.py:1 - fix it"])

    def test_a_headless_block_that_does_not_parse_reports_the_missing_heading(self):
        cases = [
            ("prose in the last paragraph", "review", PREFIX + self.BLOCK + "some prose\n"),
            ("a further paragraph", "review", PREFIX + self.BLOCK + "\nThat is all.\n"),
            ("unclosed fence", "review", PREFIX + "```\ncode\n\n" + self.BLOCK),
            ("verdict not first", "review", PREFIX + f"{TIP}\nverdict: APPROVE\n"),
            ("word outside the set", "review", PREFIX + f"verdict: PASS\n{TIP}\n"),
            ("repeated key", "review", PREFIX + self.BLOCK + f"{TIP}\n"),
            ("cross-field rule", "review", PREFIX + "verdict: APPROVE\n"),
            ("fixes not the last section", "review",
             FIXES + f"\n## Notes\n\nx\n\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n"),
            ("gaps under another word", "review", GAPS + "\n" + self.BLOCK),
            ("empty mutation cell", "implementer",
             PREFIX + MUTATION_HEAD + f"| a.py:1 | b.py:2 | none |\n\nverdict: needs_review\n{TIP}\n"),
        ]
        for name, agent, body in cases:
            with self.subTest(name):
                self.assertEqual(self.bad(agent, body), "verdict.py: unparsed: no ## Verdict heading\n")


class HeadlessContractTest(VerdictCase):
    def test_headless_gap_sections_and_repeated_keys_read_as_headed(self):
        cases = [
            ("spec-gate gaps", "spec-gate", VALID["spec-gate"]["NEEDS_SPEC"]),
            ("review gaps", "review", VALID["review"]["NEEDS_SPEC"]),
            ("suite fail lines", "suite",
             "## Required fixes\n\n### ENG-1\n\n- [ ] a.py:1 - fix\n\n### ENG-2\n\n- [ ] b.py:2 - fix\n\n"
             "## Verdict\nverdict: FAIL\nsha: abc1234\nenvironment: ok\n"
             "fail: ENG-1 impl-defect\nfail: ENG-2 stale-test\n"),
            ("tech-lead pr lines", "tech-lead",
             "## Verdict\nverdict: OPENED\npr: ENG-1 12 abc1234 new\npr: ENG-2 13 def5678 update\n"
             "body: 13 rewritten\n"),
            ("rebase pushed lines", "rebase", VALID["rebase"]["DONE"]),
        ]
        for name, agent, body in cases:
            with self.subTest(name):
                headed = self.cli(agent, self.write(PREFIX + body))
                self.assertEqual(headed.returncode, 0, headed.stderr)
                r = self.cli(agent, self.write(PREFIX + body.replace("## Verdict\n", "")))
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(r.stdout, headed.stdout)
                self.assertEqual(r.stderr, HeadlessTest.WARNING)

    def test_library_calls_print_nothing_for_a_headless_block(self):
        path = self.write(PREFIX + HeadlessTest.BLOCK)
        calls = {
            "parse": "verdict.parse(path, 'review')",
            "parse_text": "verdict.parse_text(open(path).read(), 'review')",
        }
        for name, call in calls.items():
            with self.subTest(name):
                code = ("import sys; sys.path.insert(0, sys.argv[1]); import verdict; path = sys.argv[2]; "
                        f"sys.exit({call}.word != 'APPROVE')")
                r = subprocess.run([sys.executable, "-B", "-c", code, os.path.dirname(SCRIPT), path],
                                   capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_a_report_with_no_text_reports_the_missing_heading(self):
        for name, body in (("empty file", ""), ("only blank lines", "\n  \n\n")):
            with self.subTest(name):
                self.assertEqual(self.bad("review", body), "verdict.py: unparsed: no ## Verdict heading\n")


class ValuesTest(VerdictCase):
    def test_repeatable_keys_keep_order_and_unknown_key_kept(self):
        body = ("## Required fixes\n\n### ENG-2\n\n- [ ] b.py:2 - fix\n\n### ENG-1\n\n- [ ] a.py:1 - fix\n\n"
                "## Verdict\nverdict: FAIL\nsha: abc1234\nenvironment: ok\nfail: ENG-2 stale-test\n"
                "extra: x\nfail: ENG-1 impl-defect\n")
        out = self.ok("suite", body)
        self.assertEqual(out[1:6], ["sha=abc1234", "environment=ok", "fail=ENG-2 stale-test", "extra=x",
                                    "fail=ENG-1 impl-defect"])
        v = verdict.parse(self.write(body), "suite")
        self.assertEqual(v.lists["fail"], ["ENG-2 stale-test", "ENG-1 impl-defect"])
        self.assertEqual(v.keys["extra"], "x")
        self.assertEqual([f.task for f in v.fixes], ["ENG-2", "ENG-1"])

        body = "## Verdict\nverdict: OPENED\npr: ENG-1 12 abc1234 new\npr: ENG-2 13 def5678 update\nbody: 13 rewritten\n"
        self.assertEqual(self.ok("tech-lead", body)[1:3], ["pr=ENG-1 12 abc1234 new", "pr=ENG-2 13 def5678 update"])
        v = verdict.parse(self.write(body), "tech-lead")
        self.assertEqual(v.lists["pr"], ["ENG-1 12 abc1234 new", "ENG-2 13 def5678 update"])
        self.assertEqual(v.lists["fail"], [])

    def test_fix_and_gap_items(self):
        body = ("## Spec gaps\n\n- one [owner]\n- two\n  more [mechanical]\n- three\n\n"
                "## Required fixes\n\n- [x] a.py:1 - done\n- [ ] b.py:2 - change\n  criterion: 2: new text\n\n"
                f"## Verdict\nverdict: NEEDS_SPEC\n{TIP}\n")
        # Required fixes on NEEDS_SPEC is allowed; only the Spec gaps word rule applies.
        v = verdict.parse(self.write(body), "review")
        self.assertEqual([(f.done, f.text) for f in v.fixes],
                         [(True, "- [x] a.py:1 - done"), (False, "- [ ] b.py:2 - change\n  criterion: 2: new text")])
        self.assertEqual([f.task for f in v.fixes], [None, None])
        self.assertEqual([g.tag for g in v.gaps], ["owner", "mechanical", None])
        self.assertEqual(v.gaps[1].text, "- two\n  more [mechanical]")
        out = self.ok("review", body)
        self.assertIn("section.fixes=2", out)
        self.assertIn("section.gaps=3 owner=1 mechanical=1", out)

    def test_spec_gate_gaps_key_and_section_line(self):
        body = ("## Spec gaps\n\n- a [owner]\n- b [mechanical]\n\n"
                "## Verdict\nverdict: NEEDS_SPEC\ngaps: 2 owner=1 mechanical=1\n")
        out = self.ok("spec-gate", body)
        self.assertIn("gaps=2 owner=1 mechanical=1", out)
        self.assertIn("section.gaps=2 owner=1 mechanical=1", out)

    def test_fences_in_items(self):
        body = ("## Required fixes\n\n- [ ] a.py:1 - use this\n  ```\n  x = 1\n\n  ```\n\n"
                f"## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n")
        v = verdict.parse(self.write(body), "review")
        self.assertEqual(v.fixes[0].text, "- [ ] a.py:1 - use this\n  ```\n  x = 1\n\n  ```")
        self.bad("review", "## Required fixes\n\n- [ ] a.py:1 - x\n```\ny\n```\n\n"
                 f"## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n")

    def test_criterion_lines(self):
        def report(lines):
            return ("## Required fixes\n\n- [ ] a.py:1 - x\n" + "".join(f"  {l}\n" for l in lines)
                    + f"\n## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: no\n")
        v = verdict.parse(self.write(report(["criterion: 2: new text", "criterion: new: added"])), "review")
        self.assertEqual(v.fixes[0].criteria, [(2, "new text"), (None, "added")])
        for line in ("criterion: two: x", "criterion: 0: x", "criterion: 2:"):
            with self.subTest(line):
                self.bad("review", report([line]), "criterion")


class RulesTest(VerdictCase):
    def test_broken_rules_name_the_rule(self):
        rc = lambda extra="", fixes=FIXES: fixes + f"\n## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\n{extra}"
        suite_fail = lambda fixes, fails: (fixes + "## Verdict\nverdict: FAIL\nsha: abc1234\nenvironment: ok\n"
                                           + "".join(f"fail: {f}\n" for f in fails))
        cases = [
            ("spec-gate", GAPS + "## Verdict\nverdict: NEEDS_SPEC\ngaps: 2 owner=1 mechanical=0\n", "disagrees"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nticket: t.md\nquestions: 0\n", "risk"),
            ("implementer", "## Verdict\nverdict: bounced\n", "reason"),
            ("review", "## Verdict\nverdict: APPROVE\n", "tip"),
            ("suite", "## Verdict\nverdict: PASS\nenvironment: ok\n", "sha"),
            ("review", rc(), "text-only"),
            ("review", rc("text-only: yes\n"), "(text)"),
            ("review", rc("text-only: no\n", fixes=""), "Required fixes"),
            ("review", f"## Verdict\nverdict: APPROVE\n{TIP}\ntext-only: no\n", "text-only"),
            ("acceptance-test", f"## Verdict\nverdict: IMPL_DEFECT\n{TIP}\n", "Required fixes"),
            ("suite", suite_fail("", []), "fail:"),
            ("suite", suite_fail("", ["ENG-1 impl-defect"]), "groups"),
            ("suite", suite_fail("## Required fixes\n\n### ENG-2\n\n- [ ] x\n\n", ["ENG-1 environmental"]), "groups"),
            ("suite", suite_fail("", ["ENG-1 flaky"]), "fail value"),
            ("suite", "## Verdict\nverdict: PASS\nsha: abc1234\nenvironment: ok\nfail: ENG-1 environmental\n", "fail:"),
            ("tech-lead", "## Verdict\nverdict: OPENED\n", "pr:"),
            ("tech-lead", "## Verdict\nverdict: OPENED\npr: ENG-1 12 xyz new\n", "pr value"),
            ("review", f"## Verdict\nverdict: NEEDS_SPEC\n{TIP}\n", "Spec gaps"),
            ("tech-lead", "## Verdict\nverdict: NEEDS_SPEC\n", "Spec gaps"),
            ("acceptance-test", "## Verdict\nverdict: SPEC_GAP\n", "Spec gaps"),
            ("acceptance-test", GAPS + FIXES + f"## Verdict\nverdict: IMPL_DEFECT\n{TIP}\n", "Spec gaps"),
            ("tech-lead", GAPS + "## Verdict\nverdict: NEEDS_HUMAN_REVIEW\n", "Spec gaps"),
            ("spec-gate", GAPS + "## Verdict\nverdict: NEEDS_SPEC\n", "requires key gaps"),
            ("spec-gate", "## Verdict\nverdict: NEEDS_SPEC\ngaps: 0 owner=0 mechanical=0\n", "requires a ## Spec gaps item"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nrisk: low\nquestions: 0\n", "requires key ticket"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nticket: t.md\nrisk: low\n", "requires key questions"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nticket: t.md\nrisk: medium\nquestions: 0\n", "risk is not"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nticket: t.md\nrisk: low\nquestions: -1\n", "questions is not"),
            ("ticket", "## Verdict\nverdict: WRITTEN\nticket: t.md\nrisk: low\nquestions: many\n", "questions is not"),
            ("implementer", "## Verdict\nverdict: needs_review\n", "implementer: needs_review requires key tip"),
            ("docs", "## Verdict\nverdict: bounced\n", "docs: bounced requires key reason"),
            ("docs", "## Verdict\nverdict: needs_review\n", "docs: needs_review requires key tip"),
            ("review", FIXES + "\n## Verdict\nverdict: REQUEST_CHANGES\ntext-only: no\n", "REQUEST_CHANGES requires key tip"),
            ("review", GAPS + "\n## Verdict\nverdict: NEEDS_SPEC\n", "NEEDS_SPEC requires key tip"),
            ("review", rc("text-only: maybe\n"), "text-only is not yes or no"),
            ("review", rc("text-only: no\n", fixes="## Required fixes\n\n- [ ] a.py:1 - w (text)\n"), "every not-done fix"),
            ("acceptance-test", "## Verdict\nverdict: PASS\n", "PASS requires key tip"),
            ("acceptance-test", FIXES + "\n## Verdict\nverdict: IMPL_DEFECT\n", "IMPL_DEFECT requires key tip"),
            ("suite", "## Verdict\nverdict: PASS\nsha: abc1234\n", "PASS requires key environment"),
            ("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect"]).replace(
                "sha: abc1234\n", ""), "FAIL requires key sha"),
            ("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect"]).replace(
                "environment: ok\n", ""), "FAIL requires key environment"),
            ("suite", "## Verdict\nverdict: PASS\nsha: abc1234\nenvironment: bad\n", "environment is not"),
            ("suite", "## Verdict\nverdict: BLOCKER\nenvironment: bad\n", "environment is not"),
            ("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect", "ENG-1 stale-test"]),
             "more than one fail:"),
            ("suite", suite_fail("## Required fixes\n\n- [ ] y\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect"]),
             "under no ### group"),
            ("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n", ["ENG-1 impl-defect"]), "has no item"),
            ("tech-lead", "## Verdict\nverdict: OPENED\npr: ENG-1 0 abc1234 new\n", "pr value"),
            ("tech-lead", "## Verdict\nverdict: NOT_LINEAR\npr: ENG-1 12 xyz new\n", "pr value"),
        ]
        for agent, body, reason in cases:
            with self.subTest(agent=agent, reason=reason, body=body):
                self.bad(agent, body, reason)

    def test_allowed_shapes(self):
        self.ok("review", "## Verdict\nverdict: BLOCKER\n")
        self.ok("suite", "## Verdict\nverdict: BLOCKER\n")
        self.ok("tech-lead", "## Verdict\nverdict: NEEDS_HUMAN_REVIEW\npr: ENG-1 12 abc1234def new\n")
        self.ok("review", "## Required fixes\n\n- [ ] a.py:1 - word (text)\n\n"
                f"## Verdict\nverdict: REQUEST_CHANGES\n{TIP}\ntext-only: yes\n")


MUTATION_HEAD = "## Mutation checks\n\nat abc 0123\n\n| item | break | failing line |\n|---|---|:--:|\n"
NEEDS_REVIEW = "## Verdict\nverdict: needs_review\ntip: abc1234\n"


class MutationChecksTest(VerdictCase):
    def report(self, rows, head=MUTATION_HEAD, verdict=NEEDS_REVIEW):
        return PREFIX + head + "".join(f"| a.py:1 | b.py:2 flip | {c} |\n" for c in rows) + "\n" + verdict

    def test_empty_none_or_gap_last_cell_is_unparsed_naming_the_row(self):
        for cell in ("", "none", "None", "gap", "GAP", "none.", "gap."):
            with self.subTest(cell=cell):
                self.bad("implementer", self.report(["a.py:9", cell]), f"| a.py:1 | b.py:2 flip | {cell} |".strip())

    def test_allowed_last_cells(self):
        for cell in ("a.py:9", "n/a", "gap: no assertion can fail", "none of them"):
            with self.subTest(cell=cell):
                self.ok("implementer", self.report([cell]))

    def test_the_last_cell_decides_not_an_earlier_one(self):
        body = PREFIX + MUTATION_HEAD + "| none | gap | a.py:9 |\n\n" + NEEDS_REVIEW
        self.ok("implementer", body)
        self.bad("implementer", PREFIX + MUTATION_HEAD + "| a.py:1 | b.py:2 | none |\n\n" + NEEDS_REVIEW, "a.py:1")

    def test_section_without_a_table_is_not_checked(self):
        self.ok("implementer", PREFIX + "## Mutation checks\n\nnone run (rename only)\n\n" + NEEDS_REVIEW)

    def test_a_row_outside_the_section_is_not_checked(self):
        other = "## Notes\n\n| a | b |\n|---|---|\n| x | none |\n\n"
        self.ok("implementer", PREFIX + other + MUTATION_HEAD + "| a.py:1 | b | c.py:3 |\n\n" + NEEDS_REVIEW)
        self.ok("implementer", PREFIX + MUTATION_HEAD + "| a.py:1 | b | c.py:3 |\n\n## Notes\n\n| x | none |\n\n" + NEEDS_REVIEW)

    def test_other_verdict_words_and_the_docs_agent_are_not_checked(self):
        for word in ("bounced", "needs_spec", "blocked"):
            with self.subTest(word=word):
                self.ok("implementer", self.report(["none"], verdict=f"## Verdict\nverdict: {word}\nreason: r\n"))
        self.ok("docs", self.report(["none", ""]))

    def test_header_and_separator_rows_are_not_data_rows(self):
        self.ok("implementer", PREFIX + "## Mutation checks\n\n| item | gap |\n|:---|---:|\n| a.py:1 | b.py:2 |\n\n" + NEEDS_REVIEW)


class CliTest(VerdictCase):
    def test_usage(self):
        self.assertEqual(self.cli("review").returncode, 2)
        self.assertEqual(self.cli("simplify", self.write("## Verdict\nverdict: X\n")).returncode, 2)
        with self.assertRaises(ValueError):
            verdict.parse(self.write(""), "simplify")


class VerdictAllowTest(ScratchCase):
    def test_plain_allow_adds_the_verdict_rule(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        scripts = os.path.join(os.path.realpath(PLUGIN_ROOT), "scripts")
        rule = f"Bash(python3 {scripts}/verdict.py *)"
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        with open(settings) as f:
            allow = json.load(f)["permissions"]["allow"]
        self.assertIn(rule, out)
        self.assertIn(rule, allow)



class BabysitterRulesTest(VerdictCase):
    def test_required_keys(self):
        for body, reason in [
            ("verdict: FIXED\n", "FIXED requires key head"),
            ("verdict: RERAN\n", "RERAN requires key tally"),
            ("verdict: ESCALATE\nreason: x\n", "ESCALATE requires key scope"),
            ("verdict: ESCALATE\nscope: scoped\n", "ESCALATE requires key reason"),
        ]:
            with self.subTest(body=body):
                self.bad("babysitter", "## Verdict\n" + body, reason)

    def test_values(self):
        for body, reason in [
            ("verdict: FIXED\nhead: ABC1234\n", "head is not"),
            ('verdict: RERAN\ntally: {"test": -1}\n', "tally is not"),
            ("verdict: RERAN\ntally: [1]\n", "tally is not"),
            ("verdict: RERAN\ntally: {bad\n", "tally is not"),
            ("verdict: ESCALATE\nscope: maybe\nreason: x\n", "scope is not"),
            ('verdict: RERAN\ntally: {"test": 1}\nscope: scoped\n', "scope appears only with ESCALATE"),
        ]:
            with self.subTest(body=body):
                self.bad("babysitter", "## Verdict\n" + body, reason)

    def test_tally_on_fixed_is_kept(self):
        out = self.ok("babysitter", '## Verdict\nverdict: FIXED\nhead: abc1234\ntally: {"lint": 0}\n')
        self.assertIn('tally={"lint": 0}', out)



class RebaseRulesTest(VerdictCase):
    def test_rules(self):
        for body, reason in [
            ("verdict: ABORTED\nreason: x\n", "ABORTED requires key at"),
            ("verdict: FAILED\nat: eng-2\n", "FAILED requires key reason"),
            ("verdict: DONE\nat: eng-2\n", "DONE takes no at or reason"),
            ("verdict: DONE\npushed: eng-2\n", "pushed is not"),
            ("verdict: DONE\npushed: eng-2 ABC1234\n", "pushed is not"),
            ("verdict: DONE\npushed: eng-2 abc1234\npushed: eng-2 def5678\n", "more than one pushed"),
        ]:
            with self.subTest(body=body):
                self.bad("rebase", "## Verdict\n" + body, reason)


class TechLeadBodyTest(VerdictCase):
    PRS = "## Verdict\nverdict: OPENED\npr: ENG-1 12 abc1234 update\n"

    def test_each_update_needs_one_body_line(self):
        self.bad("tech-lead", self.PRS, "body lines [] differ")
        self.bad("tech-lead", self.PRS + "body: 13 rewritten\n", "differ")
        for value in ("12 rewritten", "12 saved", "12 unsaved 4"):
            self.ok("tech-lead", self.PRS + "body: %s\n" % value)

    def test_body_value_form(self):
        for value in ("12 unsaved", "12 lost", "x rewritten"):
            self.bad("tech-lead", self.PRS + "body: %s\n" % value, "body value is not")

if __name__ == "__main__":
    unittest.main()

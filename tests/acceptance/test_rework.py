"""Acceptance cases for scripts/rework.py, on a scratch project dir with a ticket, a graph, and reports."""
import datetime
import os
import re
import shutil
import subprocess
import sys

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "rework.py")
TIP = "a" * 40
REPORT_TIP = "b" * 40
SHA = "c" * 40
OLD_TIP = "d" * 40
ITEM = "- [ ] a.py:1 - fix the cap"

TICKET = """# {rid}: Add widget

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M1
- **Priority**: medium
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 40 (one function)
- **Depends on**: none
- **On merge**: none
- **Source**: test

## Context

A widget is needed.

## Scope

Add the widget function to the widget module (new).

**Out of scope:** everything else.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

{criteria}

## Open questions

none
{tail}"""
CRITERIA = ("- [ ] first holds\n- [ ] second holds\n  with a continuation line\n- [ ] third holds\n"
            "- [ ] No INVARIANTS.md regressions")


def fixes_report(word, items, extra):
    return ("# Gate\n\n## Required fixes\n" + "".join(i + "\n" for i in items) +
            f"\n## Verdict\nverdict: {word}\n{extra}")


def review_report(items=(ITEM,), text_only="no", word="REQUEST_CHANGES"):
    return fixes_report(word, items, f"tip: {REPORT_TIP}\ntext-only: {text_only}\n")


def acceptance_report(items=(ITEM,)):
    return fixes_report("IMPL_DEFECT", items, f"tip: {REPORT_TIP}\n")


def suite_report(groups, fails="ENG-7 impl-defect"):
    body = "".join(f"### {tid}\n" + "".join(i + "\n" for i in items) + "\n" for tid, items in groups)
    return f"# Suite\n\n## Required fixes\n\n{body}## Verdict\nverdict: FAIL\nsha: {SHA}\nenvironment: ok\nfail: {fails}\n"


def prior(n, gate, passed, bounced=OLD_TIP):
    return (f"\n## Rework {n} - 2026-11-01 ({gate})\nSource: reports/old-{n}.md; passed tips: {passed}; "
            f"bounced tip: {bounced}\n\n### Required fixes\n- [x] old.py:1 - done\n")


class ReworkCase(ScratchCase):
    def write(self, rel, text):
        path = os.path.join(self.s.project, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return path

    def read(self, rel):
        with open(os.path.join(self.s.project, rel)) as f:
            return f.read()

    def setup_task(self, tail="", criteria=CRITERIA, rid="ENG-7", **cells):
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"), self.s.project)
        self.write(f"tickets/{rid}-add-widget.md", TICKET.format(rid=rid, criteria=criteria, tail=tail))
        row = dict(id=rid, title="t", milestone="M1", component="scripts", risk="standard",
                   status="needs_review", ticket=f"tickets/{rid}-add-widget.md", criteria="M1.1",
                   branch="eng-7-add-widget", branchTip=TIP, reworkCount="0")
        row.update(cells)
        self.s.add_row(**row)

    def report(self, text, name="ENG-7-review-1.md"):
        return self.write(f"reports/{name}", text)

    def graph(self):
        return self.read("TASK-GRAPH.md")

    def stub_lint(self, body):
        """rework.py in a copy of scripts/ whose ticket-lint.py runs `body`; returns its path."""
        fake = os.path.join(self.s.root, "plugin", "scripts")
        shutil.copytree(os.path.join(PLUGIN_ROOT, "scripts"), fake)
        with open(os.path.join(fake, "ticket-lint.py"), "w") as f:
            f.write(body)
        return os.path.join(fake, "rework.py")

    def ticket_path(self, rid="ENG-7"):
        return os.path.join(self.s.project, f"tickets/{rid}-add-widget.md")

    def ticket(self, rid="ENG-7"):
        return self.read(f"tickets/{rid}-add-widget.md")

    def row(self, rid="ENG-7"):
        out = self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "get", rid,
                         check=True).stdout
        return dict(line.split("=", 1) for line in out.splitlines() if "=" in line)

    def rework(self, report, gate, *flags, rid="ENG-7", script=SCRIPT):
        self.before = (self.ticket(), self.graph()) if os.path.exists(self.ticket_path()) else None
        return subprocess.run([sys.executable, script, "append", self.s.project, rid, report, gate, *flags],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def section(self):
        text = self.ticket()
        return text[text.rindex("\n## Rework "):].strip("\n").split("\n")

    def assert_refused(self, p, code, *needles):
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        self.assertEqual((self.ticket(), self.graph()), self.before)
        self.assertEqual(p.stdout, "")
        for needle in needles:
            self.assertIn(needle, p.stderr)


class AppendTest(ReworkCase):
    def test_n_counts_headings_outside_fences_not_reworkcount(self):
        fenced = "\n```\n## Rework 9 - 2026-11-01 (review)\n```\n"
        self.setup_task(tail=prior(1, "review", "none") + prior(2, "suite", "none") + fenced, reworkCount="7")
        p = self.rework(self.report(review_report()), "review", script=self.stub_lint("pass\n"))
        self.assertEqual((p.returncode, p.stdout), (0, "rework ENG-7 3 8\n"), p.stderr)
        today = datetime.date.today().isoformat()
        self.assertEqual(self.section()[0], f"## Rework 3 - {today} (review)")
        self.assertEqual(self.row()["reworkCount"], "8")

    def test_non_numeric_reworkcount_counts_as_zero(self):
        self.setup_task(reworkCount="x")
        p = self.rework(self.report(review_report()), "review")
        self.assertEqual(p.stdout, "rework ENG-7 1 1\n", p.stderr)
        self.assertEqual(self.row()["reworkCount"], "1")

    def test_review_section_and_row(self):
        self.setup_task()
        items = [ITEM, "  with detail", "- [ ] b.py:2 - add the test"]
        p = self.rework(self.report(review_report(items)), "review")
        self.assertEqual(p.returncode, 0, p.stderr)
        before = TICKET.format(rid="ENG-7", criteria=CRITERIA, tail="")
        self.assertTrue(self.ticket().startswith(before.rstrip("\n") + "\n\n## Rework 1 - "))
        self.assertEqual(self.section()[1:], [
            f"Source: reports/ENG-7-review-1.md; passed tips: none; bounced tip: {REPORT_TIP}",
            "", "### Required fixes"] + items)
        row = self.row()
        self.assertEqual((row["status"], row["reworkCount"]), ("rework", "1"))

    def test_passed_tips(self):
        carried = f"review={'1' * 40}, acceptance-test={'2' * 40}, suite={'3' * 40}"
        cases = (
            ("acceptance records branchTip as review", "", acceptance_report(), "acceptance-test",
             f"review={TIP}"),
            ("review drops its own and keeps the others", prior(1, "review", carried),
             review_report(), "review", f"acceptance-test={'2' * 40}, suite={'3' * 40}"),
            ("acceptance drops its own, review replaced", prior(1, "review", carried),
             acceptance_report(), "acceptance-test", f"review={TIP}, suite={'3' * 40}"),
            ("void after a Re-spec heading", prior(1, "review", carried) + "\n## Re-spec 1 - 2026-11-02\n\nx\n",
             review_report(), "review", "none"),
        )
        for name, tail, text, gate, expect in cases:
            with self.subTest(name):
                self.setup_task(tail=tail, rid="ENG-7")
                p = self.rework(self.report(text), gate)
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertEqual(self.section()[1],
                                 f"Source: reports/ENG-7-review-1.md; passed tips: {expect}; bounced tip: {REPORT_TIP}")
                self.assertTrue(self.section()[0].endswith(f" ({gate})"))

    def test_suite_copies_only_its_group(self):
        carried = f"review={'1' * 40}"
        self.setup_task(tail=prior(1, "review", carried))
        other = "- [ ] other.py:1 - not mine"
        report = suite_report([("ENG-7", [ITEM, "  detail"]), ("ENG-9", [other])], "ENG-7 impl-defect\nfail: ENG-9 stale-test")
        p = self.rework(self.report(report, "batch-ENG-7-ENG-9-suite-1.md"), "suite")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(self.section()[0].endswith(" (suite)"))
        self.assertEqual(self.section()[1:], [
            f"Source: reports/batch-ENG-7-ENG-9-suite-1.md; passed tips: none; bounced tip: {SHA}",
            "", "### Required fixes", ITEM, "  detail"])

    def test_criteria_rewrites(self):
        self.setup_task()
        items = [ITEM, "  criterion: 2: second corrected", "- [ ] b.py:1 - add", "  criterion: new: added"]
        p = self.rework(self.report(review_report(items)), "review")
        self.assertEqual(p.returncode, 0, p.stderr)
        expect = CRITERIA.replace("- [ ] second holds\n  with a continuation line", "- [ ] second corrected (rework 1)")
        expect = expect.replace("- [ ] No INVARIANTS", "- [ ] added (rework 1)\n- [ ] No INVARIANTS")
        self.assertIn("## Acceptance criteria\n\n" + expect + "\n\n## Open questions", self.ticket())

    def test_new_criterion_without_anchor_goes_last(self):
        self.setup_task(criteria="- [ ] first holds\n- [ ] second holds")
        p = self.rework(self.report(review_report([ITEM, "  criterion: new: added"])), "review")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("- [ ] second holds\n- [ ] added (rework 1)\n\n## Open questions", self.ticket())

    def test_criterion_past_list_writes_nothing(self):
        self.setup_task()
        items = [ITEM, "  criterion: 1: ok", "- [ ] b.py:1 - x", "  criterion: 99: nope"]
        p = self.rework(self.report(review_report(items)), "review")
        self.assert_refused(p, 2, "criterion 99 past the list")

    def test_text_flag(self):
        for gate_text, flags, heading, count in (("yes", ("--text",), "(review, text)", "0"),
                                                 ("no", (), "(review)", "1")):
            with self.subTest(flags=flags):
                self.setup_task()
                p = self.rework(self.report(review_report(["- [ ] a.md:1 - say X (text)"] if gate_text == "yes"
                                                          else [ITEM], text_only=gate_text)), "review", *flags)
                self.assertEqual((p.returncode, p.stdout), (0, f"rework ENG-7 1 {count}\n"), p.stderr)
                self.assertTrue(self.section()[0].endswith(heading))
                row = self.row()
                self.assertEqual((row["status"], row["reworkCount"]), ("rework", count))

    def test_lint_warnings_go_to_stderr(self):
        script = self.stub_lint("print('t.md:9: warning: sibling-overlap: shares a.py')\nprint('summary')\n")
        self.setup_task()
        p = self.rework(self.report(review_report()), "review", script=script)
        self.assertEqual((p.returncode, p.stdout), (0, "rework ENG-7 1 1\n"), p.stderr)
        self.assertEqual(p.stderr, "t.md:9: warning: sibling-overlap: shares a.py\n")


class RefusalTest(ReworkCase):
    def test_flag_must_agree_with_report(self):
        cases = (
            ("--text with acceptance-test", acceptance_report(), "acceptance-test", ("--text",)),
            ("--text with suite", suite_report([("ENG-7", [ITEM])]), "suite", ("--text",)),
            ("--text on text-only: no", review_report(text_only="no"), "review", ("--text",)),
            ("no --text on text-only: yes", review_report(["- [ ] a.md:1 - say X (text)"], text_only="yes"), "review", ()),
            ("--rebase", review_report(), "review", ("--rebase",)),
        )
        for name, text, gate, flags in cases:
            with self.subTest(name):
                self.setup_task()
                p = self.rework(self.report(text), gate, *flags)
                self.assert_refused(p, 2)

    def test_unparsed_report(self):
        self.setup_task()
        cases = (
            ("no verdict block", self.report("# Gate\n\n## Required fixes\n" + ITEM + "\n"), "no ## Verdict heading"),
            ("missing file", os.path.join(self.s.project, "reports", "none.md"), "cannot read report"),
        )
        for name, path, reason in cases:
            with self.subTest(name):
                self.assert_refused(self.rework(path, "review"), 2, reason)

    def test_non_bounce_word_exits_3(self):
        self.setup_task()
        cases = (
            ("review", f"# R\n\n## Required fixes\n{ITEM}\n\n## Verdict\nverdict: APPROVE\ntip: {TIP}\n"),
            ("acceptance-test", f"# A\n\n## Required fixes\n{ITEM}\n\n## Verdict\nverdict: PASS\ntip: {TIP}\n"),
        )
        for gate, text in cases:
            with self.subTest(gate):
                self.assert_refused(self.rework(self.report(text), gate), 3)

    def test_suite_without_group_for_task_exits_3(self):
        self.setup_task()
        report = suite_report([("ENG-9", [ITEM])], "ENG-9 impl-defect")
        self.assert_refused(self.rework(self.report(report), "suite"), 3, "no Required fixes for ENG-7")

    def test_missing_ticket_and_row(self):
        self.setup_task()
        graph = self.graph()
        p = self.rework(self.report(review_report()), "review", rid="ENG-8")
        self.assert_refused(p, 2, "no row for ENG-8")
        os.remove(os.path.join(self.s.project, "tickets", "ENG-7-add-widget.md"))
        p = self.rework(self.report(review_report()), "review")
        self.assertEqual((p.returncode, p.stdout, self.graph()), (2, "", graph))
        self.assertIn("ENG-7-add-widget.md", p.stderr)

    def test_lint_error_keeps_section_and_row(self):
        self.setup_task(risk="high")
        graph = self.graph()
        p = self.rework(self.report(review_report()), "review")
        self.assertEqual((p.returncode, p.stdout), (4, ""), p.stderr)
        self.assertIn("risk", p.stderr.lower())
        self.assertRegex(self.ticket(), r"\n## Rework 1 - \S+ \(review\)\n")
        self.assertEqual(self.graph(), graph)

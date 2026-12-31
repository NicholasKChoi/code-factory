"""Acceptance cases for scripts/gate-skip.py on a scratch code repo and state dir."""
import os
import re
import subprocess
import sys

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "gate-skip.py")
HARNESS = "tests/acceptance/test_<name>.py: unittest cases on tests/acceptance/fixture.py and `scripts/harness.sh`."
OLD_SPEC = "tests/acceptance/test_old.py"
PLAIN = ["- [ ] The widget returns 3.", "- [ ] No INVARIANTS.md regressions"]


def ticket_text(ttype, criteria):
    return (f"# ENG-1: Widget\n\n- **Type**: {ttype}\n- **Risk**: x\n\n## Scope\n\nAdd an acceptance test later.\n\n"
            "## Acceptance criteria\n\n" + "\n".join(criteria) + "\n\n## Open questions\n\nnone\n")


class GateSkipCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.s.commit(self.s.code, OLD_SPEC, "old\n", "spec on main")
        self.s.git("push", "-q", "origin", "main")
        self.s.git("fetch", "-q", "origin")
        self.ticket_rel = "tickets/ENG-1-widget.md"
        self.s.add_row(id="ENG-1", title="t", milestone="M1", risk="standard", status="reviewed",
                       ticket=self.ticket_rel)
        self.config(HARNESS, "python3 -m unittest")
        self.n = 0

    def config(self, harness, command):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        self.assertRegex(text, r"(?m)^acceptanceHarness:")
        self.assertRegex(text, r"(?m)^commands:\n(  .*\n)*  acceptance:")
        text = re.sub(r"(?m)^acceptanceHarness:.*$", f'acceptanceHarness: "{harness}"  # where specs live', text)
        text = re.sub(r"(?m)^  acceptance:.*$", f'  acceptance: "{command}"  # run command', text)
        with open(path, "w") as f:
            f.write(text)

    def branch(self, *changes):
        """A commit on a branch off origin/main applying each (path, text|None|('mv', new)); returns its sha."""
        self.n += 1
        code = self.s.code
        self.s.git("checkout", "-q", "-B", f"work-{self.n}", "origin/main", cwd=code)
        for path, what in changes:
            full = os.path.join(code, path)
            if what is None:
                self.s.git("rm", "-q", path, cwd=code)
            elif isinstance(what, tuple):
                os.makedirs(os.path.dirname(os.path.join(code, what[1])), exist_ok=True)
                self.s.git("mv", path, what[1], cwd=code)
            else:
                os.makedirs(os.path.dirname(full) or code, exist_ok=True)
                with open(full, "w") as f:
                    f.write(what)
                self.s.git("add", path, cwd=code)
        self.s.git("commit", "-q", "--allow-empty", "-m", f"work {self.n}", cwd=code)
        tip = self.s.git("rev-parse", "HEAD", cwd=code)
        self.s.git("checkout", "-q", "main", cwd=code)
        return tip

    def task(self, tip, risk="standard", ttype="Feature", criteria=PLAIN):
        self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-1",
                   f"risk={risk}", f"branchTip={tip}", check=True)
        path = os.path.join(self.s.project, self.ticket_rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(ticket_text(ttype, criteria))

    def gate(self, rid="ENG-1", checkout=None, base="origin/main", project=None):
        return subprocess.run([sys.executable, SCRIPT, project or self.s.project, rid, checkout or self.s.code, base],
                              env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT)

    def assert_decides(self, line, **task):
        self.task(**task)
        p = self.gate()
        self.assertEqual((p.returncode, p.stdout), (0, f"acceptance: {line}\n"), p.stderr)

    def assert_refused(self, **kw):
        p = self.gate(**kw)
        self.assertEqual((p.returncode, p.stdout), (2, ""))
        self.assertIn("gate-skip.py: ", p.stderr)


class ReasonTest(GateSkipCase):
    def test_each_reason_in_order(self):
        spec = ("tests/acceptance/test_widget.py", "x\n")
        cases = [
            ("no-harness", "skip no-harness", [spec], {"risk": "low"}),
            ("spec-added", "run spec-added", [spec, ("README.md", "x\n")],
             {"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}),
            ("criteria", "run criteria", [("src/a.py", "x\n")],
             {"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}),
            ("low", "skip low", [("README.md", "x\n")], {"risk": "low", "ttype": "Chore"}),
            ("chore", "skip chore", [("README.md", "x\n")], {"ttype": "Chore"}),
            ("docs-only", "skip docs-only", [("tests/README.md", "x\n"), ("docs/a.txt", "x\n")], {}),
            ("unit-tests-only", "skip unit-tests-only",
             [("tests/acceptance/fixture.py", "x\n"), ("src/test_a.py", "x\n")], {}),
            ("harness", "skip harness", [("tests/acceptance/fixture.py", "x\n"), ("scripts/harness.sh", "x\n")], {}),
            ("default", "run default", [("src/a.py", "x\n")], {}),
        ]
        for name, line, changes, task in cases:
            with self.subTest(name):
                tip = self.branch(*changes)
                if name == "no-harness":
                    self.config("", "")
                self.assert_decides(line, tip=tip, **task)
                if name == "no-harness":
                    self.config(HARNESS, "python3 -m unittest")

    def test_unit_test_file_forms(self):
        cases = [("src/test_a.py", "skip unit-tests-only"), ("src/a_test.go", "skip unit-tests-only"),
                 ("src/a.test.ts", "skip unit-tests-only"), ("src/a.spec.ts", "skip unit-tests-only"),
                 ("test/a.c", "skip unit-tests-only"), ("tests/a.c", "skip unit-tests-only"),
                 ("src/__tests__/a.js", "skip unit-tests-only"), ("src/contest_a.py", "run default"),
                 ("src/a_test_util.py", "run default"), ("testdata/a.c", "run default"),
                 ("src/tests.c", "run default")]
        for path, line in cases:
            with self.subTest(path):
                self.assert_decides(line, tip=self.branch((path, "x\n")))

    def test_docs_forms(self):
        cases = [("README.md", "skip docs-only"), ("docs/a.txt", "skip docs-only"), ("notes.mdx", "run default"),
                 ("src/docs/a.txt", "run default")]
        for path, line in cases:
            with self.subTest(path):
                self.assert_decides(line, tip=self.branch((path, "x\n")))

    def test_spec_is_a_whole_path_match(self):
        cases = [("tests/acceptance/test_a.py", "run spec-added"), ("old/tests/acceptance/test_a.py", "skip low"),
                 ("tests/acceptance/test_a.py.bak", "skip low"), ("tests/acceptance/test_.py", "skip low"),
                 ("tests/acceptance/test_a/b.py", "skip low")]
        for path, line in cases:
            with self.subTest(path):
                self.assert_decides(line, tip=self.branch((path, "x\n")), risk="low")


class NeverSkipTest(GateSkipCase):
    def test_a_spec_or_a_spec_criterion_runs_for_low_and_chore(self):
        spec = self.branch(("tests/acceptance/test_widget.py", "x\n"))
        edit = self.branch((OLD_SPEC, "edited\n"))
        code = self.branch(("src/a.py", "x\n"))
        asks = ["- [ ] An Acceptance Spec checks the widget."] + PLAIN
        cases = [
            ("low adds a spec", "run spec-added", {"tip": spec, "risk": "low"}),
            ("chore adds a spec", "run spec-added", {"tip": spec, "ttype": "Chore"}),
            ("low edits a spec", "run spec-added", {"tip": edit, "risk": "low"}),
            ("chore edits a spec", "run spec-added", {"tip": edit, "ttype": "Chore"}),
            ("low criteria name one", "run criteria", {"tip": code, "risk": "low", "criteria": asks}),
            ("chore criteria name one", "run criteria", {"tip": code, "ttype": "Chore", "criteria": asks}),
            ("low without either", "skip low", {"tip": code, "risk": "low"}),
            ("chore without either", "skip chore", {"tip": code, "ttype": "Chore"}),
        ]
        for name, line, task in cases:
            with self.subTest(name):
                self.assert_decides(line, **task)

    def test_criteria_match_a_spec_path_inside_a_sentence(self):
        code = self.branch(("src/a.py", "x\n"))
        cases = [
            (["- [ ] The case in tests/acceptance/test_widget.py passes."], "run criteria"),
            (["- [ ] The widget works", "  as tests/acceptance/test_widget.py shows."], "run criteria"),
            (["- [ ] The acceptance-test gate is unchanged."], "skip low"),
        ]
        for crit, line in cases:
            with self.subTest(crit):
                self.assert_decides(line, tip=code, risk="low", criteria=crit + PLAIN)

    def test_criteria_outside_the_section_do_not_count(self):
        self.assert_decides("skip low", tip=self.branch(("src/a.py", "x\n")), risk="low")


class HighOnlyTest(GateSkipCase):
    def gate_field(self, value):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            lines = [line for line in f if not line.startswith("acceptanceGate:")]
        if value is not None:
            lines.insert(1, f"acceptanceGate: {value}   # who runs it\n")
        with open(path, "w") as f:
            f.writelines(lines)

    def test_high_skips_every_other_risk_unless_the_criteria_ask(self):
        self.gate_field("high")
        spec = self.branch(("tests/acceptance/test_widget.py", "x\n"), ("src/a.py", "x\n"))
        asks = ["- [ ] An acceptance test covers the widget."]
        cases = [("standard", PLAIN, "skip not-high"), ("low", PLAIN, "skip not-high"), ("high", PLAIN, "run spec-added"),
                 ("standard", asks, "run criteria"), ("low", asks, "run criteria"), ("", PLAIN, "run spec-added")]
        for risk, crit, line in cases:
            with self.subTest(risk=risk, crit=crit):
                self.assert_decides(line, tip=spec, risk=risk, criteria=crit)

    def test_high_needs_no_path_in_the_harness_line(self):
        self.gate_field("high")
        self.config("Playwright specs", "npx playwright test")
        code = self.branch(("src/a.py", "x\n"))
        for risk, crit, line in (("standard", PLAIN, "skip not-high"), ("high", PLAIN, "run default"),
                                 ("standard", ["- [ ] An acceptance spec covers it."], "run criteria")):
            with self.subTest(risk=risk, crit=crit):
                self.assert_decides(line, tip=code, risk=risk, criteria=crit)

    def test_all_empty_and_absent_run_a_standard_task(self):
        code = self.branch(("src/a.py", "x\n"))
        for value in ("all", '""', None):
            with self.subTest(value):
                self.gate_field(value)
                self.assert_decides("run default", tip=code)

    def test_an_unknown_value_exits_2(self):
        self.gate_field("hgih")
        self.task(tip=self.branch(("src/a.py", "x\n")))
        self.assert_refused()


class FailTowardRunTest(GateSkipCase):
    def test_mixed_and_empty_diffs_run(self):
        cases = [
            ("docs plus unit test", [("README.md", "x\n"), ("src/test_a.py", "x\n")]),
            ("empty", []),
            ("docs plus code", [("README.md", "x\n"), ("src/a.py", "x\n")]),
            ("harness plus code", [("scripts/harness.sh", "x\n"), ("src/a.py", "x\n")]),
        ]
        for name, changes in cases:
            with self.subTest(name):
                self.assert_decides("run default", tip=self.branch(*changes))

    def test_deleted_and_renamed_specs_run(self):
        cases = [("deleted", (OLD_SPEC, None)), ("renamed", (OLD_SPEC, ("mv", "docs/old.md")))]
        for name, change in cases:
            with self.subTest(name):
                self.assert_decides("run spec-added", tip=self.branch(change))

    def test_unreadable_inputs_exit_2(self):
        tip = self.branch(("src/a.py", "x\n"))
        self.task(tip=tip)
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        cases = [
            ("not a work tree", {"checkout": plain}),
            ("unknown base", {"base": "origin/nope"}),
            ("unknown id", {"rid": "ENG-9"}),
            ("relative project", {"project": os.path.relpath(self.s.project)}),
        ]
        for name, kw in cases:
            with self.subTest(name):
                self.assert_refused(**kw)
        self.assertEqual(self.gate().returncode, 0)

    def test_a_missing_ticket_exits_2(self):
        self.task(tip=self.branch(("src/a.py", "x\n")))
        os.remove(os.path.join(self.s.project, self.ticket_rel))
        self.assert_refused()

    def test_a_bad_branch_tip_exits_2(self):
        for name, tip in (("empty", ""), ("not a commit", "0" * 40)):
            with self.subTest(name):
                self.task(tip=tip)
                self.assert_refused()

    def test_a_malformed_graph_exits_2(self):
        self.task(tip=self.branch(("src/a.py", "x\n")))
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "a") as f:
            f.write("| ENG-2 | x |\n")
        self.assert_refused()


class BranchTipTest(GateSkipCase):
    def test_the_diff_is_taken_to_branch_tip_not_head(self):
        docs = self.branch(("README.md", "x\n"))
        spec = self.branch(("tests/acceptance/test_widget.py", "x\n"))
        for head, tip, line in ((docs, spec, "run spec-added"), (spec, docs, "skip low")):
            with self.subTest(head=head, tip=tip):
                self.s.git("checkout", "-q", "--detach", head)
                self.assert_decides(line, tip=tip, risk="low")


class UnparsableHarnessTest(GateSkipCase):
    def test_a_harness_without_a_path_token_runs(self):
        self.config("Playwright specs in e2e/<name>.spec.ts", "npx playwright test")
        docs = self.branch(("README.md", "x\n"))
        code = self.branch(("src/a.py", "x\n"))
        for name, task in (("low", {"tip": code, "risk": "low"}), ("chore", {"tip": code, "ttype": "Chore"}),
                           ("docs-only", {"tip": docs})):
            with self.subTest(name):
                self.assert_decides("run default", **task)

    def test_an_empty_harness_with_a_command_runs(self):
        self.config("", "npx playwright test")
        self.assert_decides("run default", tip=self.branch(("README.md", "x\n")), risk="low")

    def test_both_empty_still_skips(self):
        self.config("", "")
        self.assert_decides("skip no-harness", tip=self.branch(("src/a.py", "x\n")))

    def test_a_backticked_harness_path_is_a_pattern(self):
        self.config("`e2e/<name>.spec.ts`: Playwright specs", "npx playwright test")
        self.assert_decides("run spec-added", tip=self.branch(("e2e/login.spec.ts", "x\n")), risk="low")

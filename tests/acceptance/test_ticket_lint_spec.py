import os
import subprocess
import sys

from fixture import PLUGIN_ROOT, ScratchCase
from test_ticket_lint_invariants import TICKET

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py")
REPO_MD = """---
criticalPaths:
  - path: src/core.py
    why: decides results
  - path: "src/loop.py"
    symbols: [tick, schedule]
    why: ordering
exemplars: []
---
"""


class SpecLintTest(ScratchCase):
    def setUp(self):
        super().setUp()
        for rel in ("src/core.py", "src/loop.py", "src/util.py", "docs/guide.md"):
            self.s.commit(self.s.code, rel, "x\n", f"add {rel}")
        self.s.git("push", "-q", "origin", "main", cwd=self.s.code)
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets, exist_ok=True)
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write(REPO_MD)

    def lint(self, scope="- `src/util.py`: edit", risk="standard", loc="1", deps="none",
             criteria="- [ ] one", questions="none", graph=None, typ=None, context=None, spec=True):
        text = TICKET.format(inv="none", scope=scope)
        if typ:
            text = text.replace("**Type**: Chore", f"**Type**: {typ}")
        if context is not None:
            text = text.replace("## Context\n\nc\n", f"## Context\n\n{context}\n")
        text = (text.replace("**Risk**: standard", f"**Risk**: {risk}")
                .replace("**LOC estimate**: 1", f"**LOC estimate**: {loc}")
                .replace("**Depends on**: none", f"**Depends on**: {deps}")
                .replace("- [ ] one", criteria)
                .replace("## Open questions\n\nnone", f"## Open questions\n\n{questions}"))
        path = os.path.join(self.tickets, "T-001-title.md")
        with open(path, "w") as f:
            f.write(text)
        args = ["--graph", graph] if graph else []
        if spec:
            args += ["--spec", self.s.code, "origin/main"]
        done = subprocess.run([sys.executable, SCRIPT, *args, path],
                              capture_output=True, text=True, timeout=60)
        self.err = done.stderr
        return done.returncode, done.stdout

    def set_critical(self, field):
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write(f"---\n{field}exemplars: []\n---\n")

    def test_one_line_critical_paths_require_high(self):
        self.set_critical("criticalPaths: [src/util.py, \"src/core.py\"]  # [] when none\n")
        code, out = self.lint("- `src/core.py`: edit")
        self.assertEqual(code, 1)
        self.assertIn(" critical-path: Scope touches criticalPaths file `src/core.py`", out)
        self.assertEqual(self.lint("- `src/core.py`: edit", risk="high"), (0, ""))

    def test_rejected_critical_paths_exit_2_before_any_lint_output(self):
        for field, found in (
                ("criticalPaths: src/core.py\n", "criticalPaths: src/core.py"),
                ("criticalPaths: {path: src/core.py}\n", "criticalPaths: {path: src/core.py}"),
                ("criticalPaths: [src/core.py,\n  src/loop.py]\n", "criticalPaths: [src/core.py,"),
        ):
            self.set_critical(field)
            for ticket in ({"risk": "standard"}, {"risk": "high"}, {"risk": "urgent"}):
                with self.subTest(field=field, **ticket):
                    self.assertEqual(self.lint(**ticket), (2, ""), self.err)
                    self.assertIn(f"REPO.md: criticalPaths: unreadable value: {found}\n", self.err)
                    self.assertEqual(len(self.err.splitlines()), 1, self.err)

    def test_rejected_critical_paths_are_not_read_without_spec(self):
        self.set_critical("criticalPaths: src/core.py\n")
        self.assertEqual(self.lint(spec=False), (0, ""), self.err)

    def test_a_directory_argument_checks_critical_paths_before_linting(self):
        self.lint(risk="urgent")
        self.set_critical("criticalPaths: src/core.py\n")
        done = subprocess.run([sys.executable, SCRIPT, "--spec", self.s.code, "origin/main", self.tickets],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual((done.returncode, done.stdout), (2, ""), done.stderr)

    def criterion_line(self, text):
        with open(os.path.join(self.tickets, "T-001-title.md")) as f:
            return [i for i, l in enumerate(f, 1) if l.strip() == f"- [ ] {text}"][0]

    def test_bug_without_docs_line_warns_and_other_types_do_not(self):
        code, out = self.lint(typ="Bug", context="c")
        self.assertEqual(code, 0)
        self.assertIn("warning: docs:", out)
        for typ in ("Feature", "Chore", "Docs"):
            with self.subTest(typ=typ):
                self.assertNotIn(" docs:", self.lint(typ=typ, context="c")[1])

    def test_bug_docs_line_with_present_doc_is_clean(self):
        self.assertEqual(self.lint(typ="Bug", context="c\n\nDocs: `docs/guide.md` Flow"), (0, ""))

    def test_docs_none_needs_text_after_none(self):
        for text, warns in (("Docs: none", True), ("Docs:   none   ", True),
                            ("Docs: none, file a docs item", False), ("Docs: none `Document the lock`", False)):
            with self.subTest(text=text):
                code, out = self.lint(typ="Bug", context=f"c\n\n{text}")
                self.assertEqual(code, 0)
                self.assertEqual("warning: docs:" in out, warns, out)

    def test_docs_line_path_missing_at_ref_errors_only_with_spec(self):
        context = "c\n\nDocs: `docs/gone.md` Flow"
        code, out = self.lint(typ="Bug", context=context)
        self.assertEqual(code, 1)
        self.assertIn("docs: `docs/gone.md`", out)
        self.assertEqual(self.lint(typ="Bug", context=context, spec=False), (0, ""))

    def test_docs_line_skips_headings_phrases_and_item_titles(self):
        context = "c\n\nDocs: `docs/guide.md` `## Flow`, `Lock lease section`, `Document the lock`, `Flow`"
        self.assertEqual(self.lint(typ="Bug", context=context), (0, ""))

    def test_clean_ticket_passes(self):
        self.assertEqual(self.lint(), (0, ""))

    def test_missing_path_errors_unless_marked_new(self):
        code, out = self.lint("- `src/gone.py`: edit\n- `gone.py`: edit")
        self.assertEqual(code, 1)
        self.assertEqual(out.count(" path: "), 2, out)
        self.assertEqual(self.lint("- `src/fresh.py`: new module")[0], 0)

    def test_non_files_are_skipped(self):
        scope = "- `/api/fight`, `/simplify`, `./army`, `Scratch.run`, `REPO.md`, `.claude/x/y.md`, `a/b`"
        self.assertEqual(self.lint(scope), (0, ""))

    def test_out_of_scope_paths_are_not_checked(self):
        self.assertEqual(self.lint("- `src/util.py`\n\n**Out of scope:** `src/gone.py`")[0], 0)

    def test_loc_over_400_warns(self):
        for loc in ("401", "450", "800"):
            code, out = self.lint(loc=loc)
            self.assertEqual(code, 0, loc)
            self.assertIn(": warning: loc: ", out, loc)
        self.assertEqual(self.lint(loc="400"), (0, ""))

    def test_loc_over_800_is_an_error(self):
        for loc in ("801", "1,200"):
            code, out = self.lint(loc=loc)
            self.assertEqual(code, 1, loc)
            self.assertIn(" loc: ", out)
            self.assertNotIn("warning: loc", out)

    def test_critical_path_without_symbols_requires_high(self):
        code, out = self.lint("- `src/core.py`: edit")
        self.assertEqual(code, 1)
        self.assertIn(" critical-path: ", out)
        self.assertEqual(self.lint("- `src/core.py`: edit", risk="high")[0], 0)

    def test_critical_path_with_symbols_warns(self):
        code, out = self.lint("- `src/loop.py`: edit")
        self.assertEqual(code, 0)
        self.assertIn("warning: critical-path", out)
        self.assertIn("tick, schedule", out)

    def test_depends_needs_a_row_or_ticket_file(self):
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        code, out = self.lint(deps="T-009", graph=graph)
        self.assertIn(" depends: ", out)
        with open(os.path.join(self.tickets, "T-009-old.md"), "w") as f:
            f.write("# T-009: old\n")
        self.assertNotIn(" depends: ", self.lint(deps="T-009", graph=graph)[1])

    def test_criteria_warnings(self):
        code, out = self.lint(criteria="- [ ] `src/util.py:12` returns 1\n- [ ] grep `src/util.py` finds no foo\n"
                                       "- [ ] search `docs/guide.md` for the word")
        self.assertEqual(code, 0)
        self.assertIn("warning: stale-number", out)
        self.assertEqual(out.count("warning: code-search"), 1, out)

    def test_review_only_criteria_warn_per_phrasing(self):
        for text in ("no component compares x; checked by review", "Checked By Review against the diff",
                     "reviewer confirms the flag is gone", "review checks the wiring", "REVIEW READS the helper",
                     "absence shown by reading the diff", "shown By Reading The Code"):
            with self.subTest(text=text):
                code, out = self.lint(criteria=f"- [ ] a test covers it\n- [ ] {text}")
                self.assertEqual(code, 0)
                self.assertEqual(out.count("warning: review-only"), 1, out)
                self.assertIn(f"T-001-title.md:{self.criterion_line(text)}: warning: review-only", out)

    def test_review_only_message_says_data_in_a_source_file_is_runnable(self):
        out = self.lint(criteria="- [ ] the list covers every real-world entry; checked by review")[1]
        self.assertIn("data held in a source file (a list, a table, a set) is runnable and needs a test", out)
        self.assertIn("Scope fix the set's size and boundary cases", out)

    def test_review_mention_without_review_proof_does_not_warn(self):
        for text in ("the report records a mutation and review rejects a missing record",
                     "`test_x` fails when the flag is set; review is not involved"):
            with self.subTest(text=text):
                self.assertNotIn("review-only", self.lint(criteria=f"- [ ] {text}")[1])

    def test_review_only_needs_spec(self):
        self.assertNotIn("review-only", self.lint(criteria="- [ ] checked by review", spec=False)[1])

    def test_structure_claim_warns_once_per_criterion_for_each_family(self):
        for text in ("a test fails if the folding is not shared with `normalizeName`",
                     "the helper is shared with `f`", "the parsers are shared between both",
                     "the folding is not shared",
                     "`a` shares the same helper with `f`", "`a` shares the logic of `f`",
                     "The component imports no server-only module; the type check and lint pass",
                     "the module does not import `b`", "the module doesn't import `b`",
                     "the modules do not import `b`", "the modules don't import `b`",
                     "the module never imports `b`", "it goes through a private helper",
                     "it goes through a shared helper",
                     "the helper is not shared with `f` and is shared with `g`",
                     "THE HELPER IS SHARED WITH `F`"):
            with self.subTest(text=text):
                code, out = self.lint(criteria=f"- [ ] a test covers it\n- [ ] {text}")
                self.assertEqual(code, 0)
                self.assertEqual(out.count("warning: structure-claim"), 1, out)
                self.assertIn(f"T-001-title.md:{self.criterion_line(text)}: warning: structure-claim", out)

    def test_structure_claim_ignores_observable_behavior_and_data_sharing(self):
        for text in ("a module loads while a forbidden import throws",
                     "a sibling ticket that shares a file with the linted ticket",
                     "it shares a file with the linted ticket",
                     "the two tickets share the same file"):
            with self.subTest(text=text):
                self.assertNotIn("structure-claim", self.lint(criteria=f"- [ ] {text}")[1])

    def test_structure_claim_message_gives_the_advice(self):
        out = self.lint(criteria="- [ ] the helper is shared with `f`")[1]
        self.assertIn("describes how code is organized", out)
        self.assertIn("keep the structure in Scope and state what a test observes", out)

    def test_structure_claim_needs_spec(self):
        self.assertNotIn("structure-claim", self.lint(criteria="- [ ] the helper is shared with `f`", spec=False)[1])

    def test_open_question_warns(self):
        code, out = self.lint(questions="- owner: which default?")
        self.assertEqual(code, 0)
        self.assertIn("warning: open-question", out)

    def test_without_spec_no_spec_rules_run(self):
        path = os.path.join(self.tickets, "T-001-title.md")
        self.lint("- `src/gone.py`: edit")
        done = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True, timeout=60)
        self.assertNotIn(" path: ", done.stdout)

# ENG-205 spec-gate 4

Lint (`ticket-lint.py --graph --spec origin/main`): no errors, no warnings.

Checks run against origin/main:
- Scope sites exist: `spec_checks` review-only message (scripts/ticket-lint.py:342), the docstring `review-only` paragraph (:36), agents/ticket.md Write bullet (:142), agents/spec-gate.md item 2 (:47), and `test_review_only_criteria_warn_per_phrasing` with its siblings and the `lint` helper in tests/acceptance/test_ticket_lint_spec.py.
- Grep of agents, commands, pipelines, references, docs, templates and README for other statements of the carve-out finds none beyond the listed sites. ticket.md:181-183 and spec-gate.md:121 are the high-risk decision-logic rule and are correctly left alone.
- Criterion 1 is a runnable test that fails at the base. It pins content (data in a source file is runnable and needs a test; a completeness claim fixes size and boundary cases in Scope), not exact wording. The existing tests assert only code and line, so they are unaffected.
- Criterion 2 covers prose that no test can run, so it may be reviewer-confirmed. It has an input scenario and a base/changed record.
- Risk standard is right. ticket-lint.py is not a criticalPaths entry. The Depends-on rows (ENG-203, ENG-179, ENG-196) cover the shared docstring and ticket.md edits. No exception clause is added, so item 17 does not apply. Type Bug has Context cause, a Docs line, and a regression criterion. Open questions: none.

Notes: none blocking.

## Verdict
verdict: READY

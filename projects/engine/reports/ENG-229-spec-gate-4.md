# ENG-229 spec-gate 4

Read at `origin/main` after fetch. `ticket-lint.py --graph ... --spec` printed nothing and exited 0. No scratch checkout was needed.

## Checks

- Grounded scope: `scripts/ticket-lint.py` has `spec_checks` and its Acceptance criteria loop next to `review-only`. The module docstring has the `review-only` entry. `agents/ticket.md` has the "Criteria describe behavior, not today's code" bullet. `tests/acceptance/test_ticket_lint_spec.py` has `test_review_only_criteria_warn_per_phrasing` and its neighbours. All exist.
- Testable criteria: every behavior criterion is a lint-run test through the existing `SpecLintTest.lint` helper. Row coverage and the non-match are tied to Scope's table. The docstring and `ticket.md` criterion is on text and may be reviewer-confirmed.
- Existing tests: no test in `tests/` or `scripts/` at base contains a phrasing the new rules match. `test_criteria_warnings` and the review-only tests use criteria that no row matches. The claim that existing tests are unaffected holds.
- Risk standard: `scripts/ticket-lint.py` and `agents/ticket.md` are not in `criticalPaths`. This is a plain Bug.
- Docs: the docstring is the only rule list. `agents/spec-gate.md` and `docs/guide.md` carry no rule list. The only other statement of "behavior, not today's code" is the `agents/ticket.md` bullet, which Scope edits.
- Rule exceptions: the ticket adds none.
- Unverified assumptions: none, correct. The change uses only regex and a local script.
- Size: about 35 LOC, no dependencies.

## Notes

- The "not shared" row is broad and can warn on a behavior criterion such as "the lock is not shared across projects". It is only a warning, and the implementer may keep it as written.
- Criterion 6 puts the docstring under review confirmation. That is acceptable because it is doc text.

## Verdict
verdict: READY

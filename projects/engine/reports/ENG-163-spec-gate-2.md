# ENG-163 spec-gate report 2

**Verdict: READY**

ticket-lint with `--graph` and `--spec` against `origin/main`: no errors, no warnings, exit 0.

## Checks
- Grounded scope: `scripts/ticket-lint.py` `spec_checks` has the Acceptance-criteria loop with the `stale-number` and `code-search` rules. The header `--spec` rule list has both entries. `tests/acceptance/test_ticket_lint_spec.py` has `test_criteria_warnings` and `test_without_spec_no_spec_rules_run`. `agents/ticket.md` has the "Criteria hold whatever merges first" bullet group (line 113).
- Dependent tests: the three lint test files use no review-proof criteria text. Searching origin/main agents, references, templates and docs for review-proof phrasing finds only `agents/spec-gate.md` lines 42, 94 and 112. Those are the rule itself, in spec-gate's own checklist rather than in any criterion, so nothing goes stale.
- Docs: nothing outside `scripts/ticket-lint.py` and the tests mentions `code-search` or `stale-number`, so no doc lists the `--spec` rules.
- Criteria are behavior-level and testable. They pin no counts and quote no current function names. Criterion 2 gives an example that does not match the pattern.
- No rule-exception clause is added (item 17). Risk `standard` is right for authoring tooling. No new external dependency. On merge `none` is valid.

## Notes (non-blocking)
- The proposed pattern `review(er)? (confirms|checks|reads)` also matches legitimate criteria such as "the implementer records the mutation and review checks that record". That wording is common in factory tickets. The result is only a warning, but the implementer could require a claim of proof ("proven by", "confirmed by") or accept the noise. Criterion 2's negative test is the guard.
- `agents/ticket.md` already says removed code is proven gone by a test or the typecheck, never a search. The new bullet should extend that bullet group rather than repeat it. Scope is narrow enough that this is fine.

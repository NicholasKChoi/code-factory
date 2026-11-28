# ENG-163 spec gate 6

**Verdict**: READY

## Checks run
- `ticket-lint.py --graph ... --spec` at origin/main: no errors, no warnings, exit 0.
- Scope sites exist at origin/main. `spec_checks` has the `code-search` and `stale-number` loop at ticket-lint.py ~L277-283. `agents/ticket.md` has the "Criteria hold whatever merges first" group (L113), the "Logic a reviewer would have to check by eye" bullet (L152) and its "review reads it" sentence. `spec-gate.md` item 2 says "a test or reviewer can confirm" (L43). `test_criteria_warnings` exists in tests/acceptance/test_ticket_lint_spec.py.
- Item 17 (exception clause, "except logic a high ticket moves into a script"): I grepped agents, commands, pipelines, references, docs, README and templates for review-only proof statements. The hits are spec-gate item 16 (L112), review.md (prose-only Bug and Docs), ticket.md's observable-and-testable bullet and templates/ticket.md. The ticket's Scope search lists all of them. None are left out, and the ones left unchanged agree with the new rule.
- Tests: no test under tests/ or bot/tests/ contains a criterion that matches the pattern, so no existing test depends on the change.
- Risk `standard` is fine. scripts/ticket-lint.py, agents/ticket.md and agents/spec-gate.md are not in criticalPaths. Item 16 does not apply.
- No Open questions. `On merge: none` is valid. No input validation or external assumptions. Size is small.

## Notes (non-blocking)
- Criteria 48 and 49 are reviewer-confirmed because they cover prompt text, which the carve-out allows.
- The pattern matches "review checks that record". The ticket accepts this noise and criterion 2 covers the non-claim case.

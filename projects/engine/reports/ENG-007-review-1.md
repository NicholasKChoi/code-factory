# ENG-007 review 1

Verdict: APPROVE
Tip reviewed: cd8b8a4b63a5fe6dcb6cafca81ae00626f2042c2 (base 118c181), full review.

## Blocking findings
None.

## Acceptance criteria
- Docs ticket with Milestone none lints with exit 0, no output: pass. `test_valid_types_pass` asserts `(0, "")` for Docs; it would fail at the base with a `type` error (implementer's mutation record matches).
- Unknown type still errors, exit 1: pass. `test_unknown_type_is_an_error_naming_every_valid_type` asserts code 1 and the exact message; widening the check fails it.
- Error message and legacy warning name all four types: pass. Both strings at scripts/ticket-lint.py:108 and :110 say "Feature, Bug, Chore, or Docs"; both pinned by assertIn.
- templates/ticket.md lints clean: pass. `test_template_lints_clean` covers it (see note 1).
- commands.lint and commands.unit pass: pass. I ran py_compile (ok) and unit discover (71 tests, OK, 18 skipped). The new tests live in bot/tests, which commands.unit covers.
- No INVARIANTS.md regressions: none touched; the diff is confined to ticket-lint.py, one test file, and CHANGELOG.

## Ticket type (Bug)
The implementer's report records the regression test failing at the base on the assertion that names the bug (`(1, "...type...") != (0, '')`). The fix is at the cause the ticket names (TYPES and the two strings). No pre-existing tests were edited.

## Doc claims
The CHANGELOG line is true: TYPES includes Docs, both messages list four types. Grep of scripts, agents, commands, pipelines, references, docs and templates for the type list finds no other restatement besides templates/ticket.md, which already lists Docs.

## Linter
`commands.lint` (py_compile) passes. There is no further lint config.

## Review bot
`REPO.md` has no `reviewBot` block; skipped.

## Conventions
test_ticket_lint.py follows the exemplar bot/tests/test_board.py (unittest, script run as a subprocess). It uses subTest over a table of types, not separate blocks. No logging or error handling in play.

## Correctness
No inversion found. The `elif typ not in TYPES` branch is unchanged. Legacy types are still warn-only.

## Non-blocking notes
1. `test_template_lints_clean` cannot fail from this change: `lint()` skips the type check for templates (`not template`). It is an acceptance criterion rather than a claim of the change, and it can still fail on other template defects.
2. `test_valid_types_pass` omits Feature. This is harmless since the set literal is unchanged for it.
3. REPO.md `commands.unit` comment says "67 tests"; it is now 71. REPO.md is on the state branch, so the manager should update it.

## Coverage
Reviewed all three changed files and ran the unit suite and the compile lint at the tip. No UI in the diff. Acceptance suite not run, per gate rules.

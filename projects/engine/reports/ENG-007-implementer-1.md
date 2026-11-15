# ENG-007 implementer report

Status: needs_review
Branch: eng-007-ticket-lint-accept-docs-type, tip cd8b8a4b63a5fe6dcb6cafca81ae00626f2042c2
Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-007-ticket-lint-accept-docs-type

## Files
- scripts/ticket-lint.py: Docs added to TYPES; type error and legacy warning say "Feature, Bug, Chore, or Docs".
- bot/tests/test_ticket_lint.py: new subprocess tests (runs under commands.unit).
- CHANGELOG.md: Unreleased line.

## Tests
bot/tests/test_ticket_lint.py, 4 tests, pass. Invariants: Docs/Chore/Bug tickets lint with exit 0 and no output; an unknown type ("Docz") exits 1 with the exact four-type message; legacy "Task" warns with the four-type text and exits 0; templates/ticket.md lints clean.
Full unit: 71 tests OK (18 skipped). Acceptance suite (also run): 27 OK. Lint command: passes.
Base failure: with Docs removed from TYPES, test_valid_types_pass (typ='Docs') fails on the `(1, "...type...") != (0, '')` assertion.
Pre-existing tests edited: none.

## Mutation checks
- scripts/ticket-lint.py TYPES without "Docs": test_valid_types_pass fails for Docs. Undone.
- `elif typ not in TYPES` replaced by `elif False`: test_unknown_type... fails (`0 != 1`). Undone.
- Message text is pinned by assertIn in two tests; the template test is a ticket AC and cannot fail from my change alone.
- I briefly reverted my own edit with `git checkout` during the first mutation and re-applied it; the committed diff is correct.

## Docs claims
- CHANGELOG: "`scripts/ticket-lint.py` accepts `Type: Docs`, which `templates/ticket.md` and the docs pipeline already define; its type messages name all four types." True per TYPES and the two messages.
- Grep for other type-list restatements not re-run beyond the ticket's own claim.

## Notes
- Stale count: REPO.md `commands.unit` comment says "67 tests"; now 71. REPO.md lives on the state branch, so I did not edit it; the manager should update it.
- No codegen or build configured. No unverified assumptions added.
- Out-of-scope findings: none (Docs milestone rule remains out of scope).

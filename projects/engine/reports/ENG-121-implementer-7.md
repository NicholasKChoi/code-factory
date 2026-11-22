# ENG-121 implementer 7 (Rework 1)

Ticket ENG-121, branch eng-121-ticket-lint-invariants-must-list-every-match, tip ba838571dc659b5e2f5a1187743d8e125a59c371 (was 91ecab4), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-121-ticket-lint-invariants-must-list-every-match. No origin/<branch> ref existed, so the own-commit check was skipped; tip was unchanged by checkout.sh.

## Files touched
- tests/acceptance/test_ticket_lint_invariants.py: replaced the three new tests with `MISSING_CASES` (beside `GLOB_CASES`) and one `test_every_unnamed_matching_entry_is_reported` subTest table, the six rows from the review. Per row: returncode, `: invariants:` count, each missing title present and each non-missing title absent, `` `s/x-state.sh` `` when State scripts is missing, `:8: invariants` when missing is non-empty.
- Ticket: Rework 1 checkbox ticked.

## Tests
`test_ticket_lint*.py`: 25 pass (invariants file: 9 pass). `py_compile` of scripts and tests: ok. No production code changed.

## Mutation checks (scripts/ticket-lint.py, each undone via git checkout; tree clean apart from the test file)
- :366 only fire for `none`: fails Everywhere, "Guarded dir (reason)", and "gUARDED DIR" rows (0 != 1).
- :366 case-sensitive compare: fails both case rows (2 != 1, and 1 != 0).
- :368 `break` after first report: fails none and Everywhere rows (1 != 2).
- :367 line 1 instead of the field line: fails `:8: invariants` on every non-passing row, plus the older test.
- :366 drop the name check: fails reason and both case rows, and the listing-passes row (1 != 0).
- :368 drop the Scope path from the message: fails the `` `s/x-state.sh` `` assertion on the State-scripts-missing rows.

Rows that pass only (`"Guarded dir, State scripts"` and the one-path case row) were killed by the name-check and case-sensitive mutations (1 != 0).

## Other
Doc claims: none added. Codegen: none set. Lint (py_compile part): ok; full `commands.lint` and `commands.unit` not rerun (test-only change; review ran lint at the prior tip). Invariants: unchanged, test-only change. Unverified assumptions: none added. Out-of-scope findings: none.

Status: needs_review

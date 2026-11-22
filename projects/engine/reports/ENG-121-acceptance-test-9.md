# ENG-121 acceptance-test 9

Verdict: PASS. No tests written (the diff's spec already covers every boundary criterion); no commit; tip unchanged at ba838571dc659b5e2f5a1187743d8e125a59c371.

## Tests run
- `python3 -m unittest discover -s tests/acceptance` (full suite, harness ran): 553 tests, OK.
- `test_ticket_lint*.py`: 25 tests, OK.
- Ticket file linted with the changed script against the state dir INVARIANTS.md: exit 0, no `invariants` error. `templates/ticket.md`: exit 0.
- Lint step (py_compile part of `commands.lint`): ok.

## Coverage of the spec (tests/acceptance/test_ticket_lint_invariants.py)
Covered through the CLI: non-`none` field with a missing second entry (exit 1, names it); both reported in one run; case-insensitive names; mixed-case row reports only the unnamed one; unmatched listed entry passes; entry without Paths, out-of-scope marker, missing INVARIANTS.md all pass; error line is the Invariants field line (:8); template lints clean. Nothing left uncovered, so I wrote nothing.

## Mutation checks (scripts/ticket-lint.py, each undone with git checkout; git diff --exit-code clean)
- Check only for `none` (old condition, line ~359): rows Everywhere, "Guarded dir (reason)", gUARDED DIR fail.
- `break` after first report (~367): rows `none` and `Everywhere` fail (count of errors).
- Drop `.lower()` on title: rows gUARDED DIR (both scopes), "Guarded dir, State scripts", and the none/listing test fail.
- Drop `.lower()` on value: same rows fail.
- Substring replaced by equality: rows "Guarded dir (reason)" and "Guarded dir, State scripts" fail.
- Line number hardcoded to 1: `:8: invariants` assertion fails in the missing rows and the none test.
- Matched path taken as first Scope path only: the `` `s/x-state.sh` `` assertion fails (rows none, Everywhere, reason, gUARDED DIR).
- Error raised for a listed entry with no matching path (inverted logic): `test_listed_entry_without_matching_scope_passes` fails (along with most others, since the break was coarse).
- Every table row and the assertions (exit code, count, title present/absent, matched path, line number) was failed by at least one break above.

## Failures
None.

## Not expressible
None. The "this ticket lints clean" criterion lives in the state dir, not the repo, so I checked it by running the script by hand rather than as a test.

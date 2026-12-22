# ENG-297 acceptance-test report 7

Branch eng-297-port-migration-check, tip tested 3df8060f, new tip 05d47c6ca0e2d227b1f148c7c79b38849f5afe31.

## Tests written

New file `tests/acceptance/test_migration_check_edges.py` (CLI boundary, reuses `MigrationCheckCase`). The existing spec files already cover the ticket criteria; these pin behavior they leave out:

- `test_a_dangling_symlink_is_not_a_migration`: a dangling `002-*` symlink is skipped.
- `test_a_live_symlink_counts_as_a_migration`: a live symlink with a repeated number is a duplicate.
- `test_entries_without_a_three_digit_dash_prefix_are_ignored`: rows `README.md`, `0100-x.md`, `12-x.md`, `003_x.md`, `004x.md`.
- `test_blanks_after_the_colon_are_allowed`: `stateVersion:<tab><spaces>2`.
- `test_the_first_stateversion_line_decides`: both orders of two `stateVersion` lines.
- `test_leading_zeros_in_the_stateversion_are_read_as_decimal`: `09` against highest 9.

## Run

One command run from the `tests/acceptance` dir (`commands.acceptanceSetup` is empty): `test_migration_check_edges`, `test_migration_check`, `test_migration_check_model`: 42 tests, OK, 0 skipped. The harness ran.

## Skipped tests

None.

## Mutation checks

Run in the `mutate-eng-297` scratch (stdlib only, no provisioning commands). Each break was reset with `git checkout --` and `git diff --exit-code`.

| Break (`scripts/migration-check.py`) | Item | Failing assertion |
|---|---|---|
| `:33` drop `not os.path.exists` skip | dangling symlink | `(1, 'duplicate migration number 002: ...') != (0, '')` |
| `:33` skip every symlink (`os.path.islink`) | live symlink counts | `0 != 1` in `fails()` |
| `:14` pattern `[0-9]{3}` (no dash), number read from the leading digits | rows `003_x.md`, `004x.md` | `(1, 'missing migration number 005...') != (0, '')` |
| `:14` pattern `[0-9]{2,}-` | row `12-x.md` | `missing migration number 003...` |
| `:14` pattern `[0-9]{3,}-` | row `0100-x.md` | `missing migration number 003...` |
| `:14` pattern `[0-9]*` | row `README.md` | `migration README.md is numbered 000...` |
| `:15` `stateVersion: ` with one space only | blanks allowed | `has no stateVersion` |
| `:22` scan the lines reversed | first line decides | `stateVersion 9 ... does not match` |
| `:26` return the digit string (string compare) instead of int | leading zeros read as decimal (rejected alternative) | `stateVersion 09 ... does not match` |

Every item failed on its own assertion. No setup error, no crash.

tree-record.py of the task checkout, before and after the scratch:
`?? tests/acceptance/test_migration_check_edges.py`, hash `b305f08cce231a4491de73be5df3ad05f8b9672e`. The two outputs match. The scratch was removed.

## Failures

None.

## Not expressible

None.

## Verdict
verdict: PASS
tip: 05d47c6ca0e2d227b1f148c7c79b38849f5afe31

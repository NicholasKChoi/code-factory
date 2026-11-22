# ENG-131 acceptance-test 9

Verdict: PASS. Tip 64cd9ef79f82baa3a62bffc4066c562e7779ecdd. No tests written, no commit.

## Coverage
The spec tests/acceptance/test_pass_context.py (added by the diff) covers every ticket criterion
observable at the script and allow.sh boundary: usage errors under four env setups, the unit table and
rejected names, off rows, missing stream, inclusive boundary, last top-level event, field sum, no top-level
event, bad lines, marker on over/ok/off and unwritable marker, prompt-call test, allow.sh base group.
fixture.py REMOVED_VARS is exercised by the off rows. Nothing left uncovered, so nothing added.

## Run (harness ran, in task checkout)
`python3 -m unittest test_pass_context test_allow_coverage test_simplify_proof` in tests/acceptance:
45 tests, OK.

## Mutation checks
Run in scratch `mutate-ENG-131` (created with checkout.sh scratch, no provisioning needed: stdlib python and
bash only). Each break applied to scripts/pass-context.sh, test_pass_context run, file reset. Every break
failed the test, row, or assertion that claims it:
- Unit table: accept any unit (line 42-45) fails the rejected-name rows; accept `rebase`, accept `simplify`
  (the rejected alternative: extra names), case-insensitive match (`GATE` row) each fail their rows; dropping
  each of the 7 units (line 43) fails test_every_table_unit_reaches_the_cap_check and the prompt-call test
  for that unit.
- Arg checks: `$1 != check` removed (`status` row), `$# -ne 2` relaxed (extra-arg row) fail.
- Ordering: unit check moved below the off block fails the `env unset` and `cap 0` rows; a stream read
  before the unit check (exit 1 if stream unreadable) fails the `missing stream` usage rows (18 failures).
- Cap env: validation removed fails invalid-cap rows; validation only when stream set fails the
  stream-unset rows; off ignoring empty stream, empty cap, cap 0, and `00` (regex `^0$`) each fail their own
  OffTest row.
- Comparison: `<=` instead of `<` (strict at cap) fails the 120000 row.
- Context: peak instead of last, counting sub-agent events, dropping each of input, cache_creation,
  cache_read, adding output tokens each fail (last-event, sum-row, and marker tests).
- Bad lines: break on bad JSON fails cut-off and empty rows; non-dict not skipped fails array and scalar rows.
- Marker: no write, no trailing newline, append mode, write on ok each fail; unwritable-marker error fatal
  or silent fails that test; over exit 1 fails the exit-3 tests.
- Stream error: silent continue on OSError and message without the path fail the unreadable-stream rows.
Scratch removed (`checkout.sh remove` succeeded). Task checkout status listing empty before and after;
tracked-diff hash e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 before and after, identical.
Break script was a temporary file outside any checkout, deleted.

## Failures
none. Lint not run (no files written).

## Not expressible
Criteria on commands/manage.md, upgrade.md, init.md, guide.md, and CHANGELOG wording stay review-only
(project rule: no wording tests); only the prompt-call test pins the manage.md calls.

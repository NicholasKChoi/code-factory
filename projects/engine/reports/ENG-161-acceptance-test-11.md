# ENG-161 acceptance-test report 11

Verdict: PASS. Tip b8df3cf (no commit made; no new tests needed).

## Tests written
None. The implementer's specs on the branch already cover every criterion observable through the boundary, so I added nothing:
- tests/acceptance/test_drive_loop.py `test_log_names_are_exclusive_and_sorted_under_a_frozen_clock`: frozen-date shim, pre-existing names byte-identical, counter fallback `_01`/`_02`, sort order, exit 0, header.
- tests/acceptance/test_control.py `test_last_drive_reads_seconds_and_suffixed_names_newest_by_name`: 3 rows (minute then seconds, seconds then minute, suffix after plain).
- tests/acceptance/test_drive_cost.py `test_seconds_and_suffixed_names_are_counted_and_malformed_ones_ignored`: 4 counted, 4 ignored names.
- Existing minute-form and ignored-name fixtures still pass.
- The manage.md doc criterion is not testable (no wording tests, per project rules).

## Run
Harness ran (acceptanceSetup empty). `python3 -m unittest discover -s tests/acceptance -p <file>`: test_control 38 OK, test_drive_cost 26 OK, test_drive_loop 41 OK. Lint (bash -n, py_compile) OK; shellcheck not run locally.

## Mutation checks
Ran in scratch `mutate-ENG-161` (`checkout.sh scratch` only, no dependencies to install). Each break was reset with `git checkout --` and `git diff --exit-code` was clean. Scratch removed. `tree-record.sh` on the task checkout before and after: identical (empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f).

Control (`scripts/control.py:52` regex, `:245` sort), against the control test:
- Minute-only regex: all 3 rows fail (`running or interrupted (1 passes so far)` vs `2 passes, drained`).
- Suffix rejected (`(?:\d\d)?`): row 3 fails.
- Newest by mtime (rejected alternative to by-name): rows 2 and 3 fail.
- Minute form padded above seconds: all rows fail (same assertion).
- `_` replaced by `-` in the sort key (suffix sorts before plain): row 3 fails.

Cost (`scripts/drive-cost.py:71` `LOG_NAME`), against the cost test; each fails the `passes 4,` assertion:
- Minute form dropped (`-\d{6}(?:_\d\d)?`): passes 3. This covers counted `20261116-0000`.
- Loose width (`\d{4,6}`): passes 6. This covers ignored `20261116-00000`.
- Suffix rejected: passes 2. This covers `_01` and `_10`.
- Minute plus suffix accepted: passes 5. This covers ignored `0000_01`.
- One-digit suffix accepted: passes 5. This covers ignored `_1`.
- Three-digit suffix accepted: passes 5. This covers ignored `_001`.
- Suffix only `_0x`: passes 3. This covers counted `_10`.

Loop (`scripts/drive-loop.sh`), against the loop test:
- Line 148 `set -C; : >` replaced by `>>`: fails the byte-identical check on `drive-20261118-090000.md`.
- Replaced by plain truncating `>` (no `set -C`): fails the same check.
- Final `exit "$status"` replaced by `exit 3`: fails `assertEqual(code, 0)` (3 != 0).
- `until` body replaced by `exit 1` only fails inside the `drive` helper (IndexError), so it does not isolate `code`; the `exit 3` break does.
- Header `# drive loop:` changed to `# drive:`: fails the `lines[0].startswith` assertion.
- Line 153 `_%02d` changed to `-%02d`: fails the sorted assertion (`-01` sorts before the plain name).
- Counter starting at 1: fails the `made ==` pin (`_02, _03`).
- Fallback that bumps the second instead of a counter suffix (rejected alternative): fails the `made ==` pin.
- Truncating `drive-20261118-0859.md` at start: fails the byte-identical check on that file.

Every added item matches a break that failed it. No unmatched items.

## Failures
None.

## Not expressible
The `commands/manage.md` Run log wording criterion is not tested (wording in a command file).

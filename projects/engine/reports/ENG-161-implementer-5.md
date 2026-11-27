# ENG-161 implementer report 5

Status: needs_review
Branch: eng-161-log-names-seconds-exclusive (base main 7bfd708), tip f57e9dd0b9bb87bcd19ccb6c130473de914d529d
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-161-log-names-seconds-exclusive

## Files
- scripts/drive-loop.sh: log named `drive-YYYYMMDD-HHMMSS.md`, created with `( set -C; : > "$log" )` in an `until` loop; a taken name gets `_01`..`_99` (fixed-width, `_` sorts after `.`); exit 1 past `_99`. Header comment updated.
- scripts/control.py: `DRIVE_LOG` accepts HHMM, HHMMSS, HHMMSS_NN; HH:MM display unchanged.
- scripts/drive-cost.py: `LOG_NAME` accepts the same three forms; header Window text updated.
- commands/manage.md: Run log uses `%H%M%S`, no-clobber create, `_NN` fallback, same sort rule; resume rule untouched.
- tests/acceptance/test_drive_loop.py: frozen-`date` test (pre-created plain name and a minute-form name; two runs land on `_01` then `_02`; existing logs byte-identical; sort order of all forms).
- tests/acceptance/test_control.py: `StatusTest.test_last_drive_reads_seconds_and_suffixed_names_newest_by_name` (3 rows: minute then seconds, seconds then minute, suffix after plain).
- tests/acceptance/test_drive_cost.py: `test_seconds_and_suffixed_names_are_counted_and_malformed_ones_ignored`.
- CHANGELOG.md: Unreleased entry.
- docs/guide.md `reports/drive-<time>.md` checked, still true; no other doc states the format (grep of docs, README, agents, commands, pipelines).

## Tests
- Ran test_control (38 ok), test_drive_cost (26 ok), test_drive_loop (41 ok, 104 s) as single files. No acceptance harness change, so these are the specs I touched, not the whole suite. `commands.unit` (bot tests) not run: nothing under bot/ changed.
- Pre-existing tests edited: none (only additions).
- Pinned outputs: none.

## Bug regression
Base 7bfd708, scratch regress-ENG-161, test file copied in, `python3 -m unittest test_drive_loop.DriveLoopTest.test_log_names_are_exclusive_and_sorted_under_a_frozen_clock`: fails on the name list `['drive-20261127-1436.md', 'drive-20261127-1436.md'] != ['drive-20261118-090000_01.md', 'drive-20261118-090000_02.md']` (base ignores the seconds format, so it names by minute and appends). Scratch removed.

## Mutation checks
Ran in scratch `mutate-ENG-161` (branch tip fa4aad5, before the final row-deleting commit). No provisioning needed (no deps). tree-record.sh on the task checkout before and after: identical (empty listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f). Each break reset with `git checkout --` and `git diff --exit-code` clean.
- drive-loop.sh `set -C` -> `>>` append (the base's behavior): frozen-clock test fails on "existing log byte-identical" (header appended to "other session").
- drive-loop.sh `%S` dropped (minute name): fails on the made-names list.
- drive-loop.sh suffix separator `_` -> `-` (rejected alternative): fails on the made-names list.
- drive-loop.sh `%02d` -> `%d` (unpadded counter): fails on the made-names list.
- control.py seconds rejected: fails rows "minute then seconds" and "seconds then minute".
- control.py suffix rejected: fails row "suffix follows its plain name".
- control.py newest by mtime instead of name (rejected alternative): fails rows "minute then seconds" and "seconds then minute".
- control.py reversed order key: fails both minute/seconds rows.
- drive-cost.py seconds rejected (passes 1 vs 4), suffix rejected (2 vs 4), suffix accepted on minute form (5 vs 4), `_\d+` (6 vs 4): each fails the count assertion.
- Rows "two-digit counter order" and "next minute wins over a suffix" in the control test had no break that failed them alone; deleted (commit f57e9dd). The `sorted` list assertion in the drive-loop test checks literal names against the writer's padding, covered by the unpadded-counter break.
- The control test was not rerun under every break after deleting the two rows; it passes (38 ok) at the tip.

## Build/lint
No codegen/build. Lint command pieces run: `bash -n scripts/*.sh`, `py_compile scripts/*.py tests/acceptance/*.py`, `shellcheck -S warning scripts/*.sh`: clean.

## Invariants
Rules agree across agents: manage.md Run log and drive-loop.sh use one name rule and fallback. Merging gated, plugin paths: untouched.

## Notes
- Doc claims: manage.md "sorts after the plain name and before the next second's" is true by `.` < `_` < digits-of-next-second (frozen-clock test pins the order). drive-loop.sh comment says the same; CHANGELOG states `_01` to `_99` and exit 1 beyond (drive-loop.sh `suffix > 99`).
- The run-log create command in manage.md is prompt prose; no test.
- A crash between log creation and the header leaves an empty log; control.py shows it as running or interrupted.
- Unverified assumptions added: none. Out-of-scope findings: none.

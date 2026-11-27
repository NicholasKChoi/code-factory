# ENG-161: Name run and drive logs with seconds and create them exclusively

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (drive-loop.sh log creation, control.py and drive-cost.py name patterns, manage.md Run log paragraph; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #219

## Context

A run log (`commands/manage.md` Run log) and a drive log (`scripts/drive-loop.sh`, variable `log`) are named at minute resolution, so two sessions that start in the same minute (a loop restarted after a failed pass, a `/clear` plus restart) pick the same file and interleave their lines under one header. Nothing detects it: the name is built with `date +%Y%m%d-%H%M` and then appended to with `>>`, and no test starts two sessions inside one minute.

The name is also parsed: `scripts/control.py` (`DRIVE_LOG`, used by `last_drive_lines`) and `scripts/drive-cost.py` (`LOG_NAME`, used by `read_logs`) accept only a four-digit time, so a log named with seconds would be invisible to `Last drive:` and to the cost window. Readers of `run-*.md` use globs and name order (`scripts/merge.sh`, `scripts/stale-body.sh`, `scripts/checks-evidence.sh`, `commands/manage.md`, `agents/retro.md`); a seconds-resolution name sorts after a minute-resolution name of the same minute and before the next minute's, so name order stays chronological across both forms.

Docs: `docs/guide.md` drive loop section (the `reports/drive-<time>.md` sentence), `commands/manage.md` Run log

## Scope

- `scripts/drive-loop.sh`: name the log with seconds (`%Y%m%d-%H%M%S`) and create it exclusively (no-clobber create, not a check followed by `>>`). When the name already exists, pick a distinct name instead of appending to the other session's log. The fallback must terminate under a frozen clock, so it is a counter suffix on the same second's name, not a retry on the next second; the suffix form is the implementer's, but a suffixed name sorts after the unsuffixed name of its second and in counter order (compare `-` and `_` against `.` in the sort), and before every later second's name. The loop never writes into a log it did not create. Update the header comment that says `drive-<time>.md` only if it becomes untrue.
- `commands/manage.md` Run log: the name uses seconds and the creating command is exclusive (`set -C` style no-clobber redirect), with the same counter-suffix fallback and the same sort rule. The resume rule (`ls -t reports/run-*.md | head -1`) is unchanged.
- `scripts/control.py` `DRIVE_LOG` and `last_drive_lines`: accept the minute-resolution, seconds-resolution, and counter-suffixed names, newest by name, and still print the log's date and `HH:MM` as today.
- `scripts/drive-cost.py` `LOG_NAME` (and the Window header text that states the minute-resolution name format): accept all three forms; other names stay ignored.
- Docs and comments that name the format: `docs/guide.md` (`reports/drive-<time>.md` is still true, check only); `scripts/drive-cost.py` header.
- Tests: every test that builds or pins a drive or run log name or the name pattern is examples: `tests/acceptance/test_control.py` (`write_log`, newest-by-name test), `tests/acceptance/test_drive_cost.py` (`p.log`, ignored-name list), `tests/acceptance/test_drive_loop.py` (log listing). Existing minute-resolution fixtures keep their assertions (old logs on disk must still read); new cases add the seconds form and a mixed pair.
- Searched and unaffected: `scripts/merge.sh`, `scripts/stale-body.sh`, `scripts/checks-evidence.sh`, `agents/retro.md`, `scripts/next.sh` (glob `run-*.md` / `drive-*` and name order only; `tests/acceptance/test_next.py` uses a drive name only as an ignored file).

**Out of scope:** renaming existing logs, changing the in-log `HH:MM` line prefixes, other report file names.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) With the clock fixed (a `date` shim earlier on `PATH` returning a constant time), a drive loop started after its seconds-resolution log name already exists, and again after the first fallback name exists too, writes to a new file each time and leaves the existing logs byte-identical; the test pre-creates the names and fails at the base, where the start appends to the existing log. The fallback terminates under the frozen clock.
- [ ] (respec 1) Every name the loop produces, fallback included, is matched by the `control.py` and `drive-cost.py` patterns and sorts after the earlier names of its second and before any later second's name; a test has both readers find a fallback-named log (newest by name for `Last drive:`, counted by the cost window) and fails when either pattern rejects the suffix or the suffix sorts before the unsuffixed name.
- [ ] A drive log named with seconds is found by `control.py`'s `Last drive:` line (date and `HH:MM` shown) and counted by `drive-cost.py`'s date window; a test fails when either pattern still requires a four-digit time.
- [ ] With a minute-resolution log and a seconds-resolution log in the same directory, `Last drive:` picks the chronologically newest by name, including a seconds-form log in the same minute as an older minute-form one; a test covers both orders of creation.
- [ ] Existing minute-resolution log names still read in both scripts, and names that are not drive logs (`drive-notes.md`, `.bak`, a prefixed name) are still ignored.
- [ ] The Run log paragraph of `commands/manage.md` names the seconds format and an exclusive create; no other statement of the run or drive log name format in `agents/`, `commands/`, `pipelines/`, `docs/`, or `README.md` contradicts it.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-27

- Underspecified: fallback names were not required to match the reader patterns or sort chronologically, and the same-name test needed a clock stub and a fallback that ends under a frozen clock.
- Changed: fallback is a counter suffix on the same second's name; readers accept it; two criteria added or rewritten (clock shim, reader and sort rule).
- Still stands: the seconds-resolution naming, no-clobber creation, and the reader scope.

## Rework 1 - 2026-11-27 (review)

Findings (reports/ENG-161-review-6.md; reviewed tip f57e9dd; production change approved, all findings are in tests):

1. `tests/acceptance/test_drive_loop.py:306-310`: the byte-identical check skips the file the loop just wrote to, so it can never fail for the bug (append to an existing log).
2. `tests/acceptance/test_drive_loop.py:304` and `:313`: `assertEqual(code, 0)` and the `lines[0].startswith("# drive loop: ")` header check have no recorded failing break.
3. `tests/acceptance/test_drive_cost.py:406-407`: the counted `"20261116-0000"` and ignored `"20261116-00000"` entries have no recorded failing break.

Required fixes:

- [x] Replace the check at test_drive_loop.py:305-312 so it compares every file that existed before the run (including the one the loop chose) to its prior text, then records the new file's content. Precondition: `drive-20261118-090000.md` holds `other session\n` before run 1. Re-run the `>>` break (drive-loop.sh `: > "$log"` -> `: >> "$log"`) and record which assertion fails.
- [x] For `assertEqual(code, 0)` record a failing break (e.g. replace the `until` body at drive-loop.sh:148-153 with `exit 1`) or delete it. For the `lines[0]` header assertion, record a failing break or delete it.
- [x] For test_drive_cost.py:406-407 record a failing break for each entry (minute form dropped: `-\d{4}(?:\d\d(?:_\d\d)?)?` -> `-\d{6}(?:_\d\d)?`; loose width: -> `-\d{4,6}(?:_\d\d)?`) or delete the entry.
- [x] Correct the mutation record: the newest-by-mtime break fails control test row 2, not row 1.

## Rework 2 - 2026-11-27 (review)

Findings (reports/ENG-161-review-8.md; reviewed tip 4cfaf04; all of Rework 1 landed, production unchanged):

1. `tests/acceptance/test_drive_loop.py:313-315`: the `sorted([...])` assertion runs after line 312 pins `made` to constants, so no code change can fail it.

Required fixes:

- [x] Move lines 313-315 above line 312 and record the break at drive-loop.sh:153 (`drive-%s_%02d.md` -> `drive-%s-%02d.md`) that fails the moved assertion, or delete lines 313-315.

# ENG-325 acceptance-test report

- Branch: `eng-325-parse-reset-date-d-forms` (not pushed, not merged, no PR)
- Tip: `938a4731408242cbe777433726269451d97a269b` (one test-only commit on `de08ebf`)
- Base: `origin/main` (`d85820c`)
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-325-parse-reset-date-d-forms`
- Spec file: `tests/acceptance/test_drive_loop_port.py`

The harness ran. No failures.

## Tests written

The implementer's rows and tests already cover the new forms, the zone set, the fallbacks, the roll-over and the local-time rule. The gap was criterion 6: the form table was rewritten, and several forms the base already parsed had no row. I added 7 rows to `reset_rows`; each compares the Python loop's wait with the archived shell loop's and checks it is not the hour fallback.

| row | line | pins (criterion 6, Scope 3: forms already read keep their results) | result |
|---|---|---|---|
| `24-hour time` | 231 | `HH:MM` without am/pm | pass |
| `month-day after the time` | 232 | `8am Dec 31` | pass |
| `month-day alone` | 233 | `Jan 2` | pass |
| `full month name` | 234 | `December 31 8am` | pass |
| `dotted meridian` | 235 | `8a.m.` | pass |
| `month-day with a year` | 237 | `Jan 5 2027 8am` | pass |
| `month-day with a year after a comma` | 238 | `Jan 5, 2027 8am` | pass |

## Runs

No `commands.acceptanceSetup` or `commands.shellSetup` is set. All runs were on 2026-12-31 from about 05:01 UTC, on the content committed as the tip.

- `test_drive_loop_port.py` (includes the implementer's new tests and the 7 rows): 28 tests, OK.
- `test_drive_loop.py`: 83 tests, OK.
- `test_drive_loop_model.py`: 149 tests, OK.
- `commands.lint`: passed (`shellcheck not found; skipped`; no shell file changed), including `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK) and `migration-check.py`.
- Not run: the full acceptance suite, and the other test files that only drive `drive-loop.py` for unrelated features (for example `test_control.py`, `test_managers.py`); the diff does not touch those paths.

## Skipped tests

None. No run reported a skip.

## Observations (not failures)

- Criterion 5 says a past weekday or relative-word time rolls forward with a positive wait. It holds for weekday and `today` (tested). A `yesterday <time>` whose time today has already passed is still past after the one-day roll, and the loop sleeps 0 and redoes the pass. This follows Scope 4 (`limit_reset` unchanged); the implementer and reviewer both recorded it.
- The added rows run on the last day of the year, so `month-day alone` (`Jan 2`) resolves to a past date in the current year and waits 0 in this run, matching the shell loop's negative wait.

## Mutation checks

One break per run in the `mutate-ENG-325` scratch at `938a4731408242cbe777433726269451d97a269b`, running `test_reset_text_waits`. Every break was in `scripts/drive-loop.py`, and after each the file was reset and `git diff --exit-code` returned 0. Failing lines are in the test file: 287 is "a parsed reset is not the hour fallback", 297 is the parity with the shell loop's wait.

| row | break (alternative substituted) | failed |
|---|---|---|
| `24-hour time` | `scripts/drive-loop.py:493`: am/pm required | that row only, line 287 |
| `month-day after the time` | `scripts/drive-loop.py:502`: month name only before the time | that row only, line 287 |
| `month-day alone` | `scripts/drive-loop.py:505`: bare `_DATE` form removed | that row only, line 287 |
| `full month name` | `scripts/drive-loop.py:482`: only `dec` read, not `december` | that row only, line 287 |
| `dotted meridian` | `scripts/drive-loop.py:493`: only undotted `am`/`pm` | that row only, line 287 |
| `month-day with a year` | `scripts/drive-loop.py:529`: year ignored after a month name | that row and the comma row, line 297 |
| `month-day with a year after a comma` | `scripts/drive-loop.py:489`: no comma allowed before the year | that row only, line 287 |

No provisioning was needed in the scratch (stdlib only, no codegen).

Tree record of the task checkout before the scratch was created: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.

The scratch was removed (`removed .../worktrees/mutate-ENG-325`). Tree record afterwards: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.

## Criteria not expressible in this harness

- Criterion 7 (comment wording above `MONTHS`) is a review check.
- Criterion 9 (no invariant regressions) has no single test; review recorded it.

## Commands that failed or needed a workaround

- `commands.lint` passed inline as a double-quoted argument to `run-command.py`: the outer shell expanded `$f`, and it exited 1 with `bash: : No such file or directory`. I ran the same command from a script file, `/tmp/claude-0/s/199709481878/scratchpad/acceptance-test-ENG-325/lint.sh`, and it passed.
- The mutation runs exited non-zero inside the helper, as intended.
- No command was denied or blocked.

## Verdict

verdict: PASS
tip: 938a4731408242cbe777433726269451d97a269b

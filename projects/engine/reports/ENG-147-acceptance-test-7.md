# ENG-147 acceptance-test 7

Verdict: PASS. No new tests written; the specs in the diff already cover every criterion. No commit; tip stays 6d8a38d2bba2c3788d289bff5921b99bc8d4c754.

## Coverage of the diff's specs (judged, not duplicated)
- tests/acceptance/test_question_bot_pid.py: slow `tr` shim keeps the bot reported (criterion 1); non-numeric, empty, not-live, live-not-bot rows and missing pid file report "another session" (criterion 2).
- tests/acceptance/test_state_version.py: marker on line 1 and 5 required, line 6 and `required: no` optional; slow `head` shim (criterion 3).
- tests/acceptance/test_upgrade_plan.py: slow `head` shim keeps `stop <file>` (criterion 4).

## Run
Harness: `python3 -m unittest discover -s tests/acceptance` (no acceptanceSetup configured) in the task checkout via run.sh: 676 tests, OK (342 s).

## Mutation checks
Run in scratch `mutate-eng147` (created with checkout.sh scratch, no provisioning commands needed: the harness is stdlib python). Each break was applied, the single test run, then `git checkout -- <file>` and `git diff --exit-code` clean.

| # | Break | Item | Failing assertion |
|---|-------|------|-------------------|
| M1 | question-bot.sh:44 restore `tr '\0' ' ' < cmdline \| grep -q` (rejected alternative: the pipe) | slow tr test | status says "started from another session" != "running (pid N)" |
| M2 | question-bot.sh:44 drop numeric check | row non-numeric | 'running (pid self)' reported |
| M3 | :44 any readable cmdline counts instead of matching bot/run.py | row live, not the bot | pid reported |
| M4 | :43 missing pidfile falls back to `pgrep -f bot/run.py` | missing pid file test | pid reported |
| M5 | :43 empty pidfile falls back to pgrep | row empty | pid reported |
| M6 | :44 numeric check only, no cmdline check | rows not live and live-not-bot | both fail |
| M7 | state-version.sh:20 restore `head -5 \| grep -q` | slow head test | 001 reported optional |
| M8 | state-version.sh:20 `head -4` | fifth-line row | 002 optional |
| M9 | state-version.sh:20 `head -6` | sixth-line row | 003 required |
| M10 | state-version.sh:20 match `required:` any value | `required: no` row | 004 required |
| M11 | state-version.sh:19 never required | line-1 row | 001 optional |
| M12 | upgrade-plan.sh:63 restore `head -5 \| grep -q` | slow head stop test | no `stop` line |

Task checkout before and after: status listing empty, `git diff --binary HEAD` hash e69de29b both times (match). Scratch removed.

## Failures
None. Lint not run: no files written by me.

## Not expressible
None.

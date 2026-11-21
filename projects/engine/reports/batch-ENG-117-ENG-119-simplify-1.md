# Simplify report: batch ENG-117 to ENG-119

Style sources read: CLAUDE.md, references/common.md, LESSONS.md (no entry changed by the trims).
Unit checks run (ENG-117): `bash -n`, `shellcheck -S warning scripts/lock.sh`,
`python3 -m unittest test_lock` (29 tests, OK). No browser or end-to-end tests.

## ENG-117 (eng-117-lock-sh-wait, high)

/simplify ran with four review angles (reuse, simplification, efficiency, altitude). Applied:
- `test_other_calls_run_while_waiting` calls `self.lock(ALICE, *args)` instead of rebuilding the subprocess call.
- Removed four `wait` argument-error rows from `LockExitCodeTest` (duplicated by `test_argument_errors_print_the_wait_usage`); kept "wait without owner".
- `test_final_attempt_at_the_deadline_acquires` timeout 3 to 2 (about 1 s faster).
- `commands/manage.md`: dropped the Load state sentence repeating the wait-offer exception (the lock is taken before `questionBoard` is read; the exception stays in Manager lock and Question board).

Skipped (reported, not applied): folding wait into `acquire --wait` and dropping `CODE_FACTORY_LOCK_POLL` / `EPOCHREALTIME` (changes the script contract the ticket specifies); merging the six wait tests into one table and replacing the `Waiter` thread (larger test rewrite); promoting a spawn/popen/write_exec helper into fixture.py (outside the diff); folding the manage.md wait outcome bullet into the ACQUIRED/HELD bullets, the hard-coded 300/360000 ms prose, the owner-questions rewording, and a shorter CHANGELOG entry (prose rewording, left to the author).

simplify-proof: eng-117-lock-sh-wait commit 70da424e8046b892427b8605a3b2f30af6bcb77c

## ENG-119 (eng-119-respec-route-docs-item-pointer, standard, prose only)

/simplify ran; the diff is ten prose lines. Applied: dropped the clause saying a lint format-fix resend files nothing again, since `pipelines/standalone.md` `## ticket` already applies the match rule that files nothing for a matching open item. The CHANGELOG entry stays accurate. No tests apply.

simplify-proof: eng-119-respec-route-docs-item-pointer commit a4bebf14b1c9d3ac310c298a8398928d10c52f7d

## ENG-118 (eng-118-request-loop-test-teardown-race, low)

Skipped trim, as instructed. No /simplify run, no commit.

Nothing pushed.

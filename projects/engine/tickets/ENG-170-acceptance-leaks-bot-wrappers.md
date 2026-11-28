# ENG-170: Acceptance question-bot tests stop the bot they start and fail when it survives

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 25 (`tests/acceptance/test_question_bot_stale.py` `BotCase` teardown; the pid tests' setup; test code only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "An acceptance test leaks question-bot wrappers" (owner via session, 2026-11-28)

## Context

Running `tests/acceptance` leaves `bash -c flock -n 7 ... bot/run.py` wrapper loops alive after their `/tmp/cf-acceptance-*` dir is deleted; each restarts its fake bot every 10 s forever. Cause: `BotCase.stop` in `tests/acceptance/test_question_bot_stale.py` calls `question-bot.sh stop`, and `stop()` in `scripts/question-bot.sh` signals the wrapper only through the pid file (`bot_pid` requires the recorded pid to be a live process naming `bot/run.py`). Two tests in `tests/acceptance/test_question_bot_pid.py` (`test_a_recorded_pid_that_is_not_the_bot_is_not_reported` overwrites the pid file; `test_a_missing_pid_file_is_not_reported` deletes it) leave the wrapper unreachable, so the cleanup's `stop` signals nothing and returns 1, which `BotCase.stop` ignores. That is two leaked wrappers per run. Reproduced read-only at base `0a46eb2`: running that file alone left exactly two wrappers (each with a `sleep 300` child), no other `test_question_bot_*.py` file leaked one. No existing test or gate caught it because the cleanup never checks that `stop` succeeded.

The production `stop` is correct for its job (a start from another session cannot be signalled); only the test teardown is wrong.

Docs: none, `Document the acceptance harness teardown rule`

## Scope

- `tests/acceptance/test_question_bot_stale.py` `BotCase`: record the wrapper pid from the pid file when `start()` succeeds, before any test can alter the file. Teardown (`stop`) runs `question-bot.sh stop`, then kills each recorded pid's whole process group (the wrapper's TERM trap is deferred while its child runs, so a signal to the wrapper alone does not end it), then asserts that the bot lock is free, so a surviving bot fails the test loudly instead of leaking. The killed group must tolerate an already-gone process.
- Subclasses `ServiceCase` (`test_question_bot_service.py`), `OnlyCase` (`test_question_bot_only.py`), and the other `BotCase` users inherit the teardown; check that their own cleanups (for example the `os.killpg` cleanup in `test_question_bot_only.py` for a `run` service) do not conflict with the new one (a double kill of a gone group must not error).
- `tests/acceptance/test_question_bot_pid.py` needs no logic change if `BotCase` records the pid itself; edit it only if the recording point cannot cover its `setUp`.

**Out of scope:** changing `scripts/question-bot.sh` `stop` or `bot_pid`; a pid-file-independent stop in production; cleaning up wrappers already leaked on the owner's machine.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After running every `tests/acceptance/test_question_bot_*.py` file, no process whose command line names a `/tmp/cf-acceptance-*` path survives, including `test_question_bot_pid.py`, which at the base leaves two wrappers.
- [ ] A test whose body overwrites or deletes the bot's pid file, or kills nothing itself, still ends with the bot stopped: the case the base missed. At the base, teardown for `test_a_recorded_pid_that_is_not_the_bot_is_not_reported` and `test_a_missing_pid_file_is_not_reported` fails the new lock-free assertion; with the fix both pass.
- [ ] Teardown fails the test when the bot lock is still held after the kill (a mutation that skips the group kill makes the two tests above fail, not pass).
- [ ] Teardown kills the process group, not only the wrapper pid (a mutation that signals only the wrapper pid fails the lock-free assertion while the bot's child runs).
- [ ] Tests that already stop their bot cleanly, or never start one, behave as before: pre-existing assertions in `tests/acceptance/test_question_bot_*.py` keep their expected values and `commands.acceptance` and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

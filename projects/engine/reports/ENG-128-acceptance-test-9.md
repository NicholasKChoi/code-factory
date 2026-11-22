# ENG-128 acceptance-test 9

Verdict: PASS. Tip 3559149 (on fba43cc). Harness ran: full `commands.acceptance` at fba43cc, 571 tests, OK (before my file); the three service files, 13 tests, OK after adding mine.

## Coverage judged
The implementer's `test_question_bot_service.py` and `test_question_bot_mode_migration.py` already cover the exit 4, forget, disabled, enabled, running-before-probe, `--respect-manual`, usage, and migration criteria. I did not duplicate them.

## Tests written
`tests/acceptance/test_question_bot_service_edges.py`, three tests:
- `test_disabled_unit_with_stale_bot_running_exits_1_and_leaves_it`: probe ok, unit disabled, stale bot running: exit 1, no `normal-shell:`, bot and signature untouched, no restart call.
- `test_inside_the_unit_start_ignores_an_unreachable_manager`: `INVOCATION_ID` set, unit present, probe failing: starts own copy, exit 0, systemctl never called.
- `test_no_unit_file_starts_own_copy_though_the_manager_is_unreachable`: no unit file, probe failing: own copy, exit 0.

All pass.

## Mutation checks
Ran in scratch `mutate-ENG-128` (no provisioning needed; stdlib only), reset with `git checkout --` and `git diff --exit-code` after each, scratch removed. Task checkout before and after: status `?? tests/acceptance/test_question_bot_service_edges.py` only, tracked-diff hash e69de29b... both times (match). All breaks in `scripts/question-bot.sh`:
- exit 1 -> exit 4 (the `running` + unit-file branch): `4 != 1`.
- same branch prints `normal-shell:` on stdout: `'normal-shell:' unexpectedly found`.
- `stop` before that exit 1: `bot_running` assertion fails.
- clobber the signature file before that exit 1: pid/signature tuple differs.
- `systemctl --user restart` before that exit 1: restart-call assertion fails.
- drop the `INVOCATION_ID` guard: `4 != 0` in the inside-unit test.
- call `show-environment` before the guard: `stub_calls == []` fails.
- drop the `-f $unit_file` guard: `4 != 0` in the no-unit-file test (and in the stale test).
- `stop` after the "started" echo: `bot_running` assertion fails in the two own-copy tests.
- "started" wording changed: the `startswith("started (pid")` assertions fail.
Stated choice (disabled is not unreachable) was mutated to the rejected alternative: a disabled unit treated as unreachable (exit 4), via the first break in the stale+disabled case. I did not mutation-check the implementer's tests.

## Failures
None.

## Not expressed
`systemctl` absent from `PATH` (the `command -v systemctl` half of the probe): the fixture's `PATH` cannot drop systemctl without dropping the tools the script needs.

## Out of scope
The message at `scripts/question-bot.sh` (disabled unit with a bot running) says the session "cannot reach" systemd, which is now inaccurate: the manager is reachable and the unit is disabled. The ticket keeps that behavior.

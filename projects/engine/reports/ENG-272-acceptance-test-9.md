# ENG-272 acceptance-test 9

Tip: 449a2a33cbc62b236889d485d0de53867c9d6f2d (task checkout `worktrees/eng-272-port-state-version`). No commit made.

## Tests written

None. The spec files the diff already adds or edits cover every criterion that can be observed through the script boundary:

- `tests/acceptance/test_state_version.py`
  - Output and exit codes (missing REPO.md, current, ahead, behind).
  - Target taken from the highest number.
  - Kind rules: substring match, five-line window, `.py` migrations, invalid UTF-8.
  - `stateVersion` parsing.
  - Symlink, dangling-symlink and prefix rules.
  - No-argument exit.
  - Empty-argument `/REPO.md` check.
  - `state-version.sh` deleted.
- `tests/acceptance/test_state_version_model.py`: model rows on the `sh` and `py` impls.
- `tests/acceptance/test_upgrade_plan.py`: `upgrade-plan.sh` runs `state-version.py`, including the exit-7 failure naming the script.
- The migration tests that call the script, switched to the `.py`.

I added no test, row, case or assertion, so I had no unit to mutation-check. I did no mutation runs and created no `mutate-<id>` scratch.

## Run

One `run.sh` call in the task checkout (`commands.acceptanceSetup` is empty):

- Modules: `test_state_version`, `test_state_version_model`, `test_upgrade_plan`, `test_python_allow_rules_migration`, `test_upgrade_auto_migration`, `test_task_clones_migration`, `test_board_followup_migration`, `test_board_links_migration`, `test_board_retro_migration`, `test_pass_driver_migration`, `test_required_checks_migration`.
- Result: 125 tests, all OK, 0 skipped. Time 32s.
- The harness ran. An earlier invocation from the repo root hit an import error (wrong cwd) and ran nothing. I reran it from `tests/acceptance`.

## Skipped tests

None.

## Failures

None.

## Criteria not expressible in this harness

- The prompt call-line and prose criteria are review's, not a boundary test.
- The full suite, `test_load_budget.py`, `test_allow_coverage.py` and lint are outside this gate's scope.

## Verdict
verdict: PASS
tip: 449a2a33cbc62b236889d485d0de53867c9d6f2d

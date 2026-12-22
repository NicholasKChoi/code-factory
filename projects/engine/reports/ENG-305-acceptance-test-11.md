# ENG-305 acceptance-test report

Checkout: worktrees/eng-305-port-question-bot, tip 9b389c83ace1a3f70a46b667a89561cf89ad832f. Clean tree before and after.

## Tests written

None. The diff already adds the acceptance specs for every criterion, so I added no duplicates:

- `tests/acceptance/test_question_bot_model.py` with `models/question-bot.json` covers criteria 1 and 2 (model on both impls).
- `tests/acceptance/test_question_bot_unit.py` covers the four systemd rows and the every-start-path rewrite. It also covers the exits-before-rewrite, symlink-path, PATH-kept and failed-reload-restore criteria.
- `tests/acceptance/test_question_bot_wrapper.py` covers the wrapper loop and lock inheritance across `exec`. It also covers the group stop, the shell-started-bot mix, messages naming the `.py`, and launch errors.

I judged the claimed coverage against the criteria and found no uncovered criterion. No commit was made.

## Run

The harness ran (`commands.acceptance`, no `acceptanceSetup` set), through `run.sh`, in the task checkout:

- `discover -p 'test_question_bot*.py'`: 294 tests, OK, 473 s.
- `test_allow_coverage.py`: 20 tests, OK.
- `test_control.py`: 38 tests, OK.
- `test_plugin_callers.py`: 3 tests, OK.

Skipped tests: none reported (every run ended `OK` with no skip count).

## Mutation checks

None required: I added no test, row, or assertion. No scratch was created, so there is no `tree-record.py` pair to report. The task checkout was only read and run, and `git status` is clean.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 9b389c83ace1a3f70a46b667a89561cf89ad832f

# ENG-200 acceptance-test 9

Task checkout: `$FACTORY_DIR/worktrees/eng-200-lint-bad-path-argument`, tip 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e (unchanged; I committed nothing).

## Tests written

None. The diff already adds `tests/acceptance/test_ticket_lint_args.py`, and it covers every observable criterion through the CLI boundary:

- Missing ticket path: `test_missing_ticket_path`.
- Missing `--graph`, `--invariants`, and `--repo-md` file: `test_missing_flag_file`.
- A flag with no value, including `--spec`: `test_flag_without_value`.
- One bad argument among several: `test_one_bad_argument_lints_nothing`.
- A non-UTF-8 ticket: `test_non_utf8_ticket`.
- A valid ticket, a directory, and a non-ticket file keep their exit codes and output: `test_valid_inputs_keep_their_results`.

I found no uncovered criterion or surface, so I added no test and have no new tests to mutation-check.

## Run

The harness ran. `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py'` ran 41 tests, all OK. That covers the new args spec and the existing ticket-lint specs, so the pre-existing assertions still pass.

I also checked by hand that the base `scripts/ticket-lint.py` ends in a `FileNotFoundError` traceback on a missing path. The task script prints `ticket-lint: /nonexistent: No such file or directory` and exits 2. A trailing `--graph` prints `ticket-lint: --graph needs a value` and exits 2.

## Mutation checks

No test was added and no row, case, or assertion was added or changed by me, so I ran no break and made no scratch. The task checkout stayed clean: `git status --short` was empty before and after. The implementer's mutation record for the pre-existing spec was verified by review 8.

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict
verdict: PASS
tip: 989f0f42dd2cfcfcd9ba4c0b89216bae5684a76e

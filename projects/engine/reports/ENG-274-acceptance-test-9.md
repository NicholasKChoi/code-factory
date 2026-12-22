# ENG-274 acceptance-test report

Tip tested: a9c25b609747b31fb0548924447a1386bc887e6e (branch eng-274-port-required-checks). The task checkout was clean.

## Tests written

None. The diff already adds specs that cover every criterion observable through the boundary, so I wrote no duplicates:

- `tests/acceptance/test_required_checks_model.py` with `models/required-checks.json`: exits 0, 2 and 5, the `sh` and `py` impls, the trailing-slash path rows, and the check that `scripts/required-checks.sh` is gone.
- `tests/acceptance/test_required_checks.py`: every `requiredChecks` form and the usage cases, run against the `.py`.
- `test_ci_wait.py` and `test_checks_evidence.py`, class `RequiredChecksCallTest`: the stub `required-checks.py` is called with the factory dir as its only argument, the name it prints is acted on, and exit 5 makes no `gh` call. Review 8 verified the stub-calls assertion that a revert of the call line to `bash .../required-checks.sh` would fail.

## Run

I ran these in one `run.sh` command from `tests/acceptance`. `commands.acceptanceSetup` is empty, so there was no setup to run first.
Modules: test_required_checks, test_required_checks_model, test_ci_wait, test_checks_evidence, test_open_pr, test_run_pass.
Result: 196 tests, OK, 0 failures. The harness ran. The only warnings were ResourceWarnings for unclosed files in existing test helpers.

## Skipped tests

None.

## Mutation checks

None required: I added or changed no test, row, case or assertion, so no scratch checkout was made and there are no tree-record outputs to compare. Reports 5 and 7 (implementer) record the mutation checks of the existing tests, and review 8 checked them.

## Failures

None.

## Criteria not expressible in this harness

The header-comment criterion (`ci-wait.sh`, `checks-evidence.sh`, and the `run-pass.py` docstring name the `.py`) has no test by design. Review reads it.

## Verdict

verdict: PASS
tip: a9c25b609747b31fb0548924447a1386bc887e6e

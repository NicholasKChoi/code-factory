# ENG-181 acceptance-test

Branch eng-181-requirechecks-unrun-workflow. Tip before my work 44e01f4; tests committed at 534ed38228cdea411540c3a8d1f103e9a8e00a0c.

## Tests written

The implementer's specs already cover most criteria: `test_ci_wait.py`, `test_required_checks.py`, `test_required_checks_migration.py`, the required-checks cases in `test_checks_evidence.py`, and the `--factory` and config-exit case in `test_run_pass.py`. I added `tests/acceptance/test_required_checks_end_to_end.py` for what they leave uncovered.

- `test_outcome_by_required_check_state`: with `requiredChecks: [ci]`, `checks-evidence.sh` has three rows.
  - A required check that passes, matched by workflow, prints `qualified at` and exits 0.
  - A failing required check exits 1 and prints `not qualified`.
  - A pending required check exits 124 and the line names `ci`.
- `test_bound_ends_a_hung_watch_naming_the_required_check`: a `gh pr checks --watch` that never returns is ended at the bound with exit 124. The `ci-wait.sh` stderr and the `checks-evidence.sh` line both name `ci`.

## Results

- Both new tests pass, and the harness ran.
- The existing spec files pass: `test_ci_wait`, `test_checks_evidence`, `test_required_checks*`, `test_pass_driver_migration`, `test_task_clones_migration`, `test_allow*`, and the `ci_wait` case in `test_run_pass`.
- The full `commands.acceptance` run exceeded my 590 s foreground limit and was terminated. The run-pass suite is the long one, so I ran the touched files individually, as above.
- Lint: `bash -n` on all scripts and migrations, and `py_compile` on `tests/acceptance`, passed. `shellcheck` was not run, and I changed no script.

## Mutation checks

All breaks ran in the `mutate-ENG-181` scratch, created with `checkout.sh scratch`. No dependency install was needed (no package manager) and `acceptanceSetup` is empty. Each break was reset with `git checkout -- <file>` and `git diff --exit-code`, and the scratch was then removed.

| Break | Item | Failed assertion |
|---|---|---|
| `checks-evidence.sh`: drop `--factory` from the `ci-wait.sh` call | the passing row and the hung-watch test | `2 != 0` and `2 != 124` |
| `ci-wait.sh`: treat `pending` as satisfied (`any(b != "pass" ...)` replaced with `False`) | the pending row | `0 != 124` |
| `ci-wait.sh`: drop `"fail"` from the failing buckets | the fail row | `124 != 1` |
| `ci-wait.sh`: match `name` only, the rejected alternative to name-or-workflow | the workflow-match row | `124 != 0` |
| `ci-wait.sh`: ignore the required names (the base's behavior) | the hung-watch test and the fail row | `'required checks absent or pending: ci' not found`, and `0 != 1` |
| `ci-wait.sh`: remove `timeout` from `bounded_gh` | the hung-watch test | elapsed `30.07 not less than 10` |
| `checks-evidence.sh`: never name missing checks in the line | the pending row | line says "checks still pending", not the expected text |

`tree-record.sh` on the task checkout: the content hash before the mutation scratch and after it matched. The hash was 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f, and the status listing was empty both times. I took the record after committing the new test.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 534ed38228cdea411540c3a8d1f103e9a8e00a0c

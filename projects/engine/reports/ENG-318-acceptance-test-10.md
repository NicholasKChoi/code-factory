# ENG-318 acceptance-test 10

Branch `eng-318-refresh-milestone-prs-behind-base`, tip `db09b31716a7e95395e673a9a0f27d9b049dad86`. Delta run since `58e57828`.

## Tests written

None; no commit made, tip unchanged. The only change since the last pass is the `refresh.py` graph row in `tests/acceptance/test_plugin_callers.py`. It now stubs `graph.py list pr status dependsOn` output with the status and dependsOn columns. The implementer's `test_merge.py` cases cover the ENG-318 criteria and were passed at 58e57828.

## Run

`test_plugin_callers.py`: 3 tests, OK. `test_merge.py`: 37 tests, OK. Both ran in the task checkout through `run-command.py`. `commands.acceptanceSetup` is empty. The harness ran. `py_compile` on the changed test file is clean, as is the rest of `commands.lint` that I ran.

## Skipped tests

None.

## Mutation checks

The checks ran in scratch `mutate-ENG-318` (`checkout.py scratch`). I ran no provisioning commands, since the repo has no install step. `tree-record.py` on the task checkout before and after gave the same output (empty status listing, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`).

- `scripts/refresh.py:48`, graph columns changed back to `"list", "pr", "milestone", "status"`. I ran it against the changed `refresh.py`/graph row in `test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh`. Both variants (both=False and both=True) failed on the call-list assertion (expected `status, dependsOn`, got `milestone, status`). I reset the file with `git checkout -- scripts/refresh.py`, and `git diff --exit-code` was clean.

## Criteria not expressible

The `merge.py` header prose criterion (review-checked).

## Verdict

verdict: PASS
tip: db09b31716a7e95395e673a9a0f27d9b049dad86

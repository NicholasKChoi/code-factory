# ENG-293 acceptance-test 14

Task checkout `worktrees/eng-293-port-discovery`, reviewed tip 3423149f. The only gap left was criterion 10 (review 11).

## Tests written (tests/acceptance/test_next.py, `NextTest`)
- `test_next_reads_due_from_a_root_holding_only_discovery_py`: criterion 10, due scanner. next.py runs from a copy of `scripts/` that has `discovery.py` and no `discovery.sh`. A due `standalone` scanner makes it pick `discover` (forced yes).
- `test_failing_due_in_a_discovery_py_root_is_not_due`: criterion 10, failing `due`. The same root has `code-repo.py` removed, so `due` exits non-zero. The scanner is not due, and the pick is `run` (forced yes).
- Both tests assert in setup that `discovery.py` is present and `discovery.sh` is absent.

## Results
- Harness ran: `python3 scripts/test-parallel.py` under `run.sh` passed 129/129 modules, including `test_discovery_model`, `test_drive_loop`, and `test_next`.
- Both new tests pass.
- `commands.lint` pieces run: `py_compile` of `test_next.py` and `test_allow_coverage.py` (OK).
- I did not run the full lint command (shellcheck, `test_load_budget.py`, `migration-check.py`).
- Commit: c4fdf15cfcc5642a3bdea584aa73bc411a694c74. It holds `test_next.py` only.

## Skipped tests
I did not list individual skips from the `test-parallel.py` output beyond its module pass line.

## Mutation checks
Run in scratch `mutate-293` (created with `checkout.sh scratch`, removed afterward). No dependency install was needed (stdlib only). I committed the test file in the scratch.
1. `scripts/next.py:312`: changed `state.due = out if code == 0 else None` to `state.due = out`. This is the "failing due is treated as due" alternative.
   - Run against `test_failing_due_in_a_discovery_py_root_is_not_due`.
   - It failed with `('discover','yes') != ('run','yes')`.
   - Scratch file reset with `git checkout`, and `git diff --exit-code` was clean.
2. `scripts/next.py:312`: replaced the `script_cmd("discovery", ...)` call with a hardcoded `bash <scripts dir>/discovery.sh due`. This is the rejected alternative of naming the `.sh` file.
   - Run against `test_next_reads_due_from_a_root_holding_only_discovery_py`.
   - It failed with `('run','yes') != ('discover','yes')`.
   - Scratch file reset, and the diff was clean.
- `tree-record.py` on the task checkout before and after: both printed ` M tests/acceptance/test_next.py` and hash `84a2541249306a6d28c7772e1b9dd17d07f4b4a6`. They match.

## Failures
None.

## Criteria not expressible
None.

## Verdict
verdict: PASS
tip: c4fdf15cfcc5642a3bdea584aa73bc411a694c74

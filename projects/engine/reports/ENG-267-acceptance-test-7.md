# ENG-267 acceptance-test, tip e2a4dc832a7f967c395330cfce457f6bb55033f1

## Tests written

None. The implementer's spec files already cover every criterion observable through the boundary, so I added no duplicates and made no commit:

- `test_allow.py`: archived-rule counterparts, bash rule only while the `.sh` exists, no `run.py` rule, symlink invocation path, merge and idempotence, `--print`, `--with-network`, wrong-typed values, unknown flag, invalid JSON, a repo dir that is not a git repo, and `locate` as `.py`, as `.sh`, and failing.
- `test_allow_model.py` with `models/allow.json`.
- `test_allow_coverage.py`.
- `test_state_clone_migration.py` (001 resolver).
- `test_task_clones_migration.py` (005 resolver).
- `test_drive_loop.py` `ProxyRefusedTest`.

## Run

- The harness ran: `scripts/test-parallel.sh` through `run.sh` in the task checkout. `commands.acceptanceSetup` is empty.
- The full suite passed at the tip: 100/100 modules (`test_allow_model` 5s, `test_drive_loop` 301s).
- A direct `-v` run of `test_allow`, `test_allow_model`, `test_allow_coverage`, `test_state_clone_migration`, and `test_task_clones_migration` ran 108 tests, all OK.
- Commit SHA: none made. The branch tip is unchanged.

## Skipped tests

None. The only "skip" matches in the `-v` output are test names about migration 005 skipping worktrees, and those tests passed.

## Mutation checks

None run. I added no test, row, or assertion, so no unit of mine is under check. The implementer's breaks and review 6's mutation-items check cover the existing tests. The scratch and `tree-record.sh` steps did not apply, and no scratch was created.

## Failures

None.

## Criteria not expressible in this harness

None.

## Verdict
verdict: PASS
tip: e2a4dc832a7f967c395330cfce457f6bb55033f1

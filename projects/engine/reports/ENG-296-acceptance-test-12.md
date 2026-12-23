# ENG-296 acceptance-test report

Branch `eng-296-port-migrate-state`, tip `ab88ff18a50b4189e3cd14b6a846df0fdc304429`, checkout clean.

## Tests written

None. The implementer's specs already cover every ticket criterion observable through the script boundary:

- `tests/acceptance/test_migrate_state_model.py` (model, 17 transitions on `sh` archive and `py`): not-a-worktree, origin and no-origin conversion, output lines, relative path, detached HEAD, no argument, admin dir left.
- `tests/acceptance/test_migrate_state.py` (13 tests): the five fail-closed git-call rows, fetch failure, exit 3 through the mount seam, negative mount rows, EBUSY in process, mount-table lookup, cleanup line, relative argument, second worktree survival, init-state line, migration 001 end to end, shipped-file checks.

Writing duplicates would break the rule against covering what existing specs cover.

## Run

Ran with `run.sh` in the task checkout (`commands.acceptanceSetup` is empty):

- Touched-component modules (`test_migrate_state`, `test_migrate_state_model`, `test_state_clone_migration`, `test_init_state`, `test_modelcheck`, `test_plugin`, `test_plugin_callers`): 98 tests, OK.
- Whole suite via `python3 scripts/test-parallel.py`: 130/130 modules passed.
- The harness ran.

## Skipped tests

None in the touched modules (the unittest output listed no skips).

## Mutation checks

I added no tests, rows, or assertions, and changed no existing ones, so there is no item to break. No `mutate-<id>` scratch was created. The implementer's own mutation record (`ENG-296-implementer-10.md`) covers the specs. The task checkout was not edited (`git status` clean, tip unchanged).

## Failures

None.

## Criteria not expressible in this harness

A real mount point and a real EBUSY cannot be made in the harness. The ticket covers them through the `CODE_FACTORY_MOUNTINFO` seam and an in-process patch.

## Verdict
verdict: PASS
tip: ab88ff18a50b4189e3cd14b6a846df0fdc304429

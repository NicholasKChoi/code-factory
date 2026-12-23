# ENG-286 acceptance-test report

Checkout: worktrees/eng-286-port-locate, tip bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02. Status clean before and after.

## Tests written

None. The diff already adds `tests/acceptance/test_locate.py` and `test_locate_model.py`, plus the model `models/locate.json`. Together they cover every ticket criterion observable through the boundary:

- Environment wins over config and the default dir; an empty `CODE_FACTORY_DIR` is ignored.
- Relative `stateDir`, the default dir, and the legacy dir only when the default has no `.git`.
- Running from inside the state dir (`LocateInsideStateTest`).
- A stub `code-repo.py` is run, and its non-zero exit is not turned into success.
- `script_cmd("locate")` returns the `.py` form, and the docstring names no `.sh`.
- The model's totality and transitions.

I wrote nothing further, to avoid duplicating them.

## Run

I ran each module with `python3 -m unittest discover -s tests/acceptance -p test_<name>.py` through `run.sh`. `commands.acceptanceSetup` is empty. The harness ran.

| Module | Result |
|---|---|
| test_locate | 10 OK |
| test_locate_model | 77 OK |
| test_code_repo | 8 OK |
| test_fixture | 24 OK |
| test_checkout | 169 OK |
| test_python_allow_rules_migration | 17 OK |
| test_task_clones_migration | 42 OK |
| test_allow_coverage | 20 OK |
| test_load_budget | 8 OK |

`test_run.py` does not exist (0 tests ran). No failures. I only read the last lines of each run, which show no skip counts. Skips: none were reported as caused by setup.

## Mutation checks

None. I added no tests, so there was no new item to break, and I created no scratch checkout. The implementer's mutation record for the pre-existing specs stands as review checked it. I did not run `tree-record.py`, and the task checkout's `git status --short` was empty.

## Criteria not expressible

None.

## Verdict

verdict: PASS
tip: bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02

# ENG-286 implementer 10 (Rework 2, babysit)

Ticket ENG-286, branch eng-286-port-locate, tip b50ed71a339a5376d04edb2ff547ce8216a84814 (on top of origin 57bbad74), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-286-port-locate. Not pushed.

## Cause
`tests/acceptance/test_drive_end.py` `load_module_at` loads a scratch copy of `drive-end.py` into the test process. The copy inserts the scratch `bot` and `scripts` dirs into `sys.path` and imports `plugin` from the scratch dir. Both stayed in the process after the test. A later module in the same process (`test_stale_body_port`, which did `import plugin`) then got the scratch `plugin`, whose `script_cmd` could not find `stale-body`. `test_agent_phase.py` is not a leaker: it only copies files and runs them as subprocesses.

## Files touched
- tests/acceptance/test_drive_end.py: `load_module_at(case, path)` snapshots `sys.modules` and `sys.path` and registers `restore_imports` through `case.addCleanup`. The two callers pass `self`.
- tests/acceptance/test_stale_body_port.py: loads the repo's `scripts/plugin.py` by path with `importlib.util` and does not touch `sys.path` or `sys.modules`, so it is order-independent.

## Tests
- Shard 4 module list (`python3 scripts/ci-shard.py 3 6`, one process, `PYTHONPATH=tests/acceptance python3 -m unittest <modules>`, the CI form): 705 tests, OK. This was errors=1 before the fix.
- `python3 scripts/test-parallel.py`: 140/140 modules passed.
- `test_load_budget.py`: 8 tests OK. `test_allow_coverage.py`: 20 tests OK.
- Invariant encoded: a module that loads a scratch plugin copy leaves `sys.modules` and `sys.path` as it found them, and the stale-body test uses the shipped `plugin.py` whatever `sys.modules` holds.

## Pre-existing tests edited
- test_drive_end.py:LockReaderTest (two tests) change only the `load_module_at` call signature. No assertion changed.

## Doc claims
None added.

## Mutation checks
Not run for this rework. The change is test-harness isolation with no new assertions, and the reproducer (the shard 4 module list in one process) failed before the fix and passes after. No `mutate-<id>` scratch was created.

## Codegen, build, lint
No codegen or build applies (test-only Python change). No lint command was run.

## Invariant check
No production code changed.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: b50ed71a339a5376d04edb2ff547ce8216a84814

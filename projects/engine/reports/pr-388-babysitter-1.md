# PR #388 babysitter tick 1 (ENG-286: port scripts/locate.sh to locate.py)

PR state at the tick: OPEN, draft, head 57bbad74ef67badeba875b475f85739b55b3eead (matches the expected head).

## Failed check

- Job: `acceptance (4)` (shard 4), run 51243064943, job 158283932391.
- Other checks: `acceptance (1)`, `(2)`, `(3)`, `(5)`, `(6)` and `check` passed.
- Failing test: `test_stale_body_port.ShippedScriptTest.test_script_cmd_resolves_stale_body_to_the_python_script`, `tests/acceptance/test_stale_body_port.py:17`.
- Error: `FileNotFoundError: stale-body`, raised from `plugin.py:49` in `script_cmd`. The traceback names `/tmp/cf-acceptance-<id>/plugin/scripts/plugin.py`, a scratch copy of the plugin, not the repo's `scripts/plugin.py`.
- Result for shard 4: `Ran 705 tests`, `FAILED (errors=1)`. That is the only error.

## Reproduction

- In a scratch checkout at the PR head (`babysit-pr-388`), I ran the shard 4 modules from `python3 scripts/ci-shard.py 3 6` in one process, as CI does. The same test failed with the same error. The failure is deterministic for this module set, not a flake.
- `scripts/stale-body.py` exists at the PR head and on `origin/main`. The test does not check the file; it fails because `plugin` resolves to a cached module.

## Diagnosis

- `test_stale_body_port.py` does `sys.path.insert(0, SCRIPTS)` and then `import plugin`. If `sys.modules["plugin"]` is already set, that import returns the cached module and ignores `sys.path`.
- An earlier module in the same process left a scratch copy of `plugin` in `sys.modules`. In shard 4 the likely sources are `test_agent_phase` (copies scripts into a scratch plugin dir) and `test_drive_end` (its `load_module_at` pops `plugin` before loading a copy and never restores it). I did not confirm which one; the traceback shows only that a scratch copy is cached.
- This PR does not change `test_stale_body_port.py` or those modules. It adds `tests/acceptance/test_locate.py` and `test_locate_model.py`, and that changes shard membership. On `origin/main`, shard 4 is a different set of modules that does not include `test_stale_body_port`. The PR's new files moved `test_stale_body_port` into the same process as the polluting module.

## Classification

- Not a known flake and not transient. It reproduces locally with the same module list. It is not mechanical: the fix is a test-isolation change (`sys.modules` handling in the test modules), so it is not a tool-determined fix.
- Scoped, because the PR's new test files change which modules share shard 4 and expose the leak. The fix belongs to this PR's work.

## Actions

- No rerun (the failure is deterministic, not a flake). No commit or push.
- Scratch checkout `babysit-pr-388` removed.
- Local reproduction log removed from the reports dir.

## Verdict
verdict: ESCALATE
head: 57bbad74ef67badeba875b475f85739b55b3eead
tally: {}
scope: scoped
reason: acceptance (4) fails at tests/acceptance/test_stale_body_port.py:17 (FileNotFoundError: stale-body, a cached scratch copy of plugin in sys.modules); deterministic locally with the shard 4 module set; needs a test-isolation fix, not a mechanical one.

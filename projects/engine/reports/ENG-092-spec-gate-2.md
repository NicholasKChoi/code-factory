# ENG-092 spec gate (report 2)

**Verdict**: READY

## Gaps

none

## Checks run (at origin/main)

- `tests/acceptance/fixture.py` has `REMOVED_VARS` (4 names) popped from `Scratch.env`; `Scratch.run` merges the per-call `env` over it, so per-call settings still reach the script.
- `scripts/checkout.sh` reads `CODE_FACTORY_FETCH_TIMEOUT` and `scripts/push.sh` reads `CODE_FACTORY_PUSH_TIMEOUT`, as the ticket says.
- Default-limit tests exist (`test_checkout.py` `test_timeout_defaults_to_30_seconds_and_follows_the_variable`). `test_push.py` sets the variable per call via `push(**env)`, which goes through `Scratch.run(env=...)`, so those keep working.
- `tests/acceptance/test_fixture.py` already has `test_parent_factory_vars_do_not_leak` over a `LEAKED` dict. It is the natural home for the new test, and it fails if a name is dropped from `REMOVED_VARS`. No existing test depends on the two variables being inherited.
- `CHANGELOG.md` has `## Unreleased`. No TASK-GRAPH overlap: ENG-092 is the only ticket touching the fixture. Risk low, no criticalPaths, no external services.

## Notes

- Criterion 2 is best met by adding the two names to `LEAKED` and extending the probe in `test_fixture.py`. The ticket leaves the location open, which is fine.

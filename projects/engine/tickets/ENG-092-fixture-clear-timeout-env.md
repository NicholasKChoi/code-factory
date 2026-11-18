# ENG-092: Acceptance fixture clears the fetch and push timeout variables

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 2 (tests/acceptance/fixture.py `REMOVED_VARS`; test code only, no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-085 review 6

## Context

`tests/acceptance/fixture.py` builds each scratch environment from `os.environ` and drops the names in `REMOVED_VARS` so the developer's shell cannot leak in. It does not drop `CODE_FACTORY_FETCH_TIMEOUT` (read by `scripts/checkout.sh`) or `CODE_FACTORY_PUSH_TIMEOUT` (read by `scripts/push.sh`). A developer with either set fails the tests that expect the default limit (for example the default-limit row in `test_checkout.py` and default cases in `test_push.py`). This is test hygiene; no behavior the owner sees changes.

## Scope

- In `tests/acceptance/fixture.py`, add `CODE_FACTORY_FETCH_TIMEOUT` and `CODE_FACTORY_PUSH_TIMEOUT` to `REMOVED_VARS`, so `Scratch.env` never inherits them.
- Add a `## Unreleased` bullet to `CHANGELOG.md` saying the acceptance fixture no longer inherits the two timeout variables from the developer's shell.
- Tests that set these variables per call through `Scratch.run`'s `env` argument (examples: `test_checkout.py`, `test_push.py`) keep their assertions; they set the value after the base env is built.
- Chore: no script, migration, or shipped behavior changes; pre-existing tests keep their assertions.

**Out of scope:** changing `scripts/checkout.sh` or `scripts/push.sh`; clearing other inherited variables beyond these two.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `CODE_FACTORY_FETCH_TIMEOUT` and `CODE_FACTORY_PUSH_TIMEOUT` exported to values that are not the defaults in the shell that runs the acceptance suite, the tests that expect the default limits still pass; the same run fails at the base.
- [ ] A test asserts a `Scratch` environment contains neither variable when both are set in `os.environ`, and fails if either name is removed from `REMOVED_VARS`.
- [ ] Per-call settings of either variable through the `env` argument still reach the script (existing tests that set them keep their assertions and pass).
- [ ] Pre-existing tests keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has a bullet for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

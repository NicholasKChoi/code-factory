# ENG-018: Correct the REPO.md "CI behavior" section

- **Type**: Chore
- **Component**: templates
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: ~6 (prose in the `## CI behavior` section of `$FACTORY_DIR/REPO.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item (standalone chore): REPO.md "CI behavior" does not match `.github/workflows/ci.yml`; replacement text from the 2026-11-15 retro

## Context

The `## CI behavior` section of `$FACTORY_DIR/REPO.md` is read by agents deciding what CI runs. At the base, `.github/workflows/ci.yml` (job `check`, on `pull_request` and pushes to `main`) runs lint (`bash -n`, `shellcheck -S warning`, `py_compile`), the unit tests, and the acceptance tests. The section already names lint, unit, and acceptance, but it omits the runner's git behavior and that factory tickets go through PRs.

## Scope

Edit only the prose of the `## CI behavior` section in `$FACTORY_DIR/REPO.md` so that it states:

- `ci.yml` runs `commands.lint`, `commands.unit`, and `commands.acceptance` on every PR, and roughly how long a run takes (a rough order of magnitude, not a measured result).
- The CI runner's git is newer than the sandbox's 2.43: since git 2.48 a fetch creates `refs/remotes/origin/HEAD`, so a test that lists a clone's refs filters to the refs it pins.
- The owner still works directly on `main` (CLAUDE.md); factory tickets go through PRs.
- Keep the existing statement that CI fails when shellcheck is missing, if it still matches `ci.yml`.

Check each statement against `.github/workflows/ci.yml` at `origin/main` before writing it. This changes no `REPO.md` field or format, so no migration and no reader update is needed. `REPO.md` is a state file outside the code repo's tracked tree: the change is a state-dir edit and no CHANGELOG entry is needed.

**Out of scope:** any change to `ci.yml`, to `commands.*`, to other `REPO.md` sections, or to BACKLOG.md.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The `## CI behavior` section states that CI runs lint, unit, and acceptance on every PR, and no sentence in it says there are no workflows or required checks.
- [ ] The section states the git 2.48 `refs/remotes/origin/HEAD` behavior and its consequence for tests that list a clone's refs.
- [ ] The section states that the owner works on `main` while factory tickets go through PRs.
- [ ] Each statement in the section matches `.github/workflows/ci.yml` at `origin/main`.
- [ ] No `REPO.md` front-matter field or other section changes (a diff touches only the `## CI behavior` section).
- [ ] No INVARIANTS.md regressions

## Open questions

none

# ENG-220: Add a lesson on migration numbering and stateVersion assertions

- **Type**: Chore
- **Component**: templates
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (no code repo change; one LESSONS.md entry in the state dir)
- **Depends on**: none
- **On merge**: LESSONS.md: append the lesson text from projects/engine/retros/20261201.md Pattern 5, Proposal (repo), verbatim
- **Source**: projects/engine/retros/20261201.md Pattern 5

## Context

Migration tests copied the nearest sibling and asserted `==` on the template's `stateVersion`, so each later migration broke them, and parallel migration tickets claimed the same number. CI's `migration-check.sh` now catches duplicate numbers; the test-side and ticket-side rules are unwritten.

## Scope

Changes no code-repo file and no behavior the owner sees. The only change is an entry appended to `$FACTORY_DIR/LESSONS.md`, applied by the manager on merge (see On merge) using the exact entry text under "Proposal (repo)" in the engine project's 2026-12-01 retro, Pattern 5: the rule, `Why:` (ENG-195 Rework 1, ENG-199 Re-spec 1, ENG-154 Re-spec 2, ENG-180/ENG-181 Re-spec 1), `Paths: migrations/**, tests/acceptance/test_*migration*.py, templates/REPO.md`, and its `Retire when:`. The rule: a migration ticket leaves the number to implementation time (next after origin/main's highest), and a migration test asserts the template's `stateVersion` is at least its own number, never equal (the `assertGreaterEqual` form in `tests/acceptance/test_required_checks_migration.py`).

Searches: no existing LESSONS.md entry covers migration numbering or `stateVersion` assertions. Tests at the base that still assert equality on `stateVersion` (examples: `test_pass_driver_migration.py`, `test_task_clones_migration.py`) are not changed here; the lesson binds new and edited migration tests, and the entry's Retire when covers their cleanup.

**Out of scope:** editing existing migration tests; changing `migration-check.sh`; changing the ticket or agent prompts.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `$FACTORY_DIR/LESSONS.md` ends with one new entry whose text matches the retro's proposal, with `Why:`, `Paths:`, and `Retire when:` lines in the file's entry format.
- [ ] The entry's `Paths:` line is exactly `migrations/**, tests/acceptance/test_*migration*.py, templates/REPO.md`.
- [ ] No code-repo file changes, and pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

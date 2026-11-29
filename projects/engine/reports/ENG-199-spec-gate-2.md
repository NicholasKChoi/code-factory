# ENG-199 spec gate 2

Lint: 0 errors, 1 warning (criterion 7 review-only; see Notes). ENG-194 tip (`scope_paths`, `depends_on`, `reaches`, `DONE` in `scripts/ticket-lint.py`) exists as the ticket describes. `find_state_file` finds REPO.md as claimed. `agents/` and `commands/` hold no reader of a `hubFiles` field yet (new), and the allow-rule lists the ticket names (`scripts/allow.sh`, `commands/upgrade.md` line 64 cost list, `docs/guide.md` lines 145-148) exist.

## Notes

- Criterion 7 is the lint warning. The prose half (pipelines, guide) is text a reviewer may confirm. The allow-rule half is covered by `tests/acceptance/test_allow_coverage.py`, which fails when a prompt calls a script with no rule. Name that test in the criterion instead of "review reads".
- `ticket-lint.py` `sibling-overlap` (ENG-194) still warns on hub files that this script skips. The ticket says the lint stays; consider having it skip `hubFiles` too, or accept the warning noise.
- `commands/init.md` has no ticket-lint rule list (grep finds none), so the "examples" in the allow.sh Scope line are loose. `commands/upgrade.md` line 64 and the `docs/guide.md` SA/GATES rows are the real sites.
- `manage.md` lines 226 and 1074 state only launch order, which stays true; no edit needed there.

## Spec gaps

- Scope Tests line and criterion 8 - "Existing tests keep their assertions" is false: `tests/acceptance/test_pass_driver_migration.py:124` asserts `stateVersion: 12` in `templates/REPO.md`, and the new migration bumps it to 13, so that test fails. The implementer must guess how to change it. Fix: Scope states that the pin is rewritten to a rule that survives later migrations (the template `stateVersion` equals the highest migration number, as `tests/acceptance/test_task_clones_migration.py:645` already does), and drops the blanket "keep their assertions" line.
- Scope `hubFiles` bullet - the REPO.md list syntax and how the script reads it are unstated, so the implementer would guess. Fix: add to the Scope bullet that `templates/REPO.md` declares `hubFiles: []` in the same entry syntax as `criticalPaths` (bare string entries, `[]` for empty), and that the script reads it with the same parsing rules as `read_critical_paths` in `scripts/ticket-lint.py`, reusing that helper rather than a copy. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1

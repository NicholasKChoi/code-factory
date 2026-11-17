# ENG-072 spec-gate 4

Verdict: READY

Read at origin/main (ENG-068 item 16 merged): agents/spec-gate.md item 16, commands/manage.md, tests/acceptance/test_allow_coverage.py and the tests/acceptance listing. ENG-073 is in_progress, so the dependency is stated and the ticket must not merge before it.

## Gate 3 gap

1. Item 16, the manager prose had no failing test: closed. Re-spec 3 adds `tests/acceptance/test_manage_next_calls.py`, a text-presence test on `commands/manage.md`, in Scope, the Context table's last row, the LOC note, and criteria 6 and 7. Each check is scoped to a section that exists at origin/main: `### Files` (line 132), `## Owner questions` (research path, line 364), `## Batch gate` (simplify brief, line 1052), and `## Owner answers` (line 451). It covers the shared-counter fallback and both failure rules. Criterion 6 requires the implementer to delete each item and show the test fails, and that it fails at the base. The decision stays in tested code, as item 16 asks. The ticket does not make a reviewer reading prose the only check.

## Nothing new open

- Grounded scope: the new test file is marked new. The `test_allow_coverage.py` style it follows exists, and it reads from `PLUGIN_ROOT` via `fixture`.
- Criteria: the test's anchor text is left to the implementer, and each criterion states observable behavior with no pinned counts or quoted names.
- Contracts and dependencies: no CONTEXT.md names added. The `next.sh *` rule from ENG-073 covers the new `report` and `gaps` calls. ENG-073 also removes the `next.sh` EXEMPT entry in `test_allow_coverage.py`.
- Risk `high` and Unverified assumptions `none` are still right. On merge `none` is valid. The diagrams are present. No overlap with ENG-074.

## Notes

- Criterion 6 does not say which section holds the failed-`report` and failed-`gaps` rules. The implementer can pick the sections (Files and Owner answers are the natural ones), and the test checks each rule inside its own section. Naming them would remove a small guess.
- If ENG-072 is built before ENG-073 merges, `test_allow_coverage.py` could flag the new `next.sh` calls. The dependency order already covers this.

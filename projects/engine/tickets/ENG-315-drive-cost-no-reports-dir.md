# ENG-315: drive-cost.py prints a zero report when the project has no reports dir

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 10 (scripts/drive-cost.py read_logs error handling and its header; business logic only)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md follow-up to ENG-306 (retro-gather in a fresh project reports `source cost failed`)

## Context

`scripts/drive-cost.py` `read_logs` turns any `os.listdir(<PROJECT_DIR>/reports)` failure into `Fail(1, "cannot list ...")`, so a project that has no `reports/` dir yet (a fresh project, before any run writes a report) exits 1. the gather script's `collect_cost` runs it, so the retro's cost source is `failed` for such a project instead of a zero report. The existing test `test_unlistable_reports_exits_1` in `tests/acceptance/test_drive_cost.py` pins the missing-dir exit 1 as intended, so the gate agreed with the bug. A missing `reports/` is the same as no log in the window, which the script already reports as zero counts with exit 0.

`retro-gather.py` (the ENG-306 port) is not on `origin/main` yet (it is `tested`, on branch `eng-306-port-retro-gather`); only the shell gather script calls the script today, and it needs no change because it just runs `drive-cost.py` and records the exit.

Docs: none, `Document drive-cost.py exit codes in the retro guide` (the only text covering it is the script header's Exits paragraph and the retro agent's cost step, which says nothing about exit 1 causes)

## Scope

- `scripts/drive-cost.py` `read_logs`: a `reports` path that does not exist (`FileNotFoundError`) yields no logs, so the report is the zero-count one (same output as a project with no log in the window), exit 0. Any other listing failure (for example `reports` is a file, or permission denied) still exits 1 with the one stderr line and no stdout. A window log that cannot be read still exits 1.
- Fix the module docstring `Exits:` paragraph, which says exit 1 covers `<PROJECT_DIR>/reports` that "cannot be listed": it must say a missing `reports` dir is the zero report and only other listing failures exit 1. Same sentence where "Exits: 0 report printed ... no log is in the window" is the zero case.
- `tests/acceptance/test_drive_cost.py` `test_unlistable_reports_exits_1`: its "reports missing" subcase asserts the old behavior and gets the new expected value (exit 0 zero report), moved to its own test; the "reports is a file" subcase keeps its assertions. Other tests keep their expected values.
- Search done over the retro docs, the upgrade guide, the gather script and its test: none states that a missing reports dir fails, and the gather test fakes the cost script, so none changes.

**Out of scope:** `retro-gather.py` / ENG-306 (not on base); changing exit 2 cases; creating the `reports/` dir.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A project dir with `PROJECT.md` and no `reports/` dir: `drive-cost.py` exits 0, stderr empty, and stdout is the zero report (`passes 0, sessions 0, transcripts missing 0`, total `$0.0000`); a regression test covers it and fails at the base (exit 1).
- [ ] A `reports` that is a file still exits 1 with one stderr line and empty stdout (a test fails if every listing error is swallowed).
- [ ] Existing drive-cost tests other than the missing-dir subcase keep their assertions.
- [ ] The script's header Exits paragraph states that a missing `reports` dir gives the zero report (review-checked prose).
- [ ] No INVARIANTS.md regressions
- [ ] Regression test fails at the base and passes with the fix.

## Open questions

none

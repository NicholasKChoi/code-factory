# ENG-019: Add scripts/checkout.sh to REPO.md criticalPaths

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none (the ticket edits only the state-dir `REPO.md`, through On merge; no listed `Paths:` file changes)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (no business logic; one `criticalPaths` entry in the state-dir `REPO.md`, applied through On merge)
- **Depends on**: none
- **On merge**: REPO.md criticalPaths: add an entry for `scripts/checkout.sh` with `symbols: [read_rows, judge_checkout, clear_scratch_path]` and a `why` saying `clean` and `scratch` bulk-remove checkouts, so a defect deletes a live task checkout or another project's work
- **Source**: BACKLOG.md standalone chore "Add a `criticalPaths` entry in REPO.md for `scripts/checkout.sh`", reported by the ENG-004 tech-lead

## Context

`scripts/checkout.sh` `clean` removes every checkout whose graph row is retired, plus this project's scratch checkouts, and `scratch` removes a leftover scratch path before it clones. A defect in the row classification or the removal judgment deletes a task checkout holding uncommitted work, or another project's checkout, with no recovery. REPO.md `criticalPaths` lists only `scripts/lock.sh`, `scripts/migrate-state.sh`, and `bot/sync.py`, so a change to these functions does not raise ticket risk or PR merge risk today. At `origin/main` the functions exist in `scripts/checkout.sh`: `read_rows` (fills the live and retired branch sets from every project's TASK-GRAPH.md and ARCHIVE.md; exits 1 when a graph cannot be read so a missed live row never allows a removal), `judge_checkout` (decides keep or remove per checkout from its kind, project tag, and graph row), and `clear_scratch_path` (decides whether an existing path may be removed before `scratch` clones).

## Scope

- Applied through On merge, not by the implementer: the implementer edits no file in the code repo. Their report gives the exact YAML entry to add to `criticalPaths` in `$FACTORY_DIR/REPO.md`, in the same shape as the existing entries (`path`, `symbols`, `why`), with `why` short as the field's comment requires.
- The implementer re-checks at the current `origin/main` that each listed symbol still exists in `scripts/checkout.sh` and still decides removal (a renamed or moved function is reported with its new name, and the entry uses that name). Any other function that decides what `clean` or `scratch` may remove (for example `walk_checkouts`, `kind_of`, `remove_path`) is listed in the report for the manager to judge; the entry names only symbols whose change alters what gets deleted.
- Existing tests: none change; no code or test is touched.

**Out of scope:** any change to `scripts/checkout.sh`, its tests, `agents/`, `commands/`, or other `criticalPaths` entries; adding `convert`-path symbols (`convert_worktree`, `convert_one`) unless the report finds they delete user work and the manager adds them.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The report contains one `criticalPaths` entry for `scripts/checkout.sh` whose `symbols` name each function that decides whether `clean` or `scratch` removes a checkout, each verified present in `scripts/checkout.sh` at the base, and whose `why` states that a defect deletes live or another project's checkout work.
- [ ] The entry parses as YAML inside the REPO.md front matter in the same shape as the existing entries, and the front matter still parses with it added; the implementer states how they checked.
- [ ] The branch diff contains no change to any file in the code repo.
- [ ] No INVARIANTS.md regressions

## Open questions

none

# ENG-241: Tell CLAUDE.md to run the load-budget and allow-coverage tests before committing prompt changes

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable (named only because the bullet mentions their paths; the change edits none of them)
- **Unverified assumptions**: none
- **LOC estimate**: 3 (one new bullet in CLAUDE.md; no code)
- **Depends on**: ENG-225, ENG-227, ENG-233, ENG-236, ENG-237, ENG-239
- **On merge**: none
- **Source**: retro `projects/engine/retros/20261216.md` Pattern 2 (BACKLOG.md docs item for the code repo's CLAUDE.md)

## Context

CI runs `tests/acceptance/test_load_budget.py` and `tests/acceptance/test_allow_coverage.py`, but CLAUDE.md tells a committer to run only `bash -n`, `shellcheck`, and a scratch run of the changed script. An owner commit (7154c9a) that added 10 bytes to `commands/manage.md` broke the load-budget test, turned main red, and PR #317 inherited the failure; a red main turns every open PR red.

## Scope

Edit `CLAUDE.md` in the code repo only. Add one bullet directly after the shellcheck bullet (the one beginning "Check a changed script with `bash -n` and `shellcheck -S warning`"). The bullet tells a committer that before committing a change to `commands/`, `agents/`, `pipelines/`, or `references/` they run `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same command with `-p 'test_allow_coverage.py'`, and says CI runs both and a red main turns every open PR red. Both test files exist at the base under `tests/acceptance/`. Match the surrounding bullets' style (plain `-` bullet, hard-wrapped, commands in backticks).

Docs and comments made untrue: searched the repo's top-level docs; none states a pre-commit test list that this bullet contradicts.

**Out of scope:** changing either test, adding a hook or CI step, other CLAUDE.md bullets.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] CLAUDE.md has a new bullet immediately after the shellcheck bullet, naming `commands/`, `agents/`, `pipelines/`, and `references/` as the paths that trigger it.
- [ ] The bullet gives both runnable commands, one with `-p 'test_load_budget.py'` and one with `-p 'test_allow_coverage.py'`, and each names a test file that exists at the base.
- [ ] The bullet states that CI runs both and that a red main turns every open PR red.
- [ ] No other CLAUDE.md bullet is changed or removed.
- [ ] No INVARIANTS.md regressions

## Open questions

none

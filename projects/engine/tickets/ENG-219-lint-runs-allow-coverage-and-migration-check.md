# ENG-219: Run the allow-coverage test and migration check in commands.lint

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents; State upgrades are never skipped; Merging stays gated; Plugin paths stay portable (named only because Scope mentions their paths; no change touches them)
- **Unverified assumptions**: none
- **LOC estimate**: 1 (one appended fragment in the state dir's `REPO.md` `commands.lint`; no code repo file changes)
- **Depends on**: none
- **On merge**: REPO.md commands.lint: the current value with ` && python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py && bash scripts/migration-check.sh` appended
- **Source**: BACKLOG.md standalone chore (evidence: ENG-130 Rework 2, ENG-186 Rework 1; retro Pattern 4, projects/engine/retros/20261201.md)

## Context

CI job `check` runs `scripts/migration-check.sh`, and the CI acceptance shards run `tests/acceptance/test_allow_coverage.py`, but `commands.lint` runs neither, so the implementer and suite pass branches that CI then fails (ENG-130 at `test_allow_coverage.py`, ENG-186 likewise). Putting both static checks in `commands.lint` makes a local lint fail where CI would. Both are fast static checks over the plugin tree (the test about 2 s, the script instant) and pass at `origin/main` today.

## Scope

- Edit the state dir's `REPO.md` `commands.lint` (the state-dir file the manager loads; it is not in the code repo): append ` && python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py && bash scripts/migration-check.sh` to the existing value, keeping the existing text unchanged. `lint` runs from the code repo root, as the existing `scripts/*.sh` paths in it assume.
- No code repo file changes. Docs search: `templates/REPO.md`, `commands/init.md`, `agents/` and `docs/` describe `commands.lint` only generically (what it is for), and none lists its contents, so none becomes untrue. Tests search: no test reads this repo's own `REPO.md` `commands.lint`.
- This changes no behavior the owner sees in the product; it only widens what the local lint gate runs.

**Out of scope:** `.github/workflows/ci.yml` (CI keeps its own steps), `commands.unit` and `commands.acceptance`, `templates/REPO.md` (the default lint is project specific), any change to `test_allow_coverage.py` or `migration-check.sh`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands.lint` in `REPO.md` ends with the two appended commands and its earlier text is unchanged; running it through `run.sh` at `origin/main` exits 0.
- [ ] The lint command fails when each added check fails: with a scratch copy of the code repo where a duplicate migration number is introduced (e.g. a second `migrations/<existing number>-*` file), the command exits non-zero; with an allow-coverage violation introduced (e.g. a plugin script added with no allow rule), it exits non-zero. Both pass again after the break is reverted.
- [ ] Pre-existing tests keep their assertions (no code or test file is edited).
- [ ] No INVARIANTS.md regressions

## Open questions

none

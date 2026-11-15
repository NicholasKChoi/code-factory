# ENG-028: Make init warn when autoMerge requires checks and the repo has no CI

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (`commands/init.md` and `commands/manage.md` Auto-merge both state what `requireChecks` does)
- **Unverified assumptions**: none
- **LOC estimate**: ~10 (prose in `commands/init.md`; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #45: PR #30 could not auto-merge ("no CI checks exist, requireChecks true"); discovery standalone 2026-11-15

## Context

`templates/REPO.md` defaults `autoMerge.requireChecks` to true, and `commands/manage.md` Auto-merge merges only when `scripts/ci-wait.sh` exited 0 on the PR head. `ci-wait.sh` runs `gh pr checks --watch`, which exits non-zero when a PR has no checks, so on a repo with no CI a PR that passed every gate never qualifies. `commands/init.md` (the `autoMerge` and `babysit` bullets under the REPO.md drafting step) asks about `autoMerge` and detects whether CI runs Actions for `babysit`, but never connects the two, so the owner finds out only when a PR sits unmerged.

## Scope

- `commands/init.md`: in the `autoMerge` handling, when the owner enables merging (non-empty `maxMergeRisk`) and `requireChecks` would be true, init checks whether the repo has any CI (CI means GitHub Actions workflows, the definition the `babysit` default already uses; init.md states it once and both the `babysit` default and this warning refer to it; the `babysit` default's behavior does not change). With none found, init tells the owner that PRs will never auto-merge while `requireChecks` is true, and asks whether to set `requireChecks` false or keep it. Init does not change the value without the owner's answer.
- The warning and the owner's choice appear in init's Confirm reply, where it prints each value with its source, so the owner can correct it.
- A repo with CI, or with `maxMergeRisk` empty, gets no warning.
- Docs: grep `docs/guide.md`, `README.md`, and `templates/REPO.md` for statements about `requireChecks` or init's autoMerge prompt; fix any that this makes untrue. No `REPO.md` field or format changes, so no migration. Add a `CHANGELOG.md` entry under `## Unreleased`.

**Out of scope:** changing the `requireChecks` default; changing `commands/manage.md` Auto-merge or `scripts/ci-wait.sh` to treat zero checks as a pass; checking CI at `/code-factory:upgrade` time or for existing repos.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/init.md` tells init to warn when `maxMergeRisk` is non-empty, `requireChecks` is true, and no CI is detected, and the warning states the consequence (PRs never auto-merge) and offers setting `requireChecks` false.
- [ ] Init never sets `requireChecks` false without the owner's answer, and the warning is part of the reply the owner is asked to confirm.
- [ ] `commands/init.md` states that no warning is shown when CI is detected or when `maxMergeRisk` is empty.
- [ ] (respec 1) `commands/init.md` defines CI detection once (GitHub Actions workflows only), and the `babysit` default and the autoMerge warning both use that definition, so they cannot disagree on whether the repo has CI; the `babysit` default's outcome is unchanged.
- [ ] No doc searched in Scope still says init sets or defaults `requireChecks` without regard to CI.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Scope's CI detection (Actions plus other CI configs) contradicted the criterion to match the `babysit` default (Actions-only); the source reference pointed at a removed BACKLOG.md line.
- Scope and the detection criterion now use the Actions-only definition stated once in init.md for both uses; source is `GitHub issue #45`; the `babysit` default is unchanged.
- No branch work exists yet.

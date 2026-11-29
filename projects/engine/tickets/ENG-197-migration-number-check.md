# ENG-197: Add a CI check that migration numbers are unique, contiguous, and match stateVersion

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (guards the behavior this check enforces; no Scope path matches its `Paths:`); Rules agree across agents; Merging stays gated (the script calls no `gh pr` command); Plugin paths stay portable
- **Unverified assumptions**: a `pull_request` run of `actions/checkout@v4` checks out the merge of the PR head into the current base tip, so a PR whose sibling migration already merged sees both files when CI re-runs
- **LOC estimate**: 45 (one new check script of about 40 lines plus one CI step; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Two open PRs can claim the same migration number and stateVersion" (owner via session, 2026-11-29); PRs #258 and #253

## Context

Each PR that adds a migration picks "last number + 1" and bumps `stateVersion` in `templates/REPO.md` to match. Two open PRs pick the same number under different file names (`013-board-followup.sh` and `013-required-checks.sh`), and both set the same one-line `stateVersion`, so git sees no conflict and main ends with two migrations numbered 013. `scripts/state-version.sh` compares a repo's version to each file's number, so a repo already at 13 never runs the second one. Nothing in CI (`.github/workflows/ci.yml`) looks at migration numbering, so the tests and gates never catch it.

Docs: `commands/upgrade.md` Writing a migration

## Scope

- New `scripts/migration-check.sh` with a header stating its contract. It reads the plugin tree it lives in (`migrations/` and `templates/REPO.md` `stateVersion`) and exits 0 when all three rules hold, else exits 1 printing one line per violation that names the offending files or numbers:
  - numbers are unique: no two files in `migrations/` share the leading `NNN-` number, whatever their extensions;
  - numbers are contiguous from 001 up to the highest, with no gap;
  - the highest number equals the `stateVersion` in `templates/REPO.md`.
  Take the number the way `scripts/state-version.sh` does (leading three digits, base 10, files matching `[0-9][0-9][0-9]-*`). A missing `templates/REPO.md` or `stateVersion` is a failure, not a pass.
- `.github/workflows/ci.yml`: a step in the `check` job that runs the script, so it runs on every PR and push to main. The existing lint step already covers `scripts/*.sh` with `bash -n` and `shellcheck`.
- New acceptance test `tests/acceptance/test_migration_check.py` following the scratch-plugin layout of `tests/acceptance/test_state_version.py` (copy the script into a scratch plugin tree with its own `migrations/` and `templates/REPO.md`).
- Docs: `commands/upgrade.md` Writing a migration says a migration is numbered one above the last and bumps `stateVersion`; add that CI checks uniqueness, contiguity, and the match, and that a PR that loses the race renumbers its migration and `stateVersion`. Search `docs/` and `README.md` for the migration numbering rule and update any statement made incomplete.

**Out of scope:** renumbering or rebase handling (`agents/rebase.md`, `scripts/rebase.sh`, `commands/manage.md` Rebases; a sibling ticket); changing `scripts/state-version.sh`; renumbering the two open PRs; running the check inside the plugin's upgrade path.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test (fails at the base, where the script does not exist and a duplicate number passes CI): two migrations with the same number but different names, with `stateVersion` equal to that number, make the script exit 1 and name both files.
- [ ] A gap in the numbers (for example 001, 002, 004) exits 1 and names the missing number; a test fails if the gap is accepted.
- [ ] A highest number that differs from `stateVersion` exits 1, in both directions (version above and below the highest); a test fails if only one direction is checked.
- [ ] A consistent tree (contiguous, unique, matching) exits 0, mixing `.sh` and `.md` migrations; a missing `templates/REPO.md` or one with no `stateVersion` exits 1.
- [ ] The check judges the number only, so two files sharing a number fail even when their extensions differ (`013-a.sh` and `013-b.md`).
- [ ] The script run against the repo's own tree at the end state exits 0.
- [ ] `.github/workflows/ci.yml` runs the script as its own step of the `check` job, and the script passes `bash -n` and `shellcheck -S warning`.
- [ ] `commands/upgrade.md` Writing a migration states the CI check and what a losing PR does; no doc keeps a numbering statement the check contradicts.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-29 (review)

Findings: ENG-197-review-4 at tip efac280; code correct, all criteria pass; three mutation-record rows missing.

### Required fixes

- [x] tests/acceptance/test_migration_check.py:55 - Run a break that fails this assertion first and add its row to the Mutation checks. Example: in scripts/migration-check.sh:24, print one `duplicate migration number 002: <file>` line per file; len(lines) goes from 1 to 2 for both rows.
- [x] tests/acceptance/test_migration_check.py:74 - Run a break that keeps rc 1 but adds a line and add its row. Example: loop the contiguity check at scripts/migration-check.sh:27 up to max(highest, version); for the `stateVersion: 4` row, lines go from 1 to 2 (an added `missing migration number 004`).
- [x] tests/acceptance/test_migration_check.py:75 - Run the rejected alternative and add its row: report a version above the highest as missing migrations (loop to version at :27, drop the mismatch violation at :37-38). For the `stateVersion: 4` row the output is `["missing migration number 004"]`, which fails at :75.

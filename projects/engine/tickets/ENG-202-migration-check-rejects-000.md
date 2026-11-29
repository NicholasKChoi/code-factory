# ENG-202: Make the migration number check reject a 000 migration

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: State upgrades are never skipped (the check guards it; no Scope path matches its `Paths:`); Rules agree across agents; Merging stays gated (the script calls no `gh pr` command); Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 6 (one violation rule in `scripts/migration-check.sh`; tests excluded)
- **Depends on**: ENG-197
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-197: `scripts/migration-check.sh` accepts a `000-*` migration silently

## Context

ENG-197 adds `scripts/migration-check.sh`, which checks that migration numbers are unique, contiguous from 001, and equal to `stateVersion`. Its contiguity loop starts at 1 and its highest-number scan never looks below 1, so a `000-z.sh` next to `001-a.sh` with `stateVersion: 1` exits 0. `scripts/state-version.sh` only treats a migration as pending when its number is above the current version (which is at least 0), so a 000 migration never runs on any repo. The check's own tests do not cover number 000, and the ENG-197 criteria name only duplicates, gaps, and the version match.

Docs: `commands/upgrade.md` Writing a migration

## Scope

- `scripts/migration-check.sh` (end state from ENG-197, not yet at the base): add a violation for any file in `migrations/` whose number is 000, naming the file. The rule is the existing number extraction (leading three digits, base 10, `[0-9][0-9][0-9]-*`), so it holds whatever the extension. Update the header's rule list to say numbers start at 001. Other rules and their output stay as they are.
- `tests/acceptance/test_migration_check.py` (ENG-197's end state): add a case for the 000 migration. Existing tests of the other rules keep their assertions.
- `commands/upgrade.md` Writing a migration: it says a migration is numbered one above the last; if ENG-197's added text does not already say numbering starts at 001, state that 000 is not a valid number and the check rejects it. Search `docs/` and `README.md` for the numbering rule and fix any statement it makes incomplete.

**Out of scope:** changing `scripts/state-version.sh` (its ignoring of 000 is the reason for the rule); renumbering anything; the other numbering rules.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test (fails at the base, where a 000 migration passes): a tree with `000-z.sh` and `001-a.sh` and `stateVersion` 1 makes the script exit 1 and print a line naming the 000 file; a test fails if the 000 file is accepted.
- [ ] The 000 rule judges the number only: `000-z.md` is rejected as `000-z.sh` is, and a 000 file alone with `stateVersion` 0 also exits 1.
- [ ] A consistent tree starting at 001 still exits 0, and the script run against the repo's own tree exits 0; pre-existing tests keep their assertions.
- [ ] The script still passes `bash -n` and `shellcheck -S warning`.
- [ ] `commands/upgrade.md` Writing a migration states that numbering starts at 001; no doc keeps a numbering statement the check contradicts.
- [ ] No INVARIANTS.md regressions

## Open questions

none

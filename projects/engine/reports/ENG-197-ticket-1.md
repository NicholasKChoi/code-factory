# ENG-197 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-197-migration-number-check.md

Summary: Bug, component scripts, Milestone none, Priority high, Risk standard, about 45 business-logic lines, no dependencies, On merge none. Root cause: nothing in CI looks at migration numbering, and two PRs that each add `NNN-<name>` with the same `stateVersion` line produce no git conflict. `scripts/state-version.sh` then never runs the second 013. Scope: new `scripts/migration-check.sh` (unique, contiguous from 001, highest equals `templates/REPO.md` stateVersion; exit 1 with one line per violation), a `ci.yml` step, a new `tests/acceptance/test_migration_check.py` modeled on `test_state_version.py`, and the `commands/upgrade.md` Writing a migration note. It touches neither `commands/manage.md` nor `agents/rebase.md`, which belong to ENG-198. Criteria cover the duplicate (regression), gap, both stateVersion mismatch directions, the consistent pass, mixed extensions, the repo's own tree, and the CI step.

Docs line: `commands/upgrade.md` Writing a migration.

Diagrams: none (single-component).

Open questions: none.

Overlap: ENG-198 (the rebase renumbering) is separate by scope. It should run the same script to detect the collision, but I added no dependency.

Lint: ticket-lint with --graph and --spec exits 0. I fixed three Invariants-field errors it reported. Self-check items 1-15 and 17 are not run (standard risk). The mutation criteria need no existing check.

Unverified assumption listed: a `pull_request` checkout is the merge with the base tip.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-197-migration-number-check.md
risk: standard
questions: 0

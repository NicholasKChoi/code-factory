# ENG-202 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-202-migration-check-rejects-000.md

Summary: Bug, component scripts, standalone, standard risk, about 6 business-logic lines. Depends on ENG-197, because `scripts/migration-check.sh` and its test exist only on ENG-197's branch (they are not at origin/main). Cause: the script's contiguity loop starts at 1 and its highest-number scan ignores 0, so number 000 is never examined. `scripts/state-version.sh` only runs a migration numbered above the current version, so a 000 file never runs. Scope adds a violation for a 000 migration whatever its extension, a regression test, and a numbering-starts-at-001 statement in `commands/upgrade.md`. Criteria cover `000-z.sh` + `001-a.sh` with version 1 (fails at the base), `.md` and a lone 000 at version 0, the consistent tree still passing, and shell lint.

Diagrams: none (single component). Open questions: none. Overlap: it edits the same script and test file as ENG-197, so it must wait until ENG-197 is integrated. ENG-197 is not at origin/main and I did not read its worktree contents beyond the script and the test head. Ticket lint passes (exit 0). I ran no mutation check, because the ticket names none.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-202-migration-check-rejects-000.md
risk: standard
questions: 0

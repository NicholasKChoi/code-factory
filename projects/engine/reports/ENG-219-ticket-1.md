# ENG-219 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-219-lint-runs-allow-coverage-and-migration-check.md

Summary: Chore, component scripts, risk low, about 1 LOC (one fragment appended to the state dir's REPO.md `commands.lint`), no dependencies. Both checks were run locally at the current tree and pass (test_allow_coverage.py: 19 tests, about 2 s; migration-check.sh: exit 0). Criteria: lint exits 0 at origin/main; lint fails when a duplicate migration number or an allow-coverage violation is introduced in a scratch copy; no test or code edits. On merge sets the new `commands.lint` value. No diagram. No open questions. No overlap with open tickets.

Notes:
- The cited retro file projects/engine/retros/20261201.md does not exist (retros has retro-2026-11-16.md and retro-2026-11-21.md); Source cites it as given by the item.
- Invariants lists four entries only because ticket-lint matches paths named in Scope (`commands/init.md`, `templates/REPO.md`, `scripts/*.sh`); nothing in them is changed.
- Self-check (low): items 1-15, 17 ok or n/a; docs/tests searches found nothing that becomes untrue. ticket-lint --graph --spec exits 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-219-lint-runs-allow-coverage-and-migration-check.md
risk: low
questions: 0

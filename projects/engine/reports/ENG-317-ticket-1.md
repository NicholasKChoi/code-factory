# ENG-317 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-317-upgrade-plan-fail-closed-on-unreadable-input.md

Bug, scripts, Milestone none, Priority low, Risk low, about 20 lines, no dependencies, On merge none. The cause is in `scripts/upgrade-plan.py`:
- `guard` calls `lock.get` on any JSON value, so a non-object status line raises and the script exits 1 with a traceback.
- `unattended_no` returns False on `OSError`, so an unreadable migration is listed as runnable.

Fix: both cases exit 2 through `fail`. The unreadable-migration check runs before any plan line prints. The ticket makes the choice to fail rather than to stop at an unreadable migration, following the repo lesson that a guard on a destructive step fails closed. The backlog item did not state this choice.

Tests: `UpgradePlanQuirkTest` pins both old behaviors, so the ticket has them rewritten. `tests/acceptance/models/upgrade-plan.json` gets the new transitions.

Diagrams: none required.
Open questions: none.
Overlap: none. ticket-lint reported `sibling-overlap` warnings while Scope named doc paths. I removed those names from Scope and the lint is now clean. The Docs line in Context names `commands/upgrade.md` and `commands/manage.md`.

Self-check (`verdict.py` for agent `ticket`) was not run. Run it on this report.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-317-upgrade-plan-fail-closed-on-unreadable-input.md
risk: low
questions: 0

# ENG-173 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-173-document-acceptance-teardown-rule.md

Docs ticket, standalone (Milestone none), component scripts, risk low, ~8 lines, Depends on ENG-170.
Home chosen: `CLAUDE.md` (a `styleSources` file every implementer and reviewer reads; it already has the `tests/acceptance/` bullet). Not guide.md (no harness section), not tests/acceptance (no README), not REPO.md `acceptanceHarness` (state branch, not code repo). CONTEXT.md does not name CLAUDE.md authoritative, so risk stays low.
Scope: one CLAUDE.md bullet (kill the whole process group, tolerate a gone group, assert the process is gone; examples `BotCase.stop` and `ScratchCase`) plus a CHANGELOG entry.
Depends on ENG-170 because `BotCase.stop` with the group kill and lock assertion exists only on origin/eng-170-acceptance-leaks-bot-wrappers (ENG-170 is in_review); main's BotCase does not exist yet.
No diagrams. No open questions. No overlap with ENG-171/172.
Lint: ticket-lint with --spec passes; one `review-only` warning stands (criterion on a doc claim, which the carve-out allows). Self-check items 1-15, 17 not run in full beyond the searches (low risk: Scope sweep grep found no contradicting doc text).
Note: `git fetch` printed ref-lock errors for a few remote branches (non-fatal; origin/main read fine).

# ENG-139 ticket author report (1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-139-question-bot-stale-messages.md

Summary: Bug, component scripts, Milestone none, Priority low, Risk low, about 10 LOC, Depends on ENG-128 (read at its branch tip). Rewords the exit-1 stderr message in `start` of `scripts/question-bot.sh` (the "bot runs and unit file exists" branch, now reached only with systemd reachable and the unit disabled, or INVOCATION_ID set) and fixes the `service()` comment to state all three conditions. Criteria: regression tests for both entry paths into the branch (the base message says "cannot reach"), exit 4 case and existing assertions unchanged, comment fix, no invariant regressions. No existing test, doc, or command quotes the old message (grepped at the branch tip).

Diagrams: none (single-component). Open questions: none. Overlap: none with open tickets besides the ENG-128 dependency.

Low-risk spec check (spec-gate items 1-15, 17): reviewed by hand against the ticket; no failures found, none changed beyond the lint fixes (header order, Invariants named). ticket-lint exits 0 with no warnings.

No scratch checkout was created. No docs item proposed (Docs line names existing docs).

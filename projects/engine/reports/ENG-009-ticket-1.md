# ENG-009 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-009-drive-log-cost-totals.md (lint clean)

Summary: Chore, component scripts, Milestone none, Priority medium, Risk standard (adjacent invariant: Rules agree across agents, because manage.md and guide.md describe the log; no criticalPaths symbol or strongModelTriggers hit). About 30 lines of business logic, no dependencies. `scripts/drive-loop.sh` keeps a running sum of `total_cost_usd` across passes (retried and limit-redone passes included; passes with no numeric cost add nothing), shows the running total in each pass line and the loop total at the end, rounded. Docs to fix: script header, `commands/manage.md` Fresh-session loop, `docs/guide.md` drive paragraph; CHANGELOG entry. New acceptance case `tests/acceptance/test_drive_loop.py` using a stub `CLAUDE_BIN`. Loop control untouched.

Diagrams: none (single component, outside the core loop).

Open questions: owner: Chore vs Feature, since the log gains visible output (does not change the work).

Out of scope, noted: the dollar cap itself is a separate design decision (limit, scope, stop behavior) and was not written. Under 400 lines, no design needed for the totals.

Overlap: none with ENG-001 to ENG-006 (they touch checkout.sh, migrations, the acceptance fixture). The discovery report named in Source was not found in the state dir, so Source is quoted from the request. No existing test covers drive-loop.sh, and nothing parses the drive log (`bot/run.py` only starts the loop).

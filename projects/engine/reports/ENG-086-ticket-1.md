# ENG-086 ticket report 1

File: $PROJECT_DIR/tickets/ENG-086-stale-body-path-by-script.md (lint clean).

Issue #76 is mostly fixed at origin/main: `scripts/next.sh <PROJECT_DIR> report <id> <agent> [count]` exists (one counter per id, count form for parallel launches), commands/manage.md Files requires it and stops launches on a failed call, and tests/acceptance/test_next.py and test_manage_next_calls.py pin it. `report-path.sh` creating an empty file is not needed (next.sh creates nothing by design; manager calls it right before each launch).

Remaining: agents/tech-lead.md (failed-PATCH save) still tells tech-lead to pick `<k>` of `reports/pr-<n>-stale-body-<k>.md` as "the next free number (never overwrite)", the by-hand rule that failed in #76. Ticket scopes: use `next.sh ... report pr-<n> stale-body`, state failed-call behavior, fix docs that call `<k>` a per-PR sequence, add an acceptance case, CHANGELOG. Type Bug, Priority high, Risk standard, component agents, ~15 LOC, Depends on none (siblings ENG-088/091 touch manage.md Batch gate/Auto-merge; this ticket's manage.md edit, if any, is Stale PR body, a different section).

No diagrams. Open questions: none. No overlap with open tickets (ENG-089 edits tech-lead.md "Flag only these" and "Blockers found", a different section).

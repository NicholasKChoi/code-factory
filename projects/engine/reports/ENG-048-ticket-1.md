# ENG-048 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-048-final-summary-sweep-deleted-stale-body-files.md

Summary: Bug, commands, standalone, low priority, standard risk, ~10 LOC of prose in commands/manage.md. The run-log sweep that
logs `resolved: ... (deleted by owner)` runs only at check points (tech-lead failed-rewrite return,
Batch gate entry, Auto-merge). The Final summary lists open stale-body lines but is not a check point, so a file
the owner deletes after the last check point leaves a handled item under Needs you. Fix: add the Final summary as a
point where only the sweep runs (no PATCH, no deletion, no new needs-you lines), before Needs you is built.
Prose-only bug, so the criterion is a base reading (ENG-037 rule), not a regression test.

Criteria: sweep at Final summary; sweep limited to resolved lines; live file still listed and still
blocks Auto-merge; base reading; other check-point statements agree; CHANGELOG; invariants.

Diagrams: none. Open questions: none. Overlap: none (ENG-041 touched the same paragraph and is integrated).
Lint: clean. No scratch checkout made. `git fetch origin` hit a local ref-lock error on one
task branch; origin/main was read fine.

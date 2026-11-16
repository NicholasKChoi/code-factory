# ENG-054 ticket report 4 (Re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-054-auto-merge-callers-not-auto-merged-line.md

Read at origin/main f774eaf (commands/manage.md) plus the ENG-053 tip (its diff does not touch Handoffs or any `resolved:`/merge line).

## Changes

- Gate 3 gap 1 (Handoffs): new Scope bullet `(respec 3)` editing `commands/manage.md` Mode: `drive`, Handoffs. In a drive pass with `questionBoard` true, a decline is filed as a `kind=handoff` item only in the pass that logs its `not auto-merged:` line (a new cause class), not when it is only re-listed under Needs you from an earlier log; "everything under Needs you" excludes that case. The existing `$B list` skip and delete-on-answer rules stay. The repeat-rule bullet now points to this rule instead of stating handoff behavior itself. New criterion: scenario 6 (handoffs), tagged `(respec 3)`.
- Gate 3 note ("merge or reconcile line" format): the "still open" bullet now names the only existing run-log forms that record a PR merged or closed: `resolved: PR #<n> <file> (merged)` and `resolved: PR #<n> <file> (closed)` (Stale PR body, Batch gate). It says Auto-merge's "Log each merge" and the reconcile's status changes have no fixed form and do not count, and the `integrated` row covers a merge. Scenario 5 is rewritten to use these forms and tagged `(respec 3)`.
- LOC estimate note adds Mode: drive Handoffs. Added `## Re-spec 3 - 2026-11-16`.
- Nothing else in Scope changed.

## Summary

ENG-054 (Bug, commands, high risk, about 30 prose lines in commands/manage.md, depends on ENG-053). All three Auto-merge callers log a declined PR as `needs-you: #<n> not auto-merged: <reason>`. That line is never open. Reasons start with a cause class, and a new line is logged only when the class changes. The Final summary lists only the latest decline per PR, and only while the PR is open per the `integrated` row and `resolved:` lines. Handoffs files a decline only when its line is logged. The criteria cover prose scenarios 1 to 6, the single statement of the rule, the base/changed prose record, the doc search, CHANGELOG, and invariants.

ticket-lint.py: clean.

Diagrams: none ("no diagram required" line kept).

Open questions: none.

Overlap: ENG-055 (tested) edits open-PR pass step 3, so whichever merges second must rebase through a textual conflict (gate 3 note). Two gate 3 non-blocking notes were not acted on, to keep scope unchanged: the double listing of a PR that has both a stale-body item and a decline item, and the process criterion on quoting base prose.

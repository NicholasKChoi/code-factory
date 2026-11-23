# ENG-143 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-143-rebase-open-pr-onto-base-through-script.md

Bug, Component scripts, Milestone none, Priority high, Risk high (force-push path, order of operations), ~70 LOC, no dependencies, On merge none. ticket-lint clean.

## RCA summary
Not a permission rule or tech-lead refusal. Three gaps: (1) manage.md Rebases has no caller for a standalone/docs PR behind or conflicting with baseBranch, so the manager improvised a `(rebase)` rework (run-20261122-0825 08:25); (2) the implementer rebases locally and tech-lead only plain-pushes, so a rewritten branch has no pusher; (3) rebase.sh needs an explicit `<old-tip>` equal to the merge base, and the manager has no command to compute it (09:12 #194 call exited 4 "not stacked"). Fix: rebase.sh accepts `fork` as `<old-tip>`; manage.md adds the base-behind caller and narrows the `(rebase)` rework kind.

## Not confirmed
The run log (08:47) says a force-with-lease push was denied by the auto-mode classifier but does not record which role issued it. The ENG-128/129 rebases were clean (no conflicts), so rebase.sh would have succeeded.

## Diagrams
None (single component).

## Open questions
none. Out of scope noted in ticket: a conflict the rebase agent cannot resolve still goes to an implementer rework with no force-pusher (same gap, left for a follow-up if wanted).

## Overlap
ENG-011 (integrated) named tech-lead as pusher of rework commits; this ticket does not change that. No open ticket overlaps.

## Proposed docs item
None needed: `Docs:` names `docs/guide.md` PR row, which covers rebase.sh.

## Scratch checkouts
None created.

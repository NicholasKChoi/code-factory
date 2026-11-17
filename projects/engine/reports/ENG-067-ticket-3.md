# ENG-067 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-067-standalone-ticket-stage-same-file-serial.md (ticket-lint clean)

## Summary

ENG-067 "Write standalone and docs tickets that touch the same file one after another" (Chore, pipelines, Milestone none, ~40 prose lines, Depends on none). Following the manager's decision on review 1's NEEDS_SPEC, the agent-detected same-pass overlap rule is gone. So are its relaunch step and the dangling-`dependsOn` handling that existed only for that rule. Scope now says that the manager alone decides launch order before each launch, using the files each item names: an item naming the same file runs serially, disjoint items run in parallel, and an item naming no file is a barrier. A ticket agent never detects or reports a sibling overlap, and the manager never relaunches an agent for one.

A one-line rule replaces the dangling handling. The launch prompt names only sibling tickets that got a row. A sibling reported too big or needing a design has its ticket file deleted and is not passed. A later ticket can therefore only depend on a sibling that has a row.

Everything else stays as it was: standalone items, then docs items, each in BACKLOG.md order; the barrier rule; the ticket agent reads a draft sibling's ticket Scope for the end state and sets Depends on; the manage.md exception wording; and `dependsOn` on the row.

Criteria changed, all tagged (respec 2):
- The overlap/relaunch criterion is replaced by one saying no doc carries agent overlap detection, a relaunch, or dangling-`dependsOn` handling. The CHANGELOG entry also does not describe a relaunch.
- New scenario: a same-file sibling that ends too big gets no path passed, so no `dependsOn` is set on it.
- The agents/ticket.md criterion drops the unnamed-overlap clause. Its overlap bullet and Report back stay as they are at the base.

## Rework target (branch eng-067-standalone-ticket-stage-same-file-serial, tip d343a1e)

Remove this prose, in Scope's rework-target bullet:
- pipelines/standalone.md and pipelines/docs.md Launch order: the whole "Overlap found while exploring" bullet. In the "Depends on" bullet, every sentence after the first (the "When that sibling ends with no row ..." handling). The sibling-paths rule replaces them.
- agents/ticket.md Explore first: the added bullet "When exploring shows the item overlaps a sibling item of the same pass that your prompt did not name ...".
- agents/ticket.md Report back: the added sentence "For an overlap with an unnamed sibling item of the same pass, report the sibling and no ticket file."
- CHANGELOG.md Unreleased entry: the clause about a ticket agent that finds an unnamed sibling overlap and is relaunched.

All other branch prose stands: launch order, same-file, disjoint, barrier, the first sentence of Depends on, the graph-call `dependsOn` cell, manage.md (lines for the exception and for step 0), the ticket.md sibling read, and the ticket.md Write bullet.

## Diagrams

None ("no diagram required" line kept).

## Open questions

none

## Overlap

ENG-068 also edits agents/ticket.md (Write section) and will depend on this ticket; no conflict with the removed prose.

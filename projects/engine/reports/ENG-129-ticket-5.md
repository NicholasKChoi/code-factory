# ENG-129 ticket author (report 5): re-spec 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-129-mutation-record-keyed-by-break.md

## Summary

ENG-129, "The mutation record is keyed by break, and review checks every added test against it". It is a Chore in component agents, Milestone none, Risk standard, about 25 lines of prose. It depends on ENG-125, which in turn depends on ENG-124. It has six criteria; criterion 3 is now tagged `(respec 2)`. The criteria cover:
- the record keyed by break in the implementer and acceptance-test agents;
- one checked unit, worded the same in all three agents;
- review's blocking `test` finding for each unmatched item, and which reports make up the record;
- no stale statements elsewhere;
- the existing tests still pass;
- no invariant regressions.

## Gap folded in (spec-gate-4)

1. **Which implementer report is the record.** I applied the gate's proposed fix. Review now reads every implementer report of the ticket (`$PROJECT_DIR/reports/<id>-implementer-<n>.md`). An item counts as matched when any of those reports has a failing break for it. A break recorded before a later edit of that item's test, or of the code it was run against, does not count. In delta mode, the newest implementer report must hold the breaks for the delta's items. This is in Scope's review bullet and criterion 3 (respec 2). It is recorded in `## Re-spec 2 - 2026-11-21`.

Note: the ticket file already held this fold-in when I started (its mtime is after spec-gate-4, with no report for that run). I checked it against the gap, and it matches the proposed fix.

## Lint fix

ticket-lint first returned rc=1 under the new Invariants rule. `Merging stays gated` and `Plugin paths stay portable` were missing, and both have Paths matching `agents/**`. I added both to the Invariants field, each with the reason it applies. After that, lint gives rc=0 with no errors or warnings.

## Other

- Diagrams: none (the "no diagram required" line).
- Open questions: none.
- Overlap: ENG-124 and ENG-125 edit the same paragraphs in place. ENG-129 is stacked on them and reads their end state from their Scope.
- Spec checklist: skipped because the ticket is `standard`, so spec-gate runs on it.
- No scratch checkout was used.

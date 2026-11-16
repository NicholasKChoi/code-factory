# ENG-044 ticket re-spec 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-044-stacked-sync-lower-rework-copies.md (lint clean)

## Summary

"Cover the stacked sync where both origin branches moved and carry local-only commits": a Chore in `scripts`, about 40 LOC (a few sentences in commands/manage.md Batch gate step 2; the rest is tests), no dependencies, Risk standard, On merge none. It adds a three-sub-case acceptance test in tests/acceptance/test_checkout.py: identical copy, copy with only different context, and conflicting copy. Before step 2, the test asserts that the copy is in the upper's `git cherry` `+` list, that both syncs print `updated`, and that each own-commit list is unchanged. After step 2, it asserts the fixed outcomes: the copy is dropped in the first two sub-cases, and the rebase exits non-zero and aborts cleanly in the third. The ticket also adds an abort-and-stop rule to step 2 for a conflicting `rebase --onto`, matching the existing stop for a non-zero `checkout.sh fetch`, plus a CHANGELOG entry and an agreement check against agents/rebase.md and the rest of manage.md.

## How each finding was folded in

1. Premise (step 1 already stops the differing case). The gate's argument assumes the copy starts out patch-identical to the lower commit. Step 1 compares each task's list only with that same task's pre-call list, never across tasks. So an upper copy whose patch-id differs from the start, or a lower rework amended after the upper copied it, passes step 1. Context now says this. I checked it with a read-only prototype that used the real `checkout.sh` at origin/main 4e8a59d with git 2.43.0: both syncs printed `updated` and the copy was in the `+` list. The original premise that "a differing patch-id copy is kept as a duplicate" was wrong. git drops it as "patch contents already upstream" when only the context differs. Only a copy that changes the same lines differently conflicts.
2. Step 2 rule. I dropped the "own commits only" check, which had no workable definition. In its place, step 2 gets a conflict rule: run `rebase --abort`, the branch returns to its pre-rebase tip, simplify stops, and it reports the branch and the commit that did not apply. The batch then stops, its tasks stay `tested`, nothing is pushed, and the cause goes under Needs you. A differing copy that applies cleanly is out of scope, and the ticket says so.
3. AC 2 outcome. Each sub-case's outcome is now fixed from the prototype: no copy above the lower branch for identical and context, and a non-zero exit with the tip restored after the abort for conflict.
4. Test setup. The ticket now gives a construction that passes `guard_replay`: cherry-pick the lower rework into the upper after `checkout.sh fetch`, then move both origin branches. Rebasing the upper locally would break its descent from its previous origin tip and lead to exit 4. The data-precondition asserts come first, as the gate asked.
Note: AC 5 now names agents/rebase.md.

## Diagrams

A flowchart (crosses components: the manager's Batch gate and checkout.sh), updated to show the drop and conflict paths.

## Open questions

none

## Overlap

None found. The Out of scope items (the Step 4 re-check message, and the own-commit check for agents' own `checkout.sh task` calls) are separate backlog items.

## Housekeeping

The scratch checkout ticket-ENG-044 was created and removed. Prototype files are in /tmp/eng044-exp (outside the repo).

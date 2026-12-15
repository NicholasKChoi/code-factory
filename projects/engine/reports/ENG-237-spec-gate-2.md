# ENG-237 spec-gate report 2

Read at origin/main. Lint: no errors; 20 sibling-overlap warnings and one review-only warning (criterion 4, doc and prompt text, may stay reviewer-confirmed).

## Notes

- Cause is correct: `scripts/rebase.sh` line 223 refuses `row_milestone != none`; `ForkTest.test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed` pins the `milestone` row; the stack check (open PR based on the child) exists in fork form. Items 1, 3 to 5, 8 to 13, 15 and 16 hold: the force-push gate is the script's row check and merge-state check, and criteria 1 to 3 name tests that fail when it breaks.
- ENG-234 and ENG-237 are ordered by Depends on; ENG-234's Out of scope names this ticket's change, so no throwaway work.
- The "A milestone PR aborted on a conflict takes the `(rebase)` rework path" sentence is prompt prose with no test. The script outputs the same exit 3, so the decision is not new code; acceptable.

## Spec gaps

- Scope manage.md sites - the step 0.4 sentence (`mergeStateStatus` `UNKNOWN` for an open PR "whose row is `milestone=none` and `in_review`", manage.md around line 1235) restates the Behind PRs selection but is not in the site list. An implementer would leave it, so a milestone PR reading `UNKNOWN` would not hold `lastBaseSha` back and would never be re-read for rebasing. Fix: add step 0.4's UNKNOWN rule to the listed sites. [mechanical]
- Scope rebase.sh header - only the line 39 description of the check is named. The header's first lines (line 2, "or one standalone open PR onto the base it fell behind") make the same standalone-only claim. Fix: Scope also names that opening sentence of `scripts/rebase.sh`. [mechanical]
- Dependencies and parallel conflicts - ENG-236 (depends on ENG-234, not on this ticket) edits the same `manage.md` step 0.5, `docs/guide.md`, `README.md`, `scripts/allow.sh`, and `tests/acceptance/test_load_budget.py`. ENG-233 also edits the load budget test, and both tickets lower `MANAGE_LIMIT`. Run in parallel they conflict on the same lines and on the one constant. Fix: set an order in TASK-GRAPH (ENG-237 after ENG-236, or the reverse), and have each lower `MANAGE_LIMIT` to the file's size at its own base so ordering does not matter.

## Verdict

verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2

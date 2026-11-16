# ENG-046 spec gate, round 1

**Verdict**: NEEDS_SPEC

## Gaps

1. Scope / criteria (correct as written) - The discriminator "`prev` non-empty and equals current `origin/<branch>`" does not mean "origin did not move, local rewrite". The existing test `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed` (tests/acceptance/test_checkout.py, around line 884) is the counterexample.
   - Origin moved in an earlier, stopped call, so the checkout now holds the moved tip.
   - On the next call `prev` equals `origin/eng-1`, and the local commit made on the older tip is not above it.
   - With the ticket's rule this case gets the new "origin did not move ... rewritten locally" message. That is wrong here, because the cause is a local commit on the old tip with origin moved earlier.
   - The same case also fails the ticket's own rule that pre-existing tests keep their assertions. `assert_guard_stop` expects the origin-moved wording.
   - An implementer must guess whether to change that test or special-case it.
   - Proposed fix: state which condition separates the cases and what the third case (`prev` equals origin, local commits simply not above it) says.
     - Either narrow the new message to branches whose history was rewritten, for example the branch tip is not a descendant of `prev` and the old tip is not reachable from it. This still has to treat the repeat-call test as origin-moved.
     - Or give the `prev == origin` stop a neutral message that covers both causes, and say the repeat-call test keeps its assertion.
   - Then add a criterion that the repeat-call case still reads with its present wording, or state its new wording as required content.
   - A rewrite that still has the old commits reachable, such as a rebase leaving a reflog trail, cannot be told apart from a local commit on an old tip by ancestry alone. The ticket must name the observable the decision uses.

2. Criterion 2 - It lists only the squash-merged and empty-`prev` cases as "still present message". It omits the repeat-call case, the one that conflicts with the new rule (gap 1). Add it to the list once the rule is fixed.

## Notes

- Everything else checks out at origin/main.
  - `guard_replay`, `decide_reconcile`, the `task` usage header (around line 81), and manage.md Batch gate steps 1 and 4 (lines 769, 780, 889) exist and match the ticket's quotes.
  - Invariant, risk (standard), size, diagrams, On merge, and the unverified-assumptions field are fine.
- The owner open question is non-blocking: it is a separate ticket and the exit-4 behaviour is stated for now.
- Criterion 5 is a doc-wording search, which is acceptable.

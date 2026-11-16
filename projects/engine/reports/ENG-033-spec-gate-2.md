# ENG-033 spec-gate 2

**Verdict: NEEDS_SPEC**

Read at origin/main (commands/manage.md Batch gate, lines 753-815) and the ENG-031 ticket (no branch exists, so the ticket is the only source of its end state). Gate-1 gaps 1 (Depends on), 3 (file scope), 4 (CHANGELOG), 5 (widened search criterion) and 6 (human-stop clause) are closed. Gap 2 (ordering and reconciling ENG-031) is closed only in part: see gaps 1 and 2 below.

## Gaps

1. **Scope, Relation to ENG-031, criterion 3 - quotes ENG-031 wording that ENG-031 does not contain.** The ticket says ENG-031's step 1 says a dependency is satisfied "or it is skipped for that reason", and orders the implementer to remove that alternative. ENG-031's re-specced Scope has no such clause. Its base-only rule lists only a dependency row that is `in_review` or `awaiting_merge` with an open PR and tip equal to the recorded head. So the reconcile bullet removes nothing, and criterion 3 already holds once ENG-031 is built. That is a criterion no setup can fail. An implementer would either invent an edit or ask which sentence is meant. Proposed fix: drop the "Reconcile ENG-031's clause" bullet and the quote in Context. Replace criterion 3 with a rule that still holds: "Step 1 treats a `tested` row as satisfying a dependency only when that row is in the batch (a candidate not skipped). A same-head `tested` dependency is handled only by the skip's status change, never by a separate dependency alternative." If the owner wants ENG-031 to carry the skipped alternative and have ENG-033 delete it, say so in ENG-031 instead.

2. **Scope, Order within step 1, Out of scope - a stack of same-head tasks leaves the upper task `tested`.** Take L (lower) and U (upper), both `tested`, both with tip equal to the recorded head. The ticket says the skip is decided bottom-up, L becomes `in_review`, and then U's dependencies are checked "per ENG-031's base-only rule". ENG-031 grants base-only only when the `tested` task is itself an update (tip differs). U is not an update, so L does not satisfy U. Out of scope then says a same-head task whose dependencies are unsatisfied "is not a batch candidate and stays as today", so U stays `tested` forever. That is the bug this ticket fixes, and it contradicts the "All skipped" bullet. An implementer would have to guess how U's dependency on a skipped L is evaluated. Proposed fix: state that, for the skip decision only, a dependency counts as satisfied when it is `integrated`, is a `tested` candidate of the same batch, or is `in_review` or `awaiting_merge` with an open PR and tip equal to the recorded head (no update requirement). This keeps ENG-031's stricter rule for putting a task into a batch. Add a criterion: L and U both same-head `tested` gives both `in_review`, no gate agent runs. Narrow the Out of scope clause to a same-head task with a dependency in any other state.

3. **Acceptance criterion 2 - depends on gap 2's rule, and its scenario is only one of the cases.** It is fine as written for the mixed case. After gap 2 is fixed, keep it and add the both-same-head case above, so the two together fix the order.

## Checked and fine

- Skip sentence (line 759) and the restatement after step 5, step 4's "the tasks stay `tested`" and non-fast-forward clauses all exist at the base and match the quoted text. At origin/main the only skip statements are in manage.md's Batch gate. Lines 420, 617, 623 and 668 need no change.
- The recorded-head fill ("Recorded PR head") is read from `gh pr view` before step 1 decides, so a skipped task with an absent `headSha` is covered. This needs no edit.
- Risk `high` matches the state-machine trigger. A diagram is present. `On merge: none` is correct. There are no open questions, and `Unverified assumptions: none` is right for prose-only edits. Invariants "Rules agree across agents" and "Merging stays gated" are named, and nothing is opened or merged.
- No throwaway overlap with another open ticket other than ENG-031, which is a declared dependency.

## Notes

- TASK-GRAPH.md still lists ENG-031 as `needs_spec`. ENG-033 cannot start until ENG-031 is integrated or its branch exists.

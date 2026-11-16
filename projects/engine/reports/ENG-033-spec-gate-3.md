# ENG-033 spec-gate 3

**Verdict: NEEDS_SPEC** (one narrow gap)

Read origin/main commands/manage.md Batch gate (lines 753-815) and the ENG-031 ticket (no ENG-031 branch exists; the ticket is its only end-state source). Re-spec 2 closes both gate-2 gaps: no quote of a nonexistent ENG-031 clause remains, and the same-head stack (L and U both same-head) now has a skip-only dependency rule that admits it.

## Gaps

1. **Scope "No `tested` out-of-batch dependency" bullet and acceptance criterion 5 - "candidate of the same batch" conflicts with ENG-031's "in the batch" for membership.**
   - The bullet says step 1 treats a `tested` row as satisfying a dependency only when it "is a candidate of the same batch". ENG-031's membership rule says a dependency is satisfied when it is "in the batch or `integrated`". A `tested` candidate of the same group that is itself left unbatched (its own dependency unsatisfied) is a "candidate" but not "in the batch". Read as applying to membership, the bullet loosens ENG-031's rule, which the ticket says it must not change. Read as applying to the skip only, it duplicates the skip bullet.
   - Criterion 5 ("update task whose dependency is a `tested` row outside the candidate batch yields no batch") already holds once ENG-031 is built, so this ticket's change cannot make it fail.
   - The implementer has to guess which rule the bullet edits.
   - Proposed fix: delete the bullet and criterion 5. In the skip bullet, define "candidate" once: any `tested` task of the same standalone or milestone group. State that membership keeps ENG-031's "in the batch or `integrated`" and the candidate wording applies to the skip decision only. If a membership criterion is kept, tie it to ENG-031's wording ("a `tested` dependency that is not in the batch leaves an update task unbatched").

## Checked and fine

- The quoted text exists at the base: step 1 ("and is skipped when the two are equal"), the sentence after step 5, step 4's "the tasks stay `tested` and nothing is pushed" clause, and the non-fast-forward clause.
- The recorded-head fill happens before step 1 decides, so a skipped task with an absent `headSha` is covered.
- `next` step 2's checks (lines 617 and 623) and the gate-table row at line 420 stay true. Run step 5 (line 668) is ENG-031's edit, not this ticket's.
- Criteria 1, 3, 4 and 6 to 11 are readings of prose against named scenarios. They can fail, and none pins a stale number.
- Risk `high` matches the state-machine trigger. The diagram is present. `On merge: none`, `Unverified assumptions: none` and no open questions are right for a prose-only change. Invariants are named and not contradicted. Depends on ENG-031 is stated. The LOC estimate is under the limit.
- Open-stack consequence of the skip rule (note, not a gap): a same-head U above an update L that is pushed in the batch becomes `in_review` at once. The existing rule "rebase open PRs above a pushed branch outside the batch" then covers U, because U has left the batch. The ticket need not change anything, but the implementer should not exclude U from that rule.

## Notes

- ENG-034 (also Depends on ENG-031, `needs_spec`) probably edits the same step 4 human-stop and non-fast-forward clauses as this ticket. That is a merge-order concern, not throwaway work. The manager should sequence the two.
- TASK-GRAPH shows ENG-031 `in_progress` with no tip. ENG-033 cannot start until ENG-031 is integrated or its branch exists.

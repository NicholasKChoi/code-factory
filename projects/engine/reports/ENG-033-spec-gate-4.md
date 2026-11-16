# ENG-033 spec-gate 4

**Verdict: READY**

Read at the ENG-031 branch tip 341ba91 (task checkout eng-031-stacked-rework-batching), commands/manage.md Batch gate (lines 754-832).

## Gate-3 gap closed
- Re-spec 3 deletes the "No tested out-of-batch dependency" bullet and its criterion. "Candidate" is defined once, for the skip decision only. Membership keeps ENG-031's wording, which exists at the tip (line 761: "satisfied when it is in the batch or `integrated`"; base-only rule follows). No contradiction remains.

## Checked
- Quoted text exists at the ENG-031 tip. The skip clause is at line 760. The restatement "Skip a task whose open PR's recorded head equals its branch tip (step 1)" is at line 822. Step 4's "the tasks stay `tested` and nothing is pushed" clause is at lines 810-811, and the non-fast-forward clause at 811-815.
- ENG-031's step 1 keeps the skip rule unchanged and has no dependency alternative for a skipped task, as the ticket says.
- Step 4 at the tip already has "rebase open PRs above a moved branch outside the batch" (lines 808-809). The new criterion on a skipped task above a pushed update therefore rests on existing text, and the "do not exclude skipped tasks" instruction is clear.
- The recorded-head fill happens before step 1 decides (lines 829-831), so a skipped task with an absent headSha is covered.
- The criteria are readings of prose against named scenarios. None pins a stale count or a code identifier. The diagram, Risk `high`, Invariants, `On merge: none`, Unverified assumptions `none`, the LOC estimate and Depends on are consistent. The open questions are empty.

## Notes
- ENG-031 is `needs_review` and not integrated. Step 1 could still change in review, so the implementer should rebase onto ENG-031's final text. Quote its wording at that point rather than the tip read here.
- ENG-034 (Depends on ENG-031 and ENG-033) edits the same step 4 clauses. The manager should sequence ENG-033 before ENG-034.
- Residual loop: a same-head task whose dependency is in a state the skip rule does not accept stays `tested`, and `next` step 2 keeps re-entering `run` for it. The ticket lists this as out of scope, and today's behavior is unchanged.

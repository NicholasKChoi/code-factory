# ENG-033 ticket report 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-033-tested-same-head-in-review.md

## Summary

ENG-033 "Return a tested task to in_review when its tip equals its PR's recorded head" (Bug, component commands, Milestone none, Risk high, about 20 prose lines in commands/manage.md Batch gate plus CHANGELOG.md, Depends on ENG-031). This re-spec applies spec-gate-3's narrow fix:
- Deleted the "No `tested` out-of-batch dependency" Scope bullet and its acceptance criterion, which was old criterion 5.
- The skip bullet now defines "candidate" once, for the skip decision only. A candidate is any `tested` task of the same standalone or milestone group, whether it ends up batched, skipped, or unbatched.
- The skip bullet now says batch membership keeps ENG-031's wording ("in the batch or `integrated`", plus its base-only rule).
- Folded in the non-blocking note as a new Scope line and a `(respec 3)` criterion. Take a same-head upper task above an update lower task that is pushed in the batch. The upper task becomes `in_review` in step 1. Step 4's existing rule to "rebase open PRs above a moved branch outside the batch" then covers it, and so does the same rebase in the non-fast-forward clause. That rule must not change, and it must not exclude skipped tasks. I checked that the rule is in origin/main commands/manage.md step 4.

Small wording changes:
- Out of scope now says "a `tested` task of another standalone or milestone group" instead of "outside the candidate batch".
- The diagram label uses the new candidate definition.
- The "All skipped" bullet says "every `tested` task of the group".
- Context line 30 no longer says "candidate".
- Criterion 2 is updated and tagged `(respec 3)`.

I appended a "Re-spec 3 - 2026-11-15" section. ticket-lint passes (exit 0).

## Diagrams

The state diagram is kept. Only the dependency wording on its label was updated.

## Open questions

none

## Overlap

No new overlap. Spec-gate-3 already noted that ENG-034 probably edits the same step 4 human-stop and non-fast-forward clauses, so the manager should sequence ENG-033 and ENG-034. ENG-033 cannot start until ENG-031 is integrated or has a branch.

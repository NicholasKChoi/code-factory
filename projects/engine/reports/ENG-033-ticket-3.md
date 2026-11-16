# ENG-033 ticket 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-033-tested-same-head-in-review.md

## Summary

"Return a tested task to in_review when its tip equals its PR's recorded head". Component commands, Bug, Risk high, about 20 prose lines (commands/manage.md Batch gate step 1, step 4's human-stop and non-fast-forward clauses, the skip sentence after step 5, CHANGELOG.md). Depends on ENG-031 (now READY; its current ticket read). Both blocking gaps of ENG-033-spec-gate-2 are folded in with the gate's proposed fixes:

1. Dropped the "Reconcile ENG-031's clause" bullet and the quote of "or it is skipped for that reason" (ENG-031's ticket has no such clause). Context's "Relation to ENG-031" now describes ENG-031's actual end state. The old criterion 3 is replaced by a (respec 2) rule that a reading can fail: step 1 treats a `tested` row as satisfying a dependency only when it is a candidate of the same batch. An update task whose dependency is a `tested` row outside the candidate batch gets no batch.
2. Added a skip-only dependency rule. A same-head task is skipped when each dependency is `integrated`, a `tested` candidate of the same batch, or `in_review`/`awaiting_merge` with an open PR and tip equal to its recorded head. The skipped task itself has no update requirement. ENG-031's rule still decides batch membership. New (respec 2) criteria: both-same-head L and U give both `in_review` and no gate agent runs; a same-head task with a `rework` dependency stays `tested`. Out of scope is narrowed to dependencies in states the skip rule does not accept.

The mixed-case ordering criterion (lower same-head, upper update) is kept. Re-spec 2 history section added; tags are `(respec 2)`.

Criteria covered: status change on skip, skip dependency rule, bottom-up order (mixed and both-same-head scenarios), no out-of-batch `tested` dependency, all-skipped runs no agents, human-stop covers members only, doc search agreement, section-scoped diff, lint/unit/CHANGELOG, invariants.

Checks run: `git grep` at origin/main over commands/agents/pipelines/references for the skip and "stay(s) `tested`" statements found only manage.md Batch gate step 1, step 4's human-stop clause, and the sentence after step 5. This matches Scope. ticket-lint: no errors.

## Diagrams

A state diagram. It has the new `tested -> in_review` skip transition with the skip dependency rule, the unchanged push transition, and the human-stop clarified to cover batch members only.

## Open questions

none

## Overlap

Only ENG-031, which is a declared dependency. This ticket no longer edits ENG-031's membership rule. It adds a separate rule that applies only to the skip decision.

## Checkouts

No scratch checkout was made.

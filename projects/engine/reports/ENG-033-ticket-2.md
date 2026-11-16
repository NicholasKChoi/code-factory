# ENG-033 ticket 2 (re-spec 1)

**Ticket**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-033-tested-same-head-in-review.md
**Lint**: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-033 "Return a tested task to in_review when its tip equals its PR's recorded head". Bug, component commands, standalone, risk high, about 20 prose lines (manage.md Batch gate step 1, step 4's human-stop clauses, the restatement after step 5, plus a CHANGELOG entry). Depends on: ENG-031. Scope reads step 1 at ENG-031's end state. Nine criteria cover these points:
- the skip sets `in_review` with no push and no agent;
- the status change happens bottom-up, before dependents are checked, with a scenario reading;
- ENG-031's skipped-dependency alternative is removed;
- a batch where every task is skipped runs nothing;
- the human-stop clauses apply to batch members only;
- a doc search across `commands/`, `agents/`, `pipelines/`, `references/`;
- a manage.md diff limited to the Batch gate unless a grep hit elsewhere needs a hunk;
- lint, unit and CHANGELOG;
- invariants.

## How each spec-gate-1 gap was folded in

1. Depends on: set to ENG-031. Scope builds on step 1 as ENG-031 leaves it.
2. ENG-031 interaction: the skip's status change happens for a task before step 1 checks the dependencies of the tasks that depend on it. The dependent then sees an `in_review` dependency with an unchanged tip, and ENG-031's base-only rule covers it. ENG-031's "or it is skipped for that reason" alternative is redundant after this change, so ENG-033 removes it, in whatever form ENG-031's end state gives it. One criterion checks the removal. Another reads the prose against the scenario: lower task same-head, upper task reworked.
3. Scope contradiction: the file scope is now the manage.md Batch gate, plus any file the grep finds untrue, plus CHANGELOG.md. The diff criterion now says "no manage.md hunk outside the Batch gate unless a grep hit requires it, named in the report".
4. CHANGELOG, lint and unit: added a Scope bullet and a criterion (both commands exist in REPO.md).
5. Criterion 3 widened: it is now a doc-wording search across `commands/`, `agents/`, `pipelines/`, `references/`. At the base the only skip statements are in the manage.md Batch gate (step 1, and the sentence after step 5). Scope names two statements that stay true and are not edited: the gate table row and the `next` step 2 pending-batch checks.
6. Partial skip with a human-stop: step 4's "the tasks stay `tested`" clause and its non-fast-forward clause are reworded to cover batch members only.
- Note on babysit: Scope now names the rules involved. Step 4 and Mode `drive` start babysitting only for opened or updated PRs. Mode `babysit <PR>` still applies to the skipped task's PR. The status change starts no babysitter.

Narrowing choice: the status change applies only to a same-head `tested` task that is a batch candidate, meaning its own dependencies are satisfied under step 1. A same-head task whose own dependencies are not satisfied stays as it is today. That case is listed as out of scope.

## Diagrams

A state diagram with three transitions:
- new: `tested` to `in_review` in step 1;
- unchanged: `tested` to `in_review` on a tech-lead push;
- clarified: `tested` stays `tested` on a human-stop, for batch members only.

## Open questions

none

## Overlap

ENG-031 edits the same step 1 and, as currently written, says "the skip rule for an unchanged tip stays as they are". ENG-033 depends on ENG-031 and removes ENG-031's "or it is skipped for that reason" clause. If ENG-031's re-spec drops that clause or moves the base-only rule, ENG-033's "Reconcile ENG-031's clause" bullet still holds, because it is written as a rule ("no statement treats a `tested` row as a satisfied out-of-batch dependency"). An alternative is to fold that one clause removal into ENG-031's re-spec. The ENG-031 ticket was not modified when last read.

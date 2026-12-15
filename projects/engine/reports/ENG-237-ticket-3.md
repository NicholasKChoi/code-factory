# ENG-237 ticket report 3 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md

## Summary

"Rebase a milestone PR that fell behind or conflicts with the base". Bug, component scripts, Milestone none, Risk high, about 5 business-logic lines (the `scripts/rebase.sh` fork-form row check) plus prose and test rows. Depends on: ENG-234, ENG-236, ENG-224, ENG-225, ENG-226, ENG-227, ENG-228, ENG-233. Criteria cover: the fork-form push of an `in_review` milestone row (regression test in `ForkTest`); milestone rows refused under the same conditions as standalone rows; exit 3 reported the same way; prose and header comments updated (review-read); and the load budget.

I read everything at origin/main 1da0579. ENG-234 and ENG-236 are not integrated yet. Scope describes their end state from their tickets (ENG-236 as it stands before its parallel re-spec).

## Findings folded in (spec-gate report 2)

- [mechanical] Step 0.4 `UNKNOWN` rule: added to the `manage.md` site list and to criterion 4. The pattern search over `manage.md` also showed two site labels in the old ticket were wrong, and both are fixed. The `Otherwise: run` bullet is in Mode `next`, not `run` step 0.2. The "exit-handling paragraph" is the context-check paragraph under Files. The search found no other milestone-only base-behind site; lines 1141, 1142, 1432, 1463 and 1488 belong to ENG-234's open-PR pass and merge retry.
- [mechanical] `rebase.sh` header: Scope now names the opening sentence and the step 3 fork-form description. The pattern search over `agents/`, `commands/`, `docs/`, `README.md` and the script headers also found the `commands/upgrade.md` `rebase.sh` denial bullet and the `scripts/pass-context.sh` header ("a standalone PR behind the base"). Both are added to Scope and criterion 4.
- Ordering and `MANAGE_LIMIT`:
  - Depends on now holds ENG-236 (as the launch asked) and ENG-234.
  - It also holds every open M5 ticket whose Scope edits `commands/manage.md` or `docs/guide.md`: ENG-224, ENG-225, ENG-226, ENG-227, ENG-228. ENG-223 and ENG-222 are integrated.
  - It also holds ENG-233, the standalone guide.md subsection that already depends on all of those.
  - ENG-235 edits only `agents/babysitter.md`, so it is not added. ENG-229 edits only the lint.
  - The budget rule now says: stay at or under `MANAGE_LIMIT` as it stands at the task's base, and when the file shrinks, set the constant to the file's end-state size at this ticket's own base. It is never raised. Criterion 5 is tagged `(respec 1)`.
  - Scope states that ENG-236's `merge.sh refresh` selection in step 0.5 keeps `milestone=none`.

## Diagrams

The core control-loop flowchart (read, act, record) is kept. It now also shows the step 0.4 `UNKNOWN` hold-back.

## Open questions

none

## Overlap

- With ENG-234 and ENG-236 (same `manage.md` step 0.5, Rebases, guide.md, README.md, allow.sh, load budget test): ordered by Depends on. Neither ticket's work is thrown away. ENG-234's Out of scope names this ticket's change, and ENG-236 keeps its refresh selection standalone.
- With the M5 tickets and ENG-233: ordered by Depends on.

If the manager would rather run this before the M5 tickets, the only shared lines are in different sections of `manage.md` and `docs/guide.md`. It would then need to drop those Depends on entries and accept the sibling-overlap warnings.

## Lint

The ticket-lint run with `--graph` and `--spec` against origin/main reports no errors and one warning:
- `review-only` on criterion 4. It stands: that criterion covers prompt, doc and header-comment text that no test can run, and the decision itself is tested in `rebase.sh` (criteria 1 to 3).
- The earlier sibling-overlap warnings are gone now that Depends on covers those tickets.

Risk is high, so spec-gate runs the item self-check. I did no scratch checkout, so none needs removing.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-237-rebase-conflicting-milestone-prs.md
risk: high
questions: 0

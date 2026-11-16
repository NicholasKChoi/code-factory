# ENG-033 spec-gate 1

**Verdict: NEEDS_SPEC**

Checked against origin/main (commands/manage.md Batch gate, lines ~755-812, and the pending-batch rules at 617, 623, 668). ENG-031 is a draft with no branch, so I read its ticket only.

## Gaps

1. **Depends on / Scope** - The ticket header says `Depends on: none`, but the TASK-GRAPH row has dependsOn ENG-031. Scope also admits that ENG-031 edits the same step 1. The two disagree, so an implementer cannot tell whether to build on ENG-031's wording or on today's. Proposed fix: set `Depends on: ENG-031` and have Scope read step 1 as ENG-031 leaves it. (If ENG-031 merges first, the line numbers and the skip wording change.)

2. **Interaction with ENG-031 (No throwaway work, Contracts)** - ENG-031 makes a lower task "satisfied as base only" when its row is `in_review` or `awaiting_merge` and its tip equals the recorded head, "or it is skipped for that reason". That is exactly the skip ENG-033 changes. ENG-033 sets that task `in_review` at once, so ENG-031's "or it is skipped" alternative becomes redundant or contradictory: after ENG-033 the skipped task is already `in_review`. The ticket does not say in what order step 1 evaluates the skip, the status change and the base-only dependency check. If step 1 runs the dependency check before the status change, the upper task may or may not be batched. Proposed fix: state that the status change happens when step 1 skips the task, before it checks other tasks' dependencies. Also name which of ENG-031's sentences ("or it is skipped for that reason") ENG-033 reconciles. Alternatively, merge the two tickets.

3. **Scope contradicts itself** - The opening line says "Edit only `commands/manage.md`", but the third bullet says to grep and fix `commands/`, `agents/`, `pipelines/` and `references/`. Criterion 4 confines the edit to the skip sentences, yet the second bullet requires a new all-skipped statement. Proposed fix: say "edit `commands/manage.md` Batch gate, plus any other file the grep finds untrue". Word criterion 4 as "no hunk outside Batch gate unless a grep hit elsewhere requires it".

4. **CHANGELOG missing** - The repo's CLAUDE.md requires an `## Unreleased` entry for each change. Scope and the criteria do not mention one, while ENG-030, 031 and 032 do. Proposed fix: add a Scope bullet and a criterion for the CHANGELOG entry. Also add `commands.lint` and `commands.unit` passing, as ENG-031 does, if those commands exist.

5. **Criterion 3 scope** - "Every other statement of the skip rule in manage.md" is narrower than the Scope grep, which covers `agents/` and the other directories. At the base I found no other statement outside manage.md. Lines 420, 617, 623 and 668 only say "a `tested` batch is pending", which the fix already makes true. Proposed fix: widen the criterion to "a grep of `commands/`, `agents/`, `pipelines/`, `references/` finds no statement that leaves a skipped task `tested`". This is a doc-wording search, which is allowed.

6. **Unspecified detail: a partial skip** - What happens to a skipped task when the same batch's other tasks hit a tech-lead human-stop? The skipped task is already `in_review`. This is probably fine, but the ticket should say so, since step 4's human-stop text says "the tasks stay `tested`". Add one clause: skipped tasks are not part of that stop.

## Notes

- Babysitting for a task moved to `in_review` this way is left unchanged. That is acceptable, but the ticket should name the rule it relies on (manage.md `babysit` mode / Batch gate step 4). Otherwise the "existing rules" cannot be located.
- Risk `high` is correct (a status transition in the Batch gate). The diagram is present and shows the added transition.
- The step 1 recorded-head fill (`gh pr view`) is correctly kept out of scope.

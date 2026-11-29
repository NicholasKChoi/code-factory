# ENG-198 spec gate 2

Read at `origin/eng-184-rebase-above-hand-merged-pr` (tip 7d5c8ed), the Depends-on branch. `ticket-lint.py` printed no errors or warnings.

## Checked, no gap

- Grounding (1): every named section and file exists at the ENG-184 tip. The quoted sentences match the code: "launches no rebase agent on any exit", "A conflict (3) stays with the owner", and the last Rebases paragraph about an aborted branch.
- Criteria (2): the change is prose-only, so reviewer-confirmed text criteria are allowed. The wording-search criterion is over docs. `tests/acceptance/test_rebase.py` is unaffected because `rebase.sh` is unchanged.
- Open questions (3) and decisions (8): none.
- Contracts and dependencies (5, 6): ENG-184 edits the same Rebases section and is declared. The size estimate is fine.
- Rule exceptions (17): the ticket lists the statements of the "implementer never rebases or force-pushes an open-PR branch" rule. These are manage.md Rework in place (Rebase kind), the Rebases last paragraph, and implementer.md. I searched `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/`. `agents/tech-lead.md` lines 103 and 119 say "only the rebase step force-pushes", which stays true. No other statement is left out.
- Risk (10): no `criticalPaths` or `strongModelTriggers` item applies, so `standard` holds. Item 16 applies to `high` risk only.
- Other items (4, 7, 9, 12, 14, 15): no gap. The diagram is present. `On merge` is `none`. The ticket adds no validator or throwaway code.

## Notes

- `commands/manage.md` Rework in place, Rebase kind: the opening sentence ("caused only by rebasing onto a sibling ...") and the sentence "A branch with an open PR that only fell behind the base or a sibling goes through Rebases, never to an implementer" both need rewording. Scope says "update them", which covers this, but the implementer should edit both sentences, not only the last one.
- The babysitting-step paragraph ("nor does base-behind") stays true, because the row stays `in_review`.

## Spec gaps

- Docs (item 11) - `docs/guide.md:286`, the agents table row for `rebase`, says it "finishes a stack rebase that `scripts/rebase.sh` stopped (a conflict or a base mismatch) or could not run". It becomes untrue once the agent also resolves a standalone base-behind conflict. Scope names only the `PR` row at line 150, so an implementer would leave this row stale. Fix: add `docs/guide.md` line 286, the `rebase` row of the agents table, to Scope, updated to also cover a standalone PR's base-behind conflict, and add that row to the criterion that checks the guide `PR` row and the agent `description`. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

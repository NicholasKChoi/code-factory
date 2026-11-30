# ENG-198 spec gate 4

Read at `origin/eng-184-rebase-above-hand-merged-pr` (tip 7d5c8ed), the Depends-on branch. `ticket-lint.py` printed no errors or warnings. The gap from gate 2 (guide agents-table `rebase` row) is now in Scope and in the docs criterion.

## Checked, no gap

- Grounding (1) and correctness (13): the quoted sentences match the ENG-184 tip. They are "launches no rebase agent on any exit" (manage.md 1702-1703), "A conflict (3) stays with the owner" (1712), and the last Rebases paragraph (1732-1733). The Rework in place Rebase kind sits at 839-846, and guide.md lines 150 and 286 are as described.
- Criteria (2): the change is prose only, so reviewer-confirmed text criteria are allowed. `test_rebase.py` is unaffected because `rebase.sh` does not change. No stale count or list.
- Open questions, decisions, contracts, dependencies, size, diagram, On merge, risk, input validation, unverified assumptions, hotspots, and rule exceptions (3 to 10, 12, 14 to 17): no gap. The `high`-only item 16 does not apply. The rule "implementer never rebases; only rebase.sh and the rebase agent force-push" is listed in all three of its statements. `agents/tech-lead.md` says "only the rebase step force-pushes", which stays true.

## Notes

- manage.md Rework in place, Rebase kind: the opening sentence ("caused only by rebasing onto a sibling") and the sentence "goes through Rebases, never to an implementer" both need rewording, not only the last one.

## Spec gaps

- Scope / Rework route (item 13) - `run` step 0.5 (manage.md 1062) and the Rebases intro (1642) apply the base-behind caller to "a standalone or docs PR". Per `pipelines/docs.md` lines 5 and 55, a docs row runs the docs agent in place of the implementer. Scope routes an aborted conflict to "implementer rework" and edits only `agents/implementer.md`. For an aborted docs-PR conflict, an implementer would guess between launching the implementer, launching the docs agent, and Needs you. Fix: state the route for a docs row. Either it stays under Needs you, with Scope and a criterion saying so, or the rework launches the docs agent and the merge step is added to `agents/docs.md`. Alternatively, restrict the new launch to standalone bug and chore rows and say what docs rows do on exit 3.

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

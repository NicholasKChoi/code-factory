# ENG-096 spec gate (report 2)

Verdict: READY

Checked against origin/main (fetched).

- Grounded scope: commands/manage.md `### Open-PR pass` step 5 ("Not qualified") exists and today says only "a candidate that does not qualify keeps its current state (a draft stays a draft, a ready PR stays ready)". Batch gate step 5 (Auto-merge) names "whose commit message preparation or merge fails". Auto-merge's preparation-failure bullet (keeps state, `merge-failed`), Failed merge, and Decline line all exist and match the ticket's description: a failed merge already ran `gh pr ready`, so the PR is ready and open.
- Criteria are observable (step 5 wording, no "keeps its current state" for a failed merge, diff limited to two files, CHANGELOG bullet). No search criterion over code. No test depends on this prose: grep of the repo finds only the CHANGELOG history line about "stays a draft".
- Open questions: none. Invariants named (Rules agree across agents; Merging stays gated) are the ones whose Paths cover commands/manage.md. No contradiction.
- Size: about 6 lines, prose only. Risk standard matches the graph row; no criticalPaths or strongModelTriggers touched (no script change).
- Docs: other statements in the pass (step 3 exit wording, opening paragraph about empty `maxMergeRisk` skipping steps 2 to 5, step 4) do not contradict the reworded step; Scope already allows fixing one if found. No other file restates step 5 (agents, references, README grep clean).
- No overlap: the Auto-merge section is explicitly out of scope; ENG-097 (scripts) does not touch the Open-PR pass.

Notes (non-blocking):
- Step 3 says an unqualified checks-evidence exit "means the PR does not qualify this pass"; a failed merge is not a checks outcome, so the implementer should keep step 5's wording on merge failure tied to Auto-merge (Failed merge) rather than step 3.
- Step 5's heading "Not qualified" may be renamed to cover declines; the ticket permits this under "reword".

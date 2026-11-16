# ENG-032 spec gate 3

**Verdict: READY**

Checked at origin/main and the branch tip fa21abd (task checkout `worktrees/eng-032-prune-merged-openprs`).

## Checks

- Grounded scope: run step 0.2 (Merges), step 0.4, "Recorded PR head", Auto-merge, and the babysit mode all exist in `commands/manage.md`. Step 0.4 at base reads "Update `checkpoint.json` (`lastBaseSha`, `openPRs`)". The branch diff adds the removal sentence to 0.4 and a no-refill sentence to Recorded PR head. Both match the ticket's description of the branch.
- Reconcile paths: Auto-merge says "reconcile the row per `run` step 0 (Merges)". The base tip has moved after a merge, so step 0.2 takes the full `gh pr list` branch and finds the PR merged. Babysit on GREEN says "merge the PR if it qualifies under Auto-merge", which reaches the same reconcile indirectly. The ticket states this chain correctly.
- Testable criteria: all are prose checks. Criterion 3 (0.4 states no removal rule) is a doc-wording search, which is allowed. No test or script reads `manage.md` or `openPRs`: `tests/` has only `manage.md` mentions in checkout and migration tests, none that assert this text. So criterion 8 holds.
- Other `openPRs` statements: `pipelines/milestone.md:61` (initial `{}`) is unaffected. No other doc in commands, pipelines, agents, references, or templates describes when entries are written. `migrations/006` is historical.
- Width: the Recorded PR head paragraph lines are 89 to 102 columns. The "about 100" rule is sound, and the branch's long added lines are what the rework fixes.
- Invariants: both named (Rules agree across agents, Merging stays gated) match their `Paths:`. The change touches no merge gating.
- Risk standard, LOC 6, no dependencies, `On merge: none`, no open questions, no diagram trigger, no unverified assumptions (prose only), no overlap with other tickets, no input validation.

## Notes (non-blocking)

- Criterion 2 says babysit's merge reaches the rule "through the step 0 (Merges) reference". Babysit does not cite step 0 itself. It reaches the rule through Auto-merge. The Scope bullet already says this ("Confirm no wording there contradicts it"), so no change is needed.
- Recorded PR head says "absent means unknown". After removal, absent also covers merged PRs. The open-PRs-only wording the ticket requires resolves this.

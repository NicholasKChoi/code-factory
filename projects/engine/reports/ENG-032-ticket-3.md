# ENG-032 ticket 3 (re-spec 2)

- File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-032-prune-merged-openprs.md
- ticket-lint: exit 0, no errors.

## Summary

"Prune merged PRs from checkpoint.json openPRs", Chore, component `commands`, Milestone none, Risk
standard, ~6 prose lines in `commands/manage.md` plus a CHANGELOG line, no dependencies. Re-spec 2 folds in
gap 1 of the first review (reports/ENG-032-review-1.md) with fix (a). The `openPRs` entry removal (with
`headSha` and `rerunTally`) moves from run step 0.4 to run step 0.2 (Merges), next to "Merged →
`integrated`". The Auto-merge reconcile ("reconcile the row per `run` step 0 (Merges)") and babysit's
merge on GREEN (which goes through Auto-merge) now get the removal from that step. Step 0.4 keeps its
base wording. The review's text findings are now criteria:
- The Recorded PR head sentence must not claim a merged PR "has no entry" before step 0.2 removes it.
  It keeps the rule that a merged PR's entry is never filled from `gh pr view`, and the lines it adds
  or rewraps must match the paragraph's width (about 100 columns).
- The CHANGELOG entry must name step 0.2 (Merges), not 0.4.

Criteria cover:
- the removal in step 0.2;
- all three merge paths reaching it;
- step 0.4 having no removal rule of its own;
- the Recorded PR head wording and width;
- no handling for PRs closed without merging;
- other doc statements agreeing, with the migration unchanged;
- the CHANGELOG entry;
- the change being prose only;
- invariants.

The changed criteria are tagged (respec 2). The "Merging stays gated" invariant was added to Invariants
because the change touches the Auto-merge passage's semantics.

The ticket notes that branch `eng-032-prune-merged-openprs` (tip fa21abd) exists and that rework
follows. Its no-refill rule and CHANGELOG entry stay in substance. The step 0.4 sentence moves to step
0.2, and the wording that claims too much is fixed.

## Verified at origin/main

- `commands/manage.md` Auto-merge says "reconcile the row per `run` step 0 (Merges)". Babysit says
  "On GREEN, merge the PR if it qualifies under Auto-merge". No other `gh pr merge` path exists in
  `commands/`, `pipelines/`, `agents/`, or `scripts/`: only `allow.sh` permission rules and `init.md`
  and `upgrade.md` permission text mention it.
- The only other `openPRs` mention is `pipelines/milestone.md` (initial `{}`), which needs no change.

## Diagrams

None (single component, prose only).

## Open questions

None. Defining "tracked PRs" (fix (b)) is listed as out of scope.

## Overlap

None found with open tickets.

# ENG-011 spec-gate 1

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Batch gate, Rebases, babysit), agents/tech-lead.md, agents/babysitter.md, agents/implementer.md, scripts/checkout.sh.

## Gaps

1. **Open questions - owner** - The one open question (rewrite the whole PR body on update, or append an "Updated after rework" note plus refreshed footer) decides main-path behavior. It sets tech-lead's update step, the PR body section, criterion 2 ("rewrites the PR body including the stack footer"), and what Auto-merge reads (the merge risk "as written in its body"). The Scope and criteria already assume rewrite, so the body states an undecided point as decided. An implementer would guess. Fix: owner answers. Recommend rewrite from the current diff, with the Summary/Reviewer guide/Merge risk regenerated and any text outside the tech-lead sections kept. Then delete the question and state the answer in Scope and criterion 2.

2. **Scope, Batch gate step 1 - "nothing new to push" test** - Scope tells the implementer to say how the manager decides "nothing new" from the "tip it recorded on the row versus the branch tip" but does not say which tip. `branchTip` is also updated on babysitter FIXED, which moves origin ahead of local. Without the rule the implementer must guess. Fix: state the property. A `tested` task with a PR is an update when its branch tip differs from the tip last known to be on the PR head (the PR head SHA the manager recorded at the last push or FIXED). Otherwise it is skipped.

3. **Scope, tech-lead stack footer - which PRs the footer lists** - "stack footer recomputed" for an update task does not say whether it lists only the batch or the whole open stack. An update batch may be one task with PRs above it that are not in the batch. Fix: the footer lists every open PR in the dependency stack from the graph rows, not just the batch.

4. **Acceptance criteria 3 and 5 - mixed new and update runs** - The criteria do not say what happens when an update run's batch also includes new tasks above it. The Rebases bullet and the "push bottom up" order for update then create need a stated rule. Fix: add a criterion that in a mixed batch tech-lead pushes bottom-up and only new tasks get `gh pr create`.

## Checked and fine

- Grounded scope: Batch gate steps 1, 2, 4, the skip line, the Rebases section, the babysit ESCALATE line, tech-lead step 2/3, the frontmatter description, and the quoted "No PRs exist yet, so nothing is pushed" all exist at origin/main (manage.md 728-764, tech-lead.md).
- The only prompt statements of the stale rule are manage.md (the simplify sentence and the skip line) and tech-lead step 2. A search of commands, agents, pipelines, references, docs/guide.md, and README.md found no other "who pushes" statement. The doc-wording grep criterion is allowed (wording only).
- Unverified assumption is correct: `checkout.sh task` reconciles a reused checkout onto `origin/<branch>` by fast-forward or reset, and refuses with exit 4 when diverged (checkout.sh lines 10-11, 345-392). Add the happy-path assumption "`gh pr edit --body-file` on an open draft PR works" only if you want it listed; low value.
- Invariants: pushing a branch is not create, ready, or merge, so Merging stays gated; Rules agree is named. Risk `high` matches (changes a control loop and the order of operations).
- Existing tests: no unit or acceptance test depends on this prose.
- Docs, On merge (`none`), Diagrams, Dependencies, Input validation (no code), No throwaway work (no overlapping open ticket in TASK-GRAPH): fine.

## Notes

- ENG-012 (babysitter stages without `git add -A`) also edits agents/babysitter.md; the two touch different lines, so no conflict expected, but whichever lands second may need a rebase.
- Criterion 1 says a task "with a PR and nothing new to push is still skipped"; make sure the rewritten skip line also covers a `low` simplify skip, which is unrelated.

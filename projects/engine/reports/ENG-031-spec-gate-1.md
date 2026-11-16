# ENG-031 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (95c4177). `git fetch` printed a ref-lock error but origin/main already equals main at 95c4177, so the read is current.

## Gaps

1. Acceptance criteria vs Scope (criterion 6). The criterion says a `git diff` shows no hunk in `commands/manage.md` outside Batch gate and Mode: `run` step 5. The change makes one more manager statement untrue: the Checkouts table row for tech-lead (manage.md line 463), "task branches listed: every branch in the batch". Tech-lead's scratch now also lists the base-only branch. Scope's "fix every other statement the change makes untrue" requires editing that row, and the criterion forbids it. An implementer would either leave the row stale (a Rules-agree-across-agents violation) or break the criterion. Fix: widen criterion 6 to "no hunk outside Batch gate, Mode: `run` step 5, and the Checkouts table row for tech-lead". Name that row in Scope.

2. Scope, batch eligibility. The rule applies to any `tested` task. A new task (no PR) whose lower dependency is `in_review` would also be batched, as new. Out of scope says a new task stacking on an unintegrated `in_review` dependency is not allowed. This state is reachable: the lower task is batched alone while the upper task is still being worked on, then the upper reaches `tested`. The diagram, criterion 1, and Context only cover an upper task that is an update. The implementer must guess whether the new rule applies to new tasks. Fix: state which. Either "the base-only allowance applies only to a task that is itself an update (its row has an open PR with a differing tip); a new task with an unintegrated open-PR dependency stays unbatched", or accept new tasks. If new tasks are accepted, remove the Out of scope line, because tech-lead's `gh pr create --base <dependency branch>` already handles it. Add a criterion that pins the chosen behavior.

3. Scope, tech-lead. The ticket does not say how a base-only branch affects tech-lead's whole-stack steps. It lists only Load items 2 and 3, push step 3, and the stack check. Three steps are unspecified:
   - The combined diff, `merge-base origin/<base> <top>...<top>`, now includes the already-reviewed base-only commits. Tech-lead could raise blockers or hotspots on code that is already in an open PR.
   - The "stack has no commits ahead" check has the same problem.
   - The risk input (`low` shortcut) has no value for a base-only branch.
   Fix: Scope says the combined diff and per-task review cover only batch members. For example, take the combined diff from the base-only branch tip to the top. Base-only branches are excluded from the `low` risk determination.

4. Criterion 3. "agree on how it is marked" lets the two files pick different markers. Fix: Scope fixes one marker, for example "**base** (open PR #<n>, not to be pushed)", used verbatim in Batch gate step 4 and tech-lead Load item 2. The criterion then checks that wording.

5. Scope, recorded head. The satisfied-as-base-only condition depends on the lower row's recorded head. The existing "fill once from `gh pr view` when absent" rule is not mentioned. Fix: one sentence saying the lower row's head is filled from `gh pr view` before step 1, as for any open PR. Also say that a lower task `in_review` whose tip differs from its recorded head is not a valid base-only branch (not a rework state, but an unsettled one). Scope implies this ("not itself an update") but does not state the outcome.

## Notes

- Checks 3 to 5, 8, 9 to 12, 14, 15 are fine. Risk `high` is correct (control loop, order of operations, Rules-agree invariant). There are no tests to depend on the change; the grep for "dependency-closed", "in the batch or", and "all in the batch" finds only manage.md lines 668 and 755 and the tech-lead description, as the ticket says.
- Criterion 5 is a doc-wording search scoped to paths, which is acceptable. Criterion 2 and 3's "states that ..." checks are prose-review criteria; fine.
- The Graph rule (`spec_ready` to `ready` only when the dependency is in the same batch) is intentionally untouched. After fixing gap 2 the ticket should say so in the same place.

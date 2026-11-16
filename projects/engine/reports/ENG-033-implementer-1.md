# ENG-033 implementer report 1

- Ticket: ENG-033 (Bug, prose only)
- Branch: eng-033-tested-same-head-in-review
- Base: origin/main e7c0136 (contains ENG-031, ENG-032, ENG-035)
- Tip: 023d68044ac435b49b92f3829658ef9a43a5ce0a
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-033-tested-same-head-in-review

## Files touched

- commands/manage.md: Batch gate step 1 skip rule, status change, bottom-up order, all-skipped end; step 4 human-stop scope; restatement after step 5; run step 5 launch condition.
- CHANGELOG.md: `## Unreleased` entry.

## Hunks in manage.md

1. Batch gate step 1, first paragraph: "is skipped when the two are equal" -> "is **skipped** when the two are equal and its dependencies allow it (below)".
2. Batch gate step 1, new paragraph after the base-only paragraph: skip dependency rule (`integrated`, candidate, or `in_review`/`awaiting_merge` with open PR whose recorded head equals the dependency's tip); "candidate" defined once, for the skip decision only, as any `tested` task of the same standalone or milestone group whether batch member, skipped, or unbatched; no update requirement; "Batch membership keeps the rule above; a candidate does not satisfy it"; any other dependency leaves the same-head task `tested` and unbatched; bottom-up: set `in_review` at once before checking dependents, which then see an `in_review` dependency with unchanged tip (base-only for an update, skip rule for a same-head task); no agent, no push, PR and `headSha` unchanged; leaves the batch (not passed to simplify, suite, tech-lead); starts no babysitter; all-skipped group ends the gate with no simplify, suite, tech-lead, or auto-merge.
3. Batch gate step 4: after the non-fast-forward clause, "Both stops cover batch members only: a task skipped in step 1 is already `in_review` and stays so."
4. After step 5: "A task whose open PR's recorded head equals its branch tip, and whose dependencies allow it, is skipped and set `in_review` in step 1, with no push and no gate agent."
5. Outside the Batch gate section (grep hit, Mode `run` step 5, line ~669): "Batch gate on any batch of `tested` tasks whose dependencies are each in the batch, `integrated`, or, for an update task, a base-only branch (Batch gate step 1)" now adds ", or on any `tested` task step 1 would skip". Reason: without it, a same-head task above an `in_review` dependency forms no eligible batch under the membership rule, so run step 5 would never launch the Batch gate and the task would stay `tested` (the bug this ticket fixes).

ENG-031's membership wording ("in the batch or `integrated`", base-only for update tasks) and step 4's push transitions and `headSha` recording are unchanged.

## Scenario readings

- Same-head task, dependency `rework`: not `integrated`, not a candidate, not `in_review`/`awaiting_merge` -> "stays `tested` and unbatched".
- Lower same-head, upper update: lower skipped -> `in_review` first; upper's dependency is `in_review` with tip at recorded head and no dependency in the batch -> base-only; batch = upper alone.
- Both same-head: lower skipped (`in_review`); upper's dependency is `in_review` at head (and was a candidate) -> skipped; all skipped -> no simplify, suite, tech-lead, auto-merge.
- Lower update, upper same-head: upper's dependency is a candidate -> upper `in_review` in step 1; lower pushed by tech-lead; step 4's "When an update push moved a branch that has open PRs above it outside the batch, rebase them (Rebases)" covers upper (unchanged).
- Human-stop with a skipped sibling: step 4 states both stops cover batch members only.

## Grep

`grep -rn` over commands/ agents/ pipelines/ references/ docs/ README.md for skip/recorded-head/"stay(s) `tested`": hits only manage.md lines 761, 810, 822 (all edited) plus run step 5 (edited, above). Left true and unchanged: gate table row "batch of `tested`" and `next` step 2's pending-batch checks.

## Tests and checks

- codegen, build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present at /usr/bin/shellcheck): exit 0.
- unit (`commands.unit`): 71 run, OK, 18 skipped (discord.py absent).
- No unit tests written: the change is prose in commands/manage.md with no executable surface. Mutation checks: none (no tests). Bug regression test: the ticket names none; manage.md has no executable check (ticket Context).
- Pre-existing tests edited: none.

## Doc claims

- CHANGELOG: "sets a `tested` task whose branch tip equals its open PR's recorded head to `in_review` at once, with no push and no gate agent, when each dependency is `integrated`, a `tested` task of the same group, or `in_review`/`awaiting_merge` at its recorded head" -> manage.md Batch gate step 1 new paragraph.
- CHANGELOG: "Before, the task was skipped but stayed `tested`, so `run` kept re-entering an empty batch" -> base manage.md step 1 and `next` step 2 (ticket Context).
- CHANGELOG: "Skips are decided bottom-up, a group of only skipped tasks runs no simplify, suite, tech-lead, or auto-merge, and step 4's human-stops cover batch members only" -> step 1 new paragraph and step 4 added sentence.

## Invariant check

- Rules agree across agents: every statement of the skip (step 1, after step 5, run step 5) agrees; ENG-031 membership rule untouched; step 4 rebase rule untouched.
- Merging stays gated: the change opens, un-drafts, pushes, and merges nothing.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review

# ENG-031 implementer report 1

- Ticket: ENG-031 (Bug, prose only)
- Branch: eng-031-stacked-rework-batching
- Tip SHA: 341ba912834303c8aa943878844e003031780c8c (base origin/main 95c41777dda9875154d5af0e306593323507d1c5)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-031-stacked-rework-batching

## Files touched

- commands/manage.md: Batch gate step 1 (base-only rule, new-task rule, unsettled/other states, what a base-only branch is not subjected to), step 2 (not simplified, nothing rebased onto it), step 3 (top SHA contains it), step 4 (marker, risk for members only, never recorded as pushed), Recorded PR head (fill also for a dependency's PR not itself a candidate), Mode `run` step 5, Checkouts table tech-lead row.
- agents/tech-lead.md: description; Load item 2 (marker), item 3 (scratch lists base-only, bottom base for combined diff and no-commits check, per-task diffs for members only); flags, all-`low` check, Untested hotspots members-only; push steps 1 (ancestor check), 2 (not an update), 3 (never pushed), 4/5 (PR never created or edited); report never lists it.
- CHANGELOG.md: Unreleased entry.

## Tests

No code changed. `commands.lint`: pass (shellcheck ran). `commands.unit`: 71 run, OK, 18 skipped (discord.py absent). No unit tests written: the change is prompt prose; no test reads it. No pre-existing test edited. No mutation checks (no tests written).

Bug regression test: the ticket names none (the rule is prose run by a model), so no scratch regression run was made.

## Acceptance self-check

- Scenario (lower `in_review`, tip == recorded head; upper `tested` update): step 1 satisfies the dependency as base-only, batch = upper alone. Lower in another status, or tip != recorded head: "Any other dependency leaves the task unbatched this pass".
- New task rule and Graph rule unchanged: stated in step 1.
- Dependency whose own dependency is in the batch is never base-only; missing recorded head filled first (step 1 and Recorded PR head).
- Marker `**base** (open PR #<n>, not pushed)` verbatim in Batch gate step 4 and tech-lead Load item 2.
- Doc search (`dependency-closed`, `all in the batch or`, `every branch in the batch`, `each task branch`) over commands, agents, pipelines, references, docs/guide.md, README.md: remaining hits are the new Checkouts row ("every branch in the batch, plus each base-only branch") and step 1's "satisfied when it is in the batch or `integrated`", followed by the base-only allowance; neither states the old only-rule.
- manage.md hunks: only Checkouts tech-lead row, `run` step 5, and Batch gate (steps 1 to 4 and its Recorded PR head paragraph).

## Doc claims

- manage.md step 1 "it is not suite-tested on its own": suite runs on the top-of-stack SHA only (step 3, agents/suite.md).
- manage.md step 3 "the top-of-stack SHA, which contains any base-only branch": base-only sits below every member (step 1 condition), so the top contains it.
- tech-lead step 3 "It fetches origin and each listed branch into the scratch": scripts/checkout.sh cmd_scratch fetches each `<task branch>` argument (branch_source, fetch_branch).
- tech-lead push step 4 "A new task never stacks on a base-only branch": manage.md step 1 grants base-only only to update tasks.
- CHANGELOG entry: restates the above rules.

## Invariant check

- Rules agree across agents: manage.md step 1/4/5, Checkouts row, and tech-lead description/Load/push use one definition and one marker. pipelines/standalone.md ("ready only when every dependsOn is integrated") is the Graph rule, unchanged and consistent.
- Merging stays gated: no new push/PR path; base-only branches are explicitly never pushed or PR-edited.
- Plugin paths portable: no new paths.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Status

needs_review

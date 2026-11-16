# ENG-060 research 1 (depth: frame)

Question: ENG-060 stops the early stop on a simplify-rewritten stacked branch, but the rewritten upper branch then fails tech-lead's plain push. Allow a lease-pinned force push, keep the early stop and fix the bug another way, or drop ENG-060?

Source: reports/batch-ENG-051-ENG-061-tech-lead-1.md (ENG-060 blocker) and tickets/ENG-060-batch-gate-recheck-simplify-rewrite.md. Not independently verified at frame depth.

## Board item draft

## Q?: A batch of stacked PRs stops early today. Let the bot force-push the rewritten upper PR to avoid that? No: keep the early stop, fix it elsewhere
kind: decision
blocks: ENG-060
options: A) Let the bot force-push the rewritten upper PR, guarded so it only overwrites what it last saw: stack batches go through unattended, but a second bot role may now overwrite remote branches | B) Keep the early stop, fix the cause elsewhere (simplify leaves the upper PR alone, or the rebase bot handles the stack): force-push stays with one bot, needs a new small spec | C) Drop the ticket: such batches keep stopping and you unstick them by hand
recommendation: B: it keeps overwriting remote branches confined to the one bot already trusted to do it; the stop today is safe because nothing is pushed
research: reports/ENG-060-research-1.md

Only you can change who may overwrite a PR branch on the remote. When a stacked batch trims the lower PR, the upper PR's commits are rewritten. Today the batch stops before pushing anything, so both PRs stay consistent and you unstick it. The ticket's fix removes that stop, but then the bot pushes the lower PR (accepted) and the upper push is rejected, leaving the stack half-updated and still needing you, later. Making that push succeed needs a force push.
- A changes a rule that only the rebase bot may force-push, and touches the "merging stays gated" and "rules agree across agents" invariants. The ticket needs a re-spec with push steps traced.
- B withdraws the current ticket work (branch eng-060-batch-gate-recheck-simplify-rewrite, tip a5c97f5) and needs a new small spec. Stacked batches keep stopping until it lands.
- C leaves the backlog bug open. No cost, no change.

### Answer

## Notes for the manager
- Fill `blocks` with ENG-060 (board.py glosses the title).
- Branch eng-060-batch-gate-recheck-simplify-rewrite, tip a5c97f5 (+32/-11 across commands/manage.md, agents/tech-lead.md, CHANGELOG.md); not pushed, no PR.
- The tech-lead report's option (a) is A, its option (b) is B. Its examples for B: simplify skips rebasing the upper branch when the lower change is only a trim; Batch gate hands such stacks to the rebase agent. Neither is specced or costed; B's real size is unknown until the spec.
- On A: re-spec with the lease-pinned push added to agents/tech-lead.md and commands/manage.md, plus a criterion tracing the push; the rule change must be recorded in INVARIANTS/PROJECT Decisions. On B: withdraw the ticket's change, write a new ticket for the chosen fix. On C: close ENG-060 and mark the BACKLOG item dropped.
- ENG-051 and ENG-061 in the same batch have no blockers and were held only by this one; they can proceed once ENG-060 is parked or resolved.
- Owner's earlier Q56 A (a rewritten branch with unmoved origin counts as no move) did not cover the push step, so B or C does not contradict it; it just cannot be fully honored without a push path.
- Recommendation caveat: B's cost is unverified. If the owner wants stacks to pass unattended soon, A is the faster route.

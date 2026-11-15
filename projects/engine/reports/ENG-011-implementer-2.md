# ENG-011 implementer 2 (rework 1)

- Ticket: ENG-011, rework pass for "Rework 1"
- Branch: eng-011-rework-push-owner, tip 247e2c058dcbaa1ade838ccbab1d30f63d8aac69 (previous tip 35c8d27)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-011-rework-push-owner
- Base: origin/main (9caa17e)

## Files touched (this pass)

- commands/manage.md: Mode `drive` sentence replaced verbatim; Batch gate step 4 babysits once per stack from the lowest pushed PR; Blockers branch splits pre-push blockers from a non-fast-forward rejection, which records pushed update heads and rebases above.
- agents/tech-lead.md: step 3 rejection report also lists each branch already pushed, its SHA, and new or update.
- CHANGELOG.md: Unreleased entry updated, because its CI-wait text ("restarts CI wait on an updated PR") no longer matched; rewrapped the overlong line.

## Required fixes

- [x] Fix 1: tech-lead.md step 3 and manage.md step 4 Blockers branch.
- [x] Fix 2: manage.md step 4: "if `babysit` is true start babysitting once per stack, at the lowest PR the run pushed (new or update), on its pushed head; Mode `babysit` walks up from there, so CI is awaited on each pushed head above it."
- [x] Fix 3: manage.md Mode `drive`, replacement text applied verbatim.
- [x] Fix 4: CHANGELOG behavior text changed, so updated; lint and unit rerun.

## Tests

Prose only; no tests written or edited. `commands.lint`: pass. `commands.unit`: 71 ran, OK, 18 skipped (discord.py not installed). No mutation checks (no tests). No regression test applies (prose, accepted by review 1).

## Doc claims

- manage.md step 4: "Mode `babysit` walks up from there, so CI is awaited on each pushed head above it": manage.md Mode `babysit` "Exit 0: GREEN. Record it, move to the next PR up the stack."
- manage.md step 4: "tech-lead has already pushed the branches below it and lists each with its SHA": tech-lead.md step 3 pushes bottom up across the batch and, on rejection, reports each branch already pushed with its SHA.
- manage.md step 4: "a pushed new branch has no PR yet": tech-lead.md step 3 "open no PRs" on rejection; `gh pr create` is step 4, after pushes.
- tech-lead.md step 3: "plus each branch this run already pushed, with the SHA pushed and whether it was new or update, so the manager can record those heads": matches the manage.md Blockers branch, which records them.
- CHANGELOG: "A non-fast-forward rejection stops the batch, and tech-lead reports each branch it already pushed with its SHA" (tech-lead.md step 3); "starts babysitting once per stack at the lowest PR the run pushed" (manage.md step 4); "`drive` babysits batches that update PRs as well as those that open them" (manage.md Mode `drive`).

## Invariant check

- Rules agree across agents: holds. tech-lead.md and manage.md now agree on what is pushed before a rejection; Mode `drive` matches step 4. Grep of commands/, agents/, pipelines/, references/, docs/guide.md, README.md for "opens PRs", "bottom new PR": only agent description lines saying implementer/docs "Never opens PRs" and suite "before the tech-lead gate opens PRs", all still true.
- Merging stays gated: holds; no create/ready/merge added.
- State upgrades are never skipped: unchanged (migration 006, stateVersion 6).

## Unverified assumptions added

None.

## Out-of-scope findings

Unchanged from implementer 1 and review 1 (update tasks whose lower PR is still open can never join a batch; no step removes `openPRs.<PR>` for merged PRs; a skipped `tested` task with tip equal to head never returns to `in_review`).

## Status

needs_review

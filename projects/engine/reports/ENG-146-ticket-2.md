# ENG-146 ticket author report: no ticket written

Verdict: ENG-143 (commit 1808622, read at origin/main) covers the item's core. No ticket file written. Recommend dropping the item, or narrowing it to the owner-gated conflict question below.

## Covered by ENG-143 (at origin/main)
- Trigger: `commands/manage.md` reconcile step 0.4/5 "Behind PRs": when the batched read ran, every open PR reading `mergeStateStatus` `DIRTY` or `BEHIND` whose row is `milestone=none` and `in_review` goes to the Rebases base-behind caller. Runs with no LLM judgement and no owner input. `UNKNOWN` holds `lastBaseSha` so it is re-read next pass. A PR already tried at the same base tip is not retried.
- Script: `scripts/rebase.sh <project-dir> <baseBranch> fork --expect <tip> <child>` resolves the merge base, replays, verifies, and force-pushes with lease via `push.sh`. It checks the graph row and merge state itself.
- Clean rebase: exit 0 files no board item, no rework, no gate re-run. The task checkout is re-synced (`checkout.sh task` now resets onto a rewritten origin tip).
- Evidence cases: the Q143 problem (PRs #190/#191) is exactly ENG-143's source. Rebases that reported "clean, no conflicts" now go through the script.

## Not covered (the remainder)
1. Launching an agent on a real conflict. ENG-143 deliberately sends exit 3 (and 1, 4) to Needs you and launches no rebase agent. Its Open questions (owner): keep with the owner (A), implementer merges `baseBranch` into the branch (B), or give tech-lead or the rebase agent a force-with-lease push (C), "B or C is a separate ticket". The item's "launch the rebase agent only on a real conflict" is option C, an owner decision not yet answered. I did not ticket it: it needs that answer first, and `agents/rebase.md` is stack-only.
2. Milestone-row and stacked PRs conflicting with the base: ENG-143 Out of scope ("stacked-PR and milestone-PR callers of the fork form"); the fork form refuses a row with a milestone. Not in this item's evidence (Q143/Q147 were standalone PRs, as far as I can tell; I did not check #202-#204 rows). Needs design, since the old-tip chain differs.
3. Babysit mode itself does not call the rebase; the trigger is reconcile's pass step. I judge this fine: a drive pass reconciles every pass.

## Chore question
The remainder is not a Chore: option C changes owner-visible behavior (who force-pushes; today a conflict is a Needs-you item) and would edit existing assertions/prose in ENG-143's tests and manage.md. A standalone ticket also may not need a design decision, so it should wait for the owner's A/B/C answer.

## Suggested manager action
Drop the BACKLOG item, or rewrite it as "Resolve a conflicting base-behind PR without the owner (ENG-143 open question, option C)" and send the A/B/C question to the owner. Note: the owner has asked for fewer questions, so the manager may want to fold it into an existing board item.

No overlap with ENG-147. No checkouts created; nothing to remove.

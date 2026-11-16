# ENG-036 ticket 4 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-036, "Make `checkout.sh task` replay local-only commits onto a moved origin branch" (Bug, scripts, Milestone none, Risk high, about 60 LOC, Depends on none). Re-spec 3 fixes both spec-gate-2 gaps by removing the review re-run instead of adding machinery, following owner Q50 A (re-run tests only):

- Removed: the step 1 delta-review re-run, the range-diff fork definitions, and the criterion that covered them. Scope now says outright that `agents/review.md` and the review row of the manage.md Checkouts table do not change.
- Added: an own-commit check that runs right after each step 1 sync, before the next task's sync. Before each `checkout.sh task` call the manager records:
  - the pre-sync tip
  - the ordered `git patch-id --stable` list of `origin/<branch>..<branch>`, taken against the pre-fetch `origin/<branch>`

  After the call it takes the same list against the fetched ref. Equal lists go ahead. If the lists differ, or either command fails, it is a human-stop: the task stays `tested`, nothing is pushed for it, it goes under Needs you, and its dependents leave the batch. The check is skipped when the post-sync tip equals the pre-sync tip or the PR's recorded head. The check only reads refs the task checkout holds, so it never needs the pre-sync tip to be reachable.
- Step 4: takes a fresh pre-call record (tip and list) before each re-check. A top-only move whose check passes gets one suite re-run. A lower-task move, a failed check, or a non-zero exit is a human-stop.
- Kept unchanged: the step 1 sync before simplify and suite, the stopped-sync handling, the step 2 carve-out, the docs and grep Scope, all `checkout.sh` Scope, and the script criteria.

The changed criteria are tagged `(respec 3)`: the step 1 sync, the own-commit check, the step 4 re-check, and the tech-lead.md rule agreement. A `## Re-spec 3 - 2026-11-15` section was appended.

## Why not range-diff with pre-recorded forks

The task asked for range-diff with forks recorded before the call. I used ranges based on `origin/<branch>` instead, for two reasons:

1. **git 2.43 rejects an empty range.** `git range-diff <A>..<A> <A>..<A>` fails with "fatal: need two commit ranges" (exit 129); I checked this in a temp repo. A plain fast-forward has no local commits, so it produces exactly this degenerate range. The `git log -p <r> | git patch-id --stable` form handles an empty range cleanly (exit 0, empty output).
2. **A fork-based range flags every babysitter fix.** When the babysitter has pushed a FIXED commit, that commit falls inside a fork-based post range, so the guard would stop the task each time. Measured against `origin/<branch>`, only the replayed local commits are compared, so this case passes.

## Diagrams

- The state diagram for the reconcile decision is unchanged.
- The Batch gate flowchart is redrawn (respec 3): the delta-review node is replaced by the patch-id compare and its human-stop.

## Open questions

none

## Overlap

None found; spec-gate-2 also found no overlapping open ticket in TASK-GRAPH.

## Notes for the gate

- The guard is deliberately conservative and may stop a task that is actually fine:
  - A replay that drops one patch-equivalent local commit but not all of them is stopped.
  - A replay whose patch context changed is stopped.
  - A task checkout whose `origin/<branch>` was refreshed without a reconcile is stopped.
- `Unverified assumptions` stays `none`. The guard relies only on local git (`patch-id`, `log`), and spec gate 2 accepted that.

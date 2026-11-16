# ENG-036 ticket 5 (re-spec 4)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md
Lint: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-036, "Make `checkout.sh task` replay local-only commits onto a moved origin branch". Bug, component scripts, Milestone none, Risk high, about 85 LOC (up from 60), Depends on none. Re-spec 4 resolves review 1 S1.

## Decision: option (b), the cherry rebase behind an exit-4 replay guard

The **previous origin tip** is `refs/remotes/origin/<branch>` in the task checkout before the call's `fetch_origin` runs. `cmd_task`'s reuse path records it and passes it down to the reconcile.

A replay runs only when all three hold:
- a previous tip exists;
- the branch descends from it;
- every `+` commit from `git cherry` is above it.

Otherwise the call exits 4 with nothing moved. The guard's own git reads fail closed.

**Why (b):**
- Both options stop the squash case only through the same guard.
- (b) keeps a1fec1e's `replay`, `undo_replay`, and abort path as they are, and adds one check in `decide_reconcile`.
- The `git cherry` patch-identical drop stays the only drop rule.
- I ruled out unguarded (a) (`rebase --onto origin <previous tip>` with no check) in Context. It would silently trust origin for the commits below the old tip, and that hand-off belongs to the rebase agent.

## A gap that came up while specifying the guard

The task checkout never fetches its own pushed head. Tech-lead, the rebase agent, and the babysitter all push from scratch checkouts. So after a first push, a task checkout's `origin/<branch>` is absent or stale. Without a fix, the guard would stop the motivating case: rework after a cascade.

The same gap already affected respec 3's pre-call own-commit list, which is taken against that ref.

**Fix added to Scope:** after tech-lead pushes, `commands/manage.md` runs `checkout.sh task` for each pushed task, bottom-up. This makes the checkout's `origin/<branch>` equal the pushed head. A non-zero exit, or a tip other than the pushed head, goes under Needs you. It changes no row state and pushes nothing.

Known fail-closed stops, each one exit 4 with nothing moved:
- the new-clone path (exits 4 at the base too);
- a checkout that had no `origin/<branch>` before the call;
- a repeat call after a call that fetched the move and then stopped.

Tasks whose PR was opened before this change have never fetched their pushed head, so they hit the guard once.

## Criteria changed or added (respec 4)

- **Criterion 2:** the rework is above the previous tip; dropped old-base commits are described as patch-identical.
- **New, squash-merged lower branch:**
  - The upper checkout holds the lower commits under its previous tip, plus a rework commit above it.
  - Origin's upper branch has been rewritten onto the squash commit and a later commit that deletes a line.
  - The call exits 4, nothing changes, and the deleted line is not back.
  - The test fails against a1fec1e.
- **New, guard edge cases:** exit 4 when there was no previous `origin/<branch>`, and on a repeat call after a stopped call.
- **New, failing guard read:** a guard read that fails exits non-zero and leaves the branch unchanged.
- **Conflict criterion:** now about a replay that passes the guard and then conflicts.
- **New, wording:** the header, CHANGELOG, and manage.md step 1 say "patch-identical", and the header's exit 4 line names the guard.
- **New, manage.md:** the post-push sync, plus the own-commit command as a `&&` chain (review note 2).

Scope also folds in review note 3 (the comment for the `ahead` global) and note 1 (`assert_replay_aborted` is used by both tests or by neither).

The state diagram adds a guard state. The Batch gate flowchart adds the post-push sync node.

## Which criteria branch a1fec1e already meets

- **Met, no change needed:**
  - criterion 1 (replay onto an advanced origin);
  - criterion 2 (its test's rework sits above the previous tip `self.created`, so it holds under the guard);
  - the dirty-tree and untracked-file guards;
  - the failing replay step, for the `rebase --abort` row (see the conflict item below for the `rebase -q` row);
  - unchanged ff, reset, and no-move;
  - respec 2 docs;
  - respec 3 step 1 sync, own-commit check definition, step 4 re-check, and tech-lead.md agreement;
  - INVARIANTS.
- **Code met, tests need rework: the conflict and abort path.** `rewrite_origin_with_a_clashing_patch` rewrites origin under an unchanged local tip. Its only `+` commit is at the previous tip, so under the guard these tests hit exit 4 from the guard, not the rebase. That includes `test_conflicting_replay_*` and the `rebase -q` row of `test_failing_replay_steps_*`. They need a local commit above the previous tip that conflicts with origin's advance. The existing setup can be re-pointed to cover the guard instead.
- **Not met:**
  - the squash case;
  - the no-tip and repeat-call guard cases;
  - the failing guard read;
  - the patch-identical wording (header line 12, CHANGELOG, manage.md step 1 all say "already has" or "already on origin" today; checked by grep on the branch);
  - the manage.md post-push sync;
  - `&&` in the own-commit command.

## Diagrams

- State diagram (reconcile decision), updated with the guard.
- Batch gate flowchart, updated with the post-push sync.

## Open questions

none

## Overlap

None with other tickets.

Possible follow-up, not in scope: when the branch equals its previous origin tip exactly (no rework after a squash cascade), a reset would lose nothing. Today, as at the base, that case exits 4. A reflog-based previous tip (`merge-base --fork-point`) would also survive a stopped earlier call.

## Checkouts

No scratch checkout made. All reads were from the existing task checkout (read-only) and `origin/main`.

# ENG-036 review 2

- Branch: `eng-036-checkout-task-replay-local-commits`, tip 661567f3c29ced67a012c329a40b163fb0709452, base `origin/main` (d8c02d2)
- Mode: full review of the whole branch diff, checked against the (respec 4) criteria and Rework 1. Risk is high because `scripts/checkout.sh` is a criticalPaths file.
- Verdict: **REQUEST CHANGES** (one finding, text only)

## Blocking findings

### B1. `commands/manage.md:888-890` - contract (text) - the rationale for "Record origin's tip" is not true

The current text:

> Tech-lead pushes from its scratch, so without this the task checkout never fetches its own push, and the next rework after a rebase cascade or a babysitter fix would stop on the replay guard (step 1), which needs the origin tip the checkout last fetched.

What the code does instead:

- **"Never fetches its own push" is false.** Every `checkout.sh task` call on a reused checkout runs `fetch_origin` (checkout.sh:524). The implementer (agents/implementer.md:37) and acceptance-test (agents/acceptance-test.md:20) run that call before they commit anything, so the checkout fetches the push on its next call unless origin has moved by then.
- **"The next rework would stop on the replay guard" is false.** After a push, the local branch equals the pushed head P1. Nothing commits to it until a `checkout.sh task` call has fetched.
  - Babysitter fix, origin at P1+F: the first rework call fast-forwards (checkout.sh:383-386) and never reaches the guard. Rework commits land after that fetch, so a later guard check measures them against a fresh tip and passes.
  - Rebase cascade: the replay is guarded only when some `+` commit exists. With local at P1, every such commit sits at or below P1. The guard stops it whether the checkout's previous tip is P1 (from this sync), an older tip, or absent.
  - So skipping this step never adds a stop. What the step actually does is tighten the guard: with the pushed head as the previous tip, a later replay can carry only commits made after the push.

**Why it matters.** manage.md is read and acted on by the manager model. This sentence tells it the step prevents a stall. The step really narrows what the guard lets through, so the sentence misleads the manager when the step fails, which is exactly the case it routes to Needs you.

**Direction.** Replace that sentence (manage.md:888-890, from "Tech-lead pushes" through "last fetched.") with exactly:

> "Tech-lead pushes from its scratch, so until a later `checkout.sh` call fetches, the task checkout's `origin/<branch>` is a tip from before the push; the replay guard (step 1) measures local-only commits against the origin tip the checkout last fetched, and with the pushed head there it replays only commits made after the push."

Facts the replacement keeps:

1. Tech-lead pushes from its scratch.
2. The task checkout does not fetch the push by itself.
3. The guard depends on the origin tip the checkout last fetched.
4. The guard is described in step 1.

Facts it drops, each one a defect:

- "never fetches its own push";
- "the next rework ... would stop on the replay guard".

Leave the rest of the paragraph unchanged. The ticket's Scope gives the same rationale, but the criterion (respec 4, the "Record origin's tip" step) requires only the call and its routing, so this correction does not conflict with it.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Local-only commit over an advanced origin is replayed: `updated`, exit 0, push is a fast-forward | pass | `test_local_only_commit_is_replayed_onto_an_advanced_origin` with `assert_replayed` (ok plus `updated` line, ancestry, own commits, `push --dry-run`). M7 (`prev` recorded after the fetch) fails it with 4 != 0. |
| 2 | (respec 4) Rewritten origin plus rework above the previous tip: only the rework sits above origin, no duplicates | pass | `test_rework_on_a_rewritten_origin_...`. The previous tip is `created`, the rework commit is above it, and `created` is `-` in cherry. |
| 3 | (respec 4) Squash-merged lower branch: exit 4, names the branch, nothing changes, deleted line not back | pass | `test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed` asserts the guard message with the branch, plus `snap` (heads, HEAD, index, files) equal to before. The tree is unchanged, so X is not re-added. The cherry precondition (lower 1, lower 2 and rework `+`; upper `-`) is asserted. The implementer's record shows it fails on a1fec1e's script with `0 != 4 : updated`. |
| 4 | (respec 4) No previous tip, and repeat call after a stopped call, both exit 4 unmoved | pass | `test_no_previous_origin_tip_exits_4_unreplayed`. `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed` asserts the first call fetched the move before the second call. Mutations M2 and M3 fail them. |
| 5 | (respec 4) A failed guard read exits non-zero, branch unchanged | pass | `test_failing_guard_reads_exit_1_leaving_the_branch` has rows for merge-base and rev-list, each exit 128. The two earlier `merge-base --is-ancestor` calls in `decide_reconcile` read 128 as "not ancestor", so the call reaches the guard, whose own read dies with the asserted message. M5 and M6 fail it. |
| 6 | (respec 4) A guarded replay that conflicts: exit 4, names the branch, everything as before, no rebase in progress | pass | Both conflict tests now use `commit_clashing_with_origin` (the clash is above the previous tip) and `assert_replay_aborted`. That helper asserts the replay's own message, not the guard's, so a guard stop fails it. M8 and M9 fail them. |
| 7 | Dirty tree or overwritten untracked file exits 4 before any move | pass | `test_replay_needed_with_a_dirty_tree_or_...` asserts the dirty and untracked messages (the guard message would fail it). `unfetch_origin` keeps row 2 out of the repeat-call case. |
| 8 | Failing replay step exits non-zero, branch kept | pass | `test_failing_replay_steps_exit_non_zero_leaving_the_branch` (`rebase -q` row exits 4, `rebase --abort` row exits 1) and `test_failing_cherry_...`. |
| 9 | Unchanged: ff, reset, no-move | pass | The ff, reset and reuse tests (test_checkout.py:707-730) are not edited. The none, ff and reset paths in `decide_reconcile` run before the guard and do not use it. |
| 10 | (respec 2) No stale doc on exit 4 for divergence, plain push without the sync condition, or agents-only `checkout.sh task` | pass | I grepped agents/, commands/, pipelines/, references/, docs/ and README.md for diverg, exit 4, reconcil, plain push, "already has", and local-only. common.md:87 is unchanged, per the ticket. docs/guide.md:138 ("an agent's task checkout") says who a checkout belongs to, not who may run the script. |
| 11 | (respec 4) Header, CHANGELOG, and manage.md step 1 say patch-identical; header exit 4 names the guard | pass | checkout.sh:11-16 and :80-82, CHANGELOG.md Unreleased, manage.md:766-769 and :777. |
| 12 | (respec 4) manage.md runs `checkout.sh task` per pushed task after recording heads, routes failure or a wrong tip to Needs you with no state change; own-commit command is `&&` with no `;` | pass (wording finding B1) | manage.md:885-892 and :787. |
| 13 | (respec 3) Step 1 sync bottom-up, pre-call record, skip on recorded head, a stopped sync drops the task and its dependents | pass | manage.md:763-784. |
| 14 | (respec 3) Own-commit check defined; no review or acceptance re-run; review.md and the Checkouts review row unchanged | pass | manage.md:776-797. agents/review.md is not in the diff. |
| 15 | (respec 3) Step 4 re-check, move definition, at most one suite re-run, human-stops | pass | manage.md:855-865. |
| 16 | (respec 3) tech-lead.md agrees and still forbids force | pass | tech-lead.md:3 and :106-113. |
| 17 | No INVARIANTS.md regressions | pass | See below. |

Bug checks:

- The regression record for criterion 1 (base d8c02d2, `4 != 0 ... diverged`) stands from pass 1.
- The squash test is recorded failing against a1fec1e.
- The guard sits in `decide_reconcile`, the cause the ticket names.

Pre-existing tests: no pre-existing test is edited in this pass. Every test edited here was added on this branch at a1fec1e.

Rework 1 required fixes:

- Guard: landed (`guard_replay`; `prev` is read before `fetch_origin` at checkout.sh:523 and passed through `reconcile_existing`, `reconcile_and_fetch`, `reconcile` and `decide_reconcile`; the new-clone path passes `""`).
- Squash, no-tip, repeat and failing-read tests: landed.
- Conflict tests now reach the rebase: landed.
- Patch-identical wording: landed.
- Post-push sync and `&&`: landed.
- `ahead` comment and `assert_replay_aborted` used by both tests: landed.
- Expected-and-fail-safe note: landed (manage.md:794-797).

## Invariants touched

- **Rules agree across agents**: holds.
  - manage.md steps 1, 2 and 4, the Checkouts section, and tech-lead.md's description and step 3 state the same sync, re-check and post-push rules.
  - B1 is a false rationale inside manage.md, not a disagreement between files.
- **Merging stays gated**: holds. The diff adds no gh pr create, ready, or merge call.
- **Plugin paths stay portable**: holds. The new commands use `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades**: not touched.
- **criticalPaths** (`read_rows`, `judge_checkout`, `clear_scratch_path`): not in the diff.
- **LESSONS destructive-step rule**: holds for every read that decides the replay.
  - The guard's merge-base: 1 stops with exit 4, anything else exits 1.
  - rev-list: exits 1 on failure.
  - Membership is a positive check, so an empty or failed list can never pass.
  - `prev=$(sha_of ... || true)`: a failed read gives an empty `prev`, which stops with exit 4, so it fails closed.
  - cherry, `is_dirty` and `untracked_hit` behave as before.

spec-checklist:

- Contracts: no Key-surface names change.
- Scope: nothing out of scope; no invented constant; no new exit code.
- Naming: `guard_replay` and `prev` state their intent.
- Engine invariants: pass.

REPO.md Review checklist:

- **Every diff**: the CHANGELOG has an entry; no REPO.md or state-format change.
- **Scripts**:
  - The usage header matches the parsing; arguments are unchanged.
  - Every new git call runs with `-C "$ck"`, and `ck` comes from `cmd_task`'s path.
  - The destructive-step sites are listed above.
- **Engine prompts**: each new step names who runs it (the manager) and what it reads (the task checkout, which the manager can address by path).

## Lint

I ran `commands.lint` through run.sh in the scratch, with shellcheck present: exit 0, no output.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. **checkout.sh:379-386, pre-existing.** The two `merge-base --is-ancestor` checks that pick none or ff read a failed git (128) as "not an ancestor", so a failure now falls through to the replay path instead of exiting 4 as at the base. I traced both cases and neither loses work:
   - Local ahead of origin: the guard passes or dies, and the rebase onto an ancestor is a no-op.
   - Local an ancestor of origin: cherry finds no `+` commit, so it resets to origin, the same end state as a fast-forward.

   They are still reads that decide a destructive step without failing closed. Fold them into a later fail-closed pass.
2. **Out of scope: step 4's re-check vs simplify's rebase.** When simplify (step 2) rebases an update task onto a lower member's new tip, the upper branch no longer descends from its unchanged `origin/<branch>`. Step 4's re-check then stops it on the replay guard (exit 4, a human-stop) with "local-only commits are not all above the origin tip this checkout last fetched", even though origin did not move. At the base the same batch stopped later, at tech-lead's non-fast-forward rejection, so the outcome is no worse, but the message points the owner at the wrong cause. This is worth a BACKLOG item: stacked update tasks whose lower member changes.
3. **a1fec1e's commit message** still says "dropping commits origin already has". A squash merge replaces it, so it only matters if the PR is merged with `merge` or `rebase`.
4. Review 1 note 4 still stands: rebase drops merge commits.
5. The implementer's out-of-scope note still stands, though the guard narrows it: a replay that passes the guard during an implementer or acceptance-test call is not seen by the manager's own-commit check.

## Coverage

- **Reviewed in full:**
  - `scripts/checkout.sh`: the whole diff, plus `decide_reconcile`, `guard_replay`, `replay`, `undo_replay`, `reconcile`, `cmd_task` (both paths), `reconcile_existing`, `reconcile_and_fetch`, `fetch_origin`, `sha_of`, `git_p`, the ERR trap, and `cmd_fetch`'s `fetch_origin`.
  - `tests/acceptance/test_checkout.py`: the whole branch diff, plus the helpers it uses (`advance_origin`, `rebase_origin`, `git_wrapper`, `fail_git`, `fail_check`, `snap`, `files`, the RepeatTest setUp).
  - `commands/manage.md`: Checkouts, Batch gate steps 1-4.
  - `agents/tech-lead.md`: description, steps 1-4.
  - `CHANGELOG.md`.
- **Read for context:** agents/implementer.md (Checkout), agents/acceptance-test.md (checkout calls), agents/rebase.md (cascade), docs/guide.md:132-143.
- **Not run:** no tests (review runs no acceptance tests). Test verdicts come from reading the tests and the implementer's mutation record.
- **How B1 was established:** by tracing the code (checkout.sh:383-386, :520-525) against the agents' call order, not by running a scenario.
- **Not available:** LSP.

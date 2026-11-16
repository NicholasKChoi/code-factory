# ENG-036 implementer 2 (Rework 1, against Re-spec 4)

- Branch: `eng-036-checkout-task-replay-local-commits`
- Tip: 661567f3c29ced67a012c329a40b163fb0709452 (one commit on top of a1fec1e)
- Base: origin/main d8c02d2 (unchanged since a1fec1e)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-036-checkout-task-replay-local-commits
- Status: **needs_review**

## Files touched (this pass)

- `scripts/checkout.sh`: new `guard_replay`. `cmd_task` reuse path records `prev` (origin/<branch> before `fetch_origin`) and passes it through `reconcile_existing` -> `reconcile_and_fetch` -> `reconcile` -> `decide_reconcile`; the new-clone path passes `""`. Comment on `decide_reconcile` names the globals `action` and `ahead`. Usage header `task` text and exit 4 line updated.
- `tests/acceptance/test_checkout.py`: 4 new guard tests and the `assert_guard_stop` and `unfetch_origin` helpers. `rewrite_origin_with_a_clashing_patch` is replaced by `commit_clashing_with_origin`, which puts the clashing local commit above the previous tip. `assert_replay_aborted` is now used by both conflict tests. Loop tests restore the previous tip between rows.
- `commands/manage.md`: step 1 now says patch-identical, describes the replay guard and its stop, uses `set -o pipefail && ...`, and calls the patch-id mismatch "expected and fail-safe". Step 4 gains a **Record origin's tip** post-push sync.
- `agents/tech-lead.md`: step 3 adds a sentence on the manager's post-push sync.
- `CHANGELOG.md`: the entry now says patch-identical, names the replay guard, and mentions the post-push sync.
- Ticket: all six Rework 1 boxes are ticked.

## Guard (scripts/checkout.sh `guard_replay`)

The guard is called from `decide_reconcile` only when `ahead > 0`. It runs before `reconcile` does anything: no dirty check, no checkout, no move has happened yet.

- `prev` is empty -> exit 4 with `<b> in <ck>: its local-only commits are not all above the origin tip this checkout last fetched (none); not replayed`.
- `merge-base --is-ancestor prev local`:
  - exit 1 -> exit 4 with the same message.
  - any other non-zero -> exit 1 `git merge-base failed`.
- `rev-list prev..local`:
  - a failure -> exit 1 `git rev-list failed`.
  - each `+` line of the cherry output must name a commit in that list; otherwise exit 4.
- Fail closed: membership is a positive check, so an empty or failed list can never pass. A failed `prev` read yields an empty `prev`, which stops the replay.

## Tests

- `commands.acceptance`: 267 tests, all pass (87.7 s).
- `commands.unit`: 71 tests pass, 18 skipped (discord.py absent).

New tests (RepeatTest) and what each encodes:

- `test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed` (criterion 3).
  - Setup: the upper checkout holds lower 1 (adds X), lower 2, upper, and a rework commit. Origin's main gets a squash of the lower branch, then "drop X". Origin's eng-up is rebased onto it.
  - Asserts: exit 4 with the guard message, and a snapshot (branch, HEAD, index, files) equal to before.
  - Precondition, asserted after the call: cherry marks lower 1, lower 2, and rework `+`.
- `test_no_previous_origin_tip_exits_4_unreplayed`: origin/eng-1 is deleted from the checkout before the call -> exit 4, snapshot equal.
- `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed`:
  - The first call stops on a dirty tree; the test asserts the call fetched the moved origin.
  - After cleaning the tree, the second call gets the guard's exit 4 with the snapshot equal.
- `test_failing_guard_reads_exit_1_leaving_the_branch`: rows for `merge-base --is-ancestor` and `rev-list`, each failing with exit 128 -> exit 1 with its message, snapshot equal, branch unchanged.

Reworked tests (the conflict path now reaches the rebase):

- `test_conflicting_replay_is_aborted_and_exits_4_leaving_everything_as_before`
- `test_conflicting_replay_from_another_head_restores_that_head`
- `test_failing_replay_steps_exit_non_zero_leaving_the_branch`

Each now uses `commit_clashing_with_origin`: origin fast-forwards f.txt, and a local commit edits f.txt above the previous tip. Both conflict tests use `assert_replay_aborted(done, before, tip, take)`.

`unfetch_origin()` was added to the loop rows of these tests and to `test_replay_needed_with_a_dirty_tree_or_...`. Without it, the second row is the repeat-call case and stops on the guard. Those loop tests were all written on this branch.

## Pre-existing test edits

None in this pass. Every test edited here was added at a1fec1e on this branch. The pre-existing-test edits from pass 1 stand as review 1 accepted them.

## Mutation checks

Each break was run by a script that restored `scripts/checkout.sh` in a `finally` block. `git diff --exit-code HEAD` was clean afterward, and the script dir was removed.

| # | Break | Test | Failed on |
|---|-------|------|-----------|
| M1 | checkout.sh from a1fec1e | squash | `0 != 4 : updated .../eng-up ...` (the replay ran, exit 0) |
| M1 | same | no-tip, repeat | `0 != 4 : updated ...` |
| M1 | same | failing reads | `0 != 1` (both rows) |
| M2 | drop the `[[ -n $prev ]]` stop | no-tip | `1 != 4` (git fails on an empty object name) |
| M3 | `(( rc != 1 )) \|\| rc=0` (a non-descendant passes) | repeat | `0 != 4 : updated` |
| M4 | skip the check that every `+` commit is in the list | squash | `0 != 4 : updated` |
| M5 | `rev-list` failure `\|\| true` | failing reads, rev-list row | `4 != 1` |
| M6 | drop the `rc == 0` die (merge-base 128 passes) | failing reads | `0 != 1 : updated` |
| M7 | record `prev` after `fetch_origin` | `test_local_only_commit_is_replayed_onto_an_advanced_origin` | `4 != 0` (guard message) |
| M8 | skip `rebase --abort` in `undo_replay` | both conflict tests | `1 != 4` |
| M9 | ignore an `--abort` failure | failing replay steps, abort row | `'git rebase --abort failed' not found` |

All breaks were undone.

## Bug regression

The squash test fails against first-implementation code (a1fec1e's checkout.sh) on `self.assert_exit(done, 4, ...)`: `AssertionError: 0 != 4 : updated .../eng-up <sha>`.

- Method: the current test file was run with `git show a1fec1e:scripts/checkout.sh` swapped in (M1).
- Command: `python3 -m unittest test_checkout.RepeatTest.test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed` from tests/acceptance.
- No separate scratch checkout was used. The pass-1 base regression record stands for criterion 1.

## Doc claims

- checkout.sh header (`task`):
  - "rebase onto origin/<branch> (commits patch-identical to one on origin are dropped)": `replay` runs plain `git rebase --no-fork-point refs/remotes/origin/<b>`, which drops patch-identical commits.
  - "The rebase runs only when the replay guard passes: the checkout held an origin/<branch> before this call's fetch (the previous origin tip), the branch descends from it, and every local-only commit is above it": `cmd_task` `prev=` before `fetch_origin`; `guard_replay`.
- checkout.sh exit 4: "local-only commits the replay guard stops (not all above the previous origin tip)": `guard_replay` `die 4` sites.
- checkout.sh `decide_reconcile` comment: "sets the globals action ... and ahead (the local-only commit count) for reconcile. <prev> is origin/<branch> as the checkout held it before this call's fetch, or empty": `decide_reconcile` body, `reconcile` die message, `cmd_task`.
- `guard_replay` comment: "Exits 4 unless every local-only commit in the cherry output is above <prev>. A squash-merged lower branch's commits sit below it, and a rebase would replay them over what origin changed since": the function body; the M4 squash test shows the replay.
- manage.md step 1:
  - "a reset when every local-only commit is patch-identical to one on origin": `decide_reconcile`, `ahead == 0` -> reset.
  - "The rebase runs only when the script's replay guard passes ... Otherwise the call exits 4 with nothing moved, as for a squash-merged lower branch whose individual commits the checkout still holds": `guard_replay`; squash test.
- manage.md step 1: "dropped as patch-identical to one on origin"; "exit 4 on a replay the guard stopped or a rebase that conflicted"; "`set -o pipefail && git -C ...`"; "that human-stop is expected and fail-safe" (the task stops and nothing is pushed).
- manage.md step 4, Record origin's tip:
  - Running `checkout.sh task` after a push makes the checkout's origin/<branch> the pushed head: `fetch_origin` in the reuse path.
  - "the next rework ... would stop on the replay guard ... which needs the origin tip the checkout last fetched": `guard_replay` with a stale or absent `prev`.
- tech-lead.md: "After you return, the manager runs `checkout.sh task` on each task you pushed, so its task checkout holds the pushed head as `origin/<branch>` for the next sync": manage.md step 4, Record origin's tip.
- CHANGELOG entry: restates the claims above.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint` via run.sh, shellcheck present): exit 0.

## Invariant check

- Rules agree across agents: holds.
  - manage.md steps 1 and 4 and tech-lead.md step 3 state the same sync and post-push rule.
  - A grep of agents/, commands/, pipelines/, references/, docs/, README.md for "exit 4", "diverged", "plain push", "already has", and "already on origin" finds no stale statement.
  - common.md:87 is unchanged, per the ticket.
- Merging stays gated: no gh call is added; the post-push sync only fetches.
- Plugin paths portable: the new manage.md command uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades: not touched.
- criticalPaths symbols `read_rows`, `judge_checkout`, `clear_scratch_path`: untouched.
- LESSONS destructive-step rule: every guard read fails closed (see Guard); M5 and M6 show it.

## Unverified assumptions added

None. The tests use real git; the git wrapper only injects failures.

## Out-of-scope findings

- None new. Review 1 note 5 still stands, though the guard narrows it: a replay that passes the guard during implementer-rework or acceptance-test calls still goes unseen by the manager's own-commit check.

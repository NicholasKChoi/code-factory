# ENG-036 implementer 1

- Ticket: ENG-036 (Bug), `checkout.sh task` replays local-only commits onto a moved origin
- Branch: `eng-036-checkout-task-replay-local-commits`, base `origin/main` (d8c02d2)
- Tip: a1fec1e997aeb0fc9d74725beee83652c557d133
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-036-checkout-task-replay-local-commits
- Status: **needs_review**

## Files touched

- `scripts/checkout.sh`: `decide_reconcile` sets `action=replay` (was `die 4`) and counts `+` lines with a read loop instead of `grep -c || true`. New `replay` runs the rebase with user config neutralized. New `undo_replay` aborts and restores the branch and HEAD, failing closed. `reconcile` gains a `replay` case. Usage header `task` text and exit 4 line updated.
- `tests/acceptance/test_checkout.py`: 6 new tests plus helpers in `RepeatTest`. Two divergence tests replaced. One precondition removed. `files()` extracted from `snap()` so a detached-HEAD snapshot works.
- `commands/manage.md`: Batch gate step 1 gets the Sync, the Own-commit list and the Own-commit check (with the patch-id context-line note). Step 2 scopes "non-zero exit stops the batch" to simplify's `checkout.sh fetch`. Step 4 gets the re-check before tech-lead. The Checkouts paragraph says the manager runs `checkout.sh task` too.
- `agents/tech-lead.md`: the `description:` frontmatter says "plain push of the branch the manager synced onto origin". The step 3 sentence is rewritten to the sync rule, and the no-force rule is kept.
- `CHANGELOG.md`: Unreleased entry.

## Tests

The acceptance harness is the test surface for scripts (no unit layer for checkout.sh). I ran it because the ticket changes a criticalPaths script.

- `python3 -m unittest discover -s tests/acceptance`: 263 tests, all pass.
- `python3 -m unittest discover -s bot/tests` (commands.unit): 71 tests, 18 skipped (discord.py absent), all pass.

New tests (RepeatTest), with the invariant each encodes:
- `test_local_only_commit_is_replayed_onto_an_advanced_origin`: the result descends from origin, holds only the local commit above it, and has both changes. It prints `updated <path> <tip>`, HEAD stays on the branch with a clean tree, and `git push --dry-run` succeeds (fast-forward).
- `test_rework_on_a_rewritten_origin_is_replayed_without_duplicating_old_base_commits`: only `rework` sits above the rewritten origin. `origin/main..eng-1` is exactly `rework, eng-1, new base` (no duplicate).
- `test_conflicting_replay_is_aborted_and_exits_4_leaving_everything_as_before`: exit 4 with the message naming the branch and "conflicted". The snapshot (heads, HEAD, index, config, files) is equal, and no `rebase-merge`/`rebase-apply` remains.
- `test_conflicting_replay_from_another_head_restores_that_head`: subtests for HEAD on another branch and for a detached HEAD. HEAD (sha and symbolic name), heads, index and files are restored.
- `test_replay_ignores_signing_update_refs_and_hooks_from_git_config`: with `commit.gpgSign=true`+`gpg.program=false`, `rebase.updateRefs=true` and a failing `pre-rebase` hook via `core.hooksPath`, the replay still succeeds and the other branch `lower` is not moved.
- `test_replay_needed_with_a_dirty_tree_or_an_overwritten_untracked_file_exits_4_unmoved`: guards fire with their own messages ("uncommitted changes", "untracked g.txt") before any move, and the snapshot is equal.
- `test_failing_replay_steps_exit_non_zero_leaving_the_branch`: a failing `rebase -q` exits 4 with the snapshot equal. A failing `rebase --abort` exits 1 with "git rebase --abort failed", does not print the exit-4 message, and leaves the branch ref unchanged.

Committer identity: the fixture sets `user.name`/`user.email` through `GIT_CONFIG_GLOBAL` (fixture.py `Scratch.__init__`), so the replays commit with that identity.

## Pre-existing tests edited

All edits are allowed by the ticket's "Existing tests" rule: a test of the changed behavior gets the new outcome, and guard tests keep their assertions.
- `test_checkout.py:RepeatTest.test_diverged_with_local_only_commits_exits_4_untouched`: replaced by `test_local_only_commit_is_replayed_onto_an_advanced_origin` (same setup, the new expected outcome).
- `test_checkout.py:RepeatTest.test_cherry_is_consulted_so_a_rewritten_remote_with_new_patches_exits_4`: its setup (origin rewritten with a clashing patch) became the helper `rewrite_origin_with_a_clashing_patch`. The test is now `test_conflicting_replay_is_aborted_and_exits_4_leaving_everything_as_before`, which still asserts exit 4 and an equal snapshot, with the new message and no rebase state.
- `test_checkout.py:RepeatTest.test_failing_cherry_exits_1_keeping_local_commits`: removed the precondition line `self.assertEqual(self.task("eng-1").returncode, 4)`, because that call now replays and moves the branch. The guard assertions (exit 1, "git cherry failed", tip kept, `l.txt` kept) are unchanged.
- `CheckoutCase.snap`: the file walk moved into a new `files()` helper. Behavior is unchanged.

## Bug regression

- I ran the tests at base d8c02d274b9def08604e179b9037b684dae07189 in scratch `regress-eng-036` with the new test_checkout.py copied in. The command was `python3 -m unittest test_checkout.RepeatTest.test_local_only_commit_is_replayed_onto_an_advanced_origin test_checkout.RepeatTest.test_rework_on_a_rewritten_origin_is_replayed_without_duplicating_old_base_commits`.
- Both fail at base in `assert_replayed` -> `ok()`: `AssertionError: 4 != 0 : checkout.sh: eng-1 and origin/eng-1 diverged with 1 local-only commit(s) in ...`.
- Scratch removed.

## Mutation checks

For each check: the mutation, the test, the failure it caused. Each ran against a copy of checkout.sh, and the original was restored after each one (script confirmed `restored: True`). The committed file is the unmutated one.
- M1 `decide_reconcile` `action=replay` -> `die 4`: `test_local_only...` and `test_rework...` failed with `AssertionError: 4 != 0`.
- M2 drop `-c commit.gpgSign=false` (`replay`): `test_replay_ignores...` failed with `4 != 0 : ... gpg failed to sign the data`.
- M3 drop `-c rebase.updateRefs=false`: `test_replay_ignores...` failed on the `refs/heads/lower` sha assertion.
- M4 drop `-c core.hooksPath=/dev/null`: `test_replay_ignores...` failed with `4 != 0 : ... pre-rebase hook refused`.
- M5 skip `rebase --abort` (`undo_replay`): both conflict tests failed with `1 != 4`.
- M6 ignore an abort failure (`die 1` -> `true`): `test_failing_replay_steps...` (abort row) failed because "git rebase --abort failed" was not found.
- M7 skip the branch-HEAD restore: `test_conflicting_replay_from_another_head...` (branch) failed with HEAD tuple `refs/heads/eng-1 != refs/heads/side`.
- M8 skip the detached-HEAD restore: same test (detached) failed on the HEAD tuple.
- M9 no untracked guard for replay (`reconcile`): `test_replay_needed...` (untracked) failed because "untracked g.txt" was not found.
- M10 no dirty guard for replay: `test_replay_needed...` (dirty) failed because "uncommitted changes" was not found.
- M11 always abort, even with no rebase in progress: `test_failing_replay_steps...` (rebase -q row) failed with `1 != 4`.
- M12 never count `+` lines (falls to reset): `test_local_only...` failed with `[] != ['local']`, which shows the local commit was lost.

No test covers `-c rerere.enabled=false`, `rebase.autoStash=false`, `rebase.autoSquash=false` or `core.editor=true`:
- autostash cannot be reached, because the dirty guard runs first.
- autosquash and the editor apply only to interactive rebases.
- rerere would need a recorded resolution; I judged that fixture too heavy.

## Codegen, build, lint

- codegen and build are not set in REPO.md.
- lint (`commands.lint`, shellcheck present at /usr/bin/shellcheck): exit 0, no output.
- `git diff --stat origin/main` shows only the five files above. No stray tool changes.

## Doc claims

- checkout.sh header, quoted: "fast-forward; when diverged, reset when `git cherry` finds no local-only commits, else rebase onto origin/<branch> (commits origin already has are dropped). A rebase that fails is aborted, leaving the branch, HEAD, and tree as they were, exit 4."
  - What makes it true: `decide_reconcile`, `replay`, `undo_replay`, and the `reconcile` replay case.
  - The drop of commits origin already has is git rebase's default patch-equivalence skip, shown by the rework test.
  - "aborted, leaving ... as they were" holds only when `undo_replay` succeeds; otherwise it exits 1. The exit-1 line already covers "git or filesystem failure".
- Exit 4, quoted: "or a rebase of local-only commits onto origin/<branch> that conflicted or failed (aborted)". Source: the `reconcile` replay case `die 4`.
- `replay` comment, quoted: "User config that would change a plain rebase (rerere resolving a conflict, autostash, moving other branches, signing, hooks) is off." Source: the `-c` flags in `replay`.
- `undo_replay` comment, quoted: "Puts the branch, HEAD, and tree back ...; exit 1 when it cannot." Source: `undo_replay` body.
- manage.md step 1, "It brings the branch onto an `origin/<branch>` ...: a fast-forward, a reset when origin already has every local commit, or a rebase of the local-only commits onto it". Source: `reconcile` cases ff, reset (cherry finds no `+`), replay.
- manage.md, "A patch-id also hashes the context lines, so a rebase onto a base that changed lines next to a task's hunks changes its list without a conflict". Source: the spec-gate-3 note; `git patch-id --stable` hashes the diff, including context lines.
- The manage.md step 1/2/4 and tech-lead.md process prose follows the ticket Scope text (respec 3). It makes no code claims beyond the `checkout.sh task` output (`updated`/`reused <path> <sha>`, from `reconcile_existing`).

## Invariant check

- Rules agree across agents: manage.md (steps 1, 2 and 4, Checkouts) and tech-lead.md (description and step 3) state the same rule.
  - Sync happens in step 1, before simplify and suite.
  - A changed own-commit list is a human-stop.
  - Update tasks are re-checked before tech-lead.
  - A plain push suffices only for a branch origin has not moved since that check.
  - Never force-push.
  - The grep of agents/commands/pipelines/references/docs/README finds no other statement about exit 4 on divergence or plain push. `references/common.md` Checkouts is not edited, per the ticket.
- Merging stays gated: no push, PR, or merge is added. The rebase is local to the checkout.
- Destructive-step rule (LESSONS):
  - The rebase is decided by the git cherry exit (fail closed, exit 1) and the `+` count (a read loop, no `grep -c || true`).
  - The dirty and untracked guards run first.
  - A rebase failure, then the abort, branch sha read, and symbolic-ref read in `undo_replay`, each fail closed with exit 1, and the HEAD restore checkout dies on failure.
- State upgrades: no REPO.md field, state file or layout change.

## Unverified assumptions added

None. The tests run real git: rebase, abort, a gpg failure via `gpg.program=false`, and a real hook.

## Out-of-scope findings

- As spec-gate-3 noted, `checkout.sh task` calls by implementer rework or acceptance-test now replay silently, where they used to exit 4. The Batch gate own-commit check only covers the manager's own sync calls.
- `undo_replay` restores the original HEAD only when `symbolic-ref` read it in `reconcile`. If that read failed, `reconcile` treats the HEAD as detached, so a failed replay would detach HEAD at the old sha instead of returning to the old branch. Nothing is lost, and this matches the existing "failing symbolic-ref read is treated as a detached head" behavior.

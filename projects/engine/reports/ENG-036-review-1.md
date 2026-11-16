# ENG-036 review 1

- Branch: `eng-036-checkout-task-replay-local-commits`, tip a1fec1e997aeb0fc9d74725beee83652c557d133, base `origin/main`
- Mode: full review (risk high; `scripts/checkout.sh` is a criticalPaths file)
- Verdict: **NEEDS_SPEC**

## Spec gaps (NEEDS_SPEC)

### S1. A squash-merged lower branch's commits are replayed, and can bring back code that main has since deleted

`scripts/checkout.sh:378-386` (`decide_reconcile`) and `:368-375` (`replay`) do what the Scope asks:
when `git cherry` finds `+` commits, they rebase `origin/<b>..<b>` onto `origin/<b>`. That only drops
commits that are **patch-identical** to commits on origin. The ticket's motivating case is "the rebase
agent force-pushes a rewritten upper branch once the lower PR merges", and this repo merges with
`autoMerge.method: squash`. The upper task checkout still holds the lower branch's individual commits
(L1, L2 ...). Origin holds only the squash commit S, so `git cherry` marks every L commit `+`, and the
rebase replays them onto S.

I checked this with git 2.43 in a throwaway repo, using the same `git rebase -q --no-fork-point
refs/remotes/origin/upper`. Lower has L1 (adds line X) and L2 (adds Y). Lower is squash-merged as S,
then a later main commit M deletes X. The rebase agent rewrites upper onto main (S, M, U1'), and the
task checkout has rework R on the old base.
- `git cherry`: `+ L1`, `+ L2`, `- U1`, `+ R`.
- The rebase exits 0. L2 is dropped ("patch contents already upstream"), and L1 is replayed as a new
  non-empty commit.
- `origin/upper..upper` = `R, L1`. `a.txt` contains X again: the replay silently undid M's deletion
  in the upper PR. `checkout.sh task` would print `updated ...` and exit 0.
- Before this change, the same call exited 4 (`diverged with 3 local-only commit(s)`), which was a
  safe stop.
- Without M, both L1 and L2 replay as non-empty commits. The tree nets out, but the upper PR carries
  the lower task's commits again.

The manager's Batch gate own-commit check (manage.md step 1) catches this only when the manager's
sync is the first `checkout.sh task` call after the move. An implementer-rework or acceptance-test
call that comes first replays silently. The manager's pre-call record is then already taken against
the new origin, so the before and after lists are equal (or the tip has not moved), and the
resurrected line reaches the PR through a plain fast-forward push.

Criterion 2 ("old-base commits are not duplicated") is tested only for a rewrite with the same
patches (`rebase_origin`, test_checkout.py:124). It does not cover the squash-cascade rewrite that
the Context names as the cause.

**What the spec must decide** (ticket author, re-spec; it touches the "replay those commits" line of
Scope, criterion 2, and the state diagram): which commits a replay carries. Options:
- (a) Replay only the commits above the `origin/<branch>` tip recorded before the call's fetch:
  `git rebase --onto origin/<b> <pre-fetch origin/<b>>`. This is the rebase agent's own replay-base
  rule (agents/rebase.md Cascade step 1). Exit 4 when the branch does not descend from that old tip,
  or when no pre-fetch tip exists.
- (b) Keep the cherry-based rebase, but exit 4, as today, when any `+` commit is not above the
  pre-fetch origin tip.

In both cases, add a criterion and a test with a squash-merged lower branch (cherry `+` on the lower's
commits) whose result holds only the rework commits. Also decide whether "commits origin already has
are dropped" (checkout.sh header line 12, CHANGELOG, and manage.md step 1 "every local commit dropped
as already on origin") should say "patch-identical commits". As written it claims more than a rebase
does when origin has the change only in squashed form.

## Blocking findings

None beyond S1. The implementation matches the Scope as written. The rest of the review found only
non-blocking notes.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Local-only commit over an advanced origin is replayed, `updated`, exit 0, push is fast-forward | pass | `test_local_only_commit_is_replayed_onto_an_advanced_origin` (`assert_replayed`: ok + `updated` line, ancestry, `own_commits == ["local"]`, `push --dry-run`). Fails at base with 4 != 0 (implementer regression record). |
| 2 | Rewritten origin (same patches): only rework above origin, no duplicates | pass as written; see S1 | `test_rework_on_a_rewritten_origin_...` asserts `origin/main..eng-1 == [rework, eng-1, new base]`. Does not hold for a squash-merged lower branch (S1). |
| 3 | Conflicting replay exits 4, names the branch, everything unchanged, no rebase in progress; abort skipped or ignored fails a test | pass | `test_conflicting_replay_is_aborted_...`, `test_conflicting_replay_from_another_head_...` (branch and detached), abort-failure row in `test_failing_replay_steps_...`; mutations M5 to M8 recorded. |
| 4 | Dirty tree or overwritten untracked file exits 4 before any move | pass | `test_replay_needed_with_a_dirty_tree_or_...` asserts the guard's own message (not the replay message) and an equal snapshot. Code: `reconcile` dirty check covers `action != none`, and `guard_untracked local_sha -> origin` runs before checkout and replay. |
| 5 | Failing git step in the replay path exits non-zero and leaves the branch | pass | `test_failing_replay_steps_exit_non_zero_leaving_the_branch` (`rebase -q` row exit 4 with equal snapshot; `rebase --abort` row exit 1 with ref unchanged); `test_failing_cherry_exits_1_...` kept. |
| 6 | Unchanged ff, reset, no-move | pass | `test_fast_forward_...`, `test_rebased_origin_with_same_patches_resets_to_origin`, `test_repeat_reuses_...`, `test_reuse_when_origin_branch_is_absent_...` unedited; `decide_reconcile` paths for none, ff, and reset unchanged except that the `+` count is now a read loop. |
| 7 | (respec 2) No doc still says divergence exits 4, plain push without the sync condition, or only agents run `checkout.sh task` | pass | grep of agents/, commands/, pipelines/, references/, docs/, README.md: header lines 11-13 and 77-78 updated, tech-lead.md description and step 3 updated, manage.md Checkouts line 456 updated; common.md:87 unchanged per ticket. |
| 8 | (respec 3) Step 1 sync bottom-up, pre-call record, skip on recorded head, stopped sync removes task and dependents | pass | manage.md:762-781. |
| 9 | (respec 3) Own-commit check defined; no review or acceptance re-run; review.md and Checkouts review row unchanged | pass | manage.md:782-793, :774-775; agents/review.md not in diff. |
| 10 | (respec 3) Step 4 re-check, move definition, suite re-run at most once, human-stops | pass | manage.md:851-861. |
| 11 | (respec 3) tech-lead.md states the same rule and still forbids force | pass | tech-lead.md:3, :103-111. |
| 12 | No INVARIANTS.md regressions | pass | see below |

Bug checks:
- The regression record shows both replay tests failing at base d8c02d2 on `ok()` with
  `4 != 0 ... diverged with 1 local-only commit(s)`, which is the assertion that names the bug.
- The fix is in `decide_reconcile`/`reconcile`, the cause the ticket names.

Pre-existing test edits:
- The two divergence tests were replaced with the new outcome, and the precondition line in
  `test_failing_cherry_...` was removed. All of these fall under the ticket's existing-tests rule.
- The guard tests keep their assertions.
- `snap` was refactored into `files()` with no change in behavior.

## Invariants touched

- Rules agree across agents: holds. manage.md steps 1, 2, and 4 and Checkouts agree with
  tech-lead.md's description and step 3. Step 2 now scopes "non-zero exit stops the batch" to
  simplify's `checkout.sh fetch`. docs/guide.md and README.md make no statement about the sync.
- Merging stays gated: holds. The diff adds no gh pr create, ready, or merge call. The rebase is
  local to the checkout.
- Plugin paths stay portable: holds. The new manage.md command uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades: not touched. No REPO.md field, state file, or layout change.
- criticalPaths symbols (`read_rows`, `judge_checkout`, `clear_scratch_path`): untouched by the diff.
- LESSONS destructive-step rule: holds for the code as written.
  - `git cherry` fails closed.
  - The `+` count is a read loop, no longer `grep -c || true`.
  - Every `undo_replay` read (abort, branch sha, symbolic-ref) and both HEAD restores die on failure.
  - The dirty and untracked guards run before the checkout and the rebase.

spec-checklist: Contracts (no Key-surface names changed), Scope (no Out-of-scope work; no invented
constant), Naming (`replay`, `undo_replay` state intent), Engine invariants: all pass.

## Lint

`commands.lint` run in the scratch (shellcheck present): exit 0, no output.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; section skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. `tests/acceptance/test_checkout.py`: `assert_replay_aborted` has a single caller. The test that
   should also use it, `test_conflicting_replay_from_another_head_restores_that_head`, repeats its
   exit-4, ref, and `rebase-merge` assertions inline. Use the helper in both, or inline it.
2. `commands/manage.md:786`: the own-commit command is `set -o pipefail; git ... | git patch-id
   --stable`, a `;` chain with a pipe. common.md Shell commands allows one plain command or a short
   `&&` chain, so the permission checker may stop a headless drive pass on it.
   `set -o pipefail && ...` reads the same and fits the rule.
3. `scripts/checkout.sh:368`: `ahead` changed from a local in `decide_reconcile` to a global, read
   by `reconcile`'s die message. The repo already shares `action` this way, so it is consistent, but
   the comment on `decide_reconcile` names only `action`.
4. A replay drops merge commits on the local branch: rebase runs without `--rebase-merges`. The
   ticket's Ruled out section already keeps merges off task branches.
5. The implementer's out-of-scope finding stands, and S1 makes it concrete: replays run by the
   implementer or acceptance-test are never seen by the manager's own-commit check.

## Coverage

- Reviewed in full:
  - `scripts/checkout.sh`: diff, the header, `decide_reconcile`, `replay`, `undo_replay`,
    `reconcile`, `reconcile_existing`, `reconcile_and_fetch`, and the new-clone path in `cmd_task`.
  - `tests/acceptance/test_checkout.py`: the diff and the helpers it uses (`advance_origin`,
    `rebase_origin`, `fail_git`, `fail_check`, `snap`).
  - `commands/manage.md`: Checkouts and Batch gate steps 1-4.
  - `agents/tech-lead.md`: description and steps 3-4.
  - `CHANGELOG.md`.
  - Read for context: `agents/rebase.md`.
- Grep for related rule statements across agents/, commands/, pipelines/, references/, docs/, and
  README.md.
- The test suite was not run (review runs no acceptance tests). The test verdicts come from reading
  the tests and the implementer's mutation record.
- The squash-cascade behavior was checked by hand with plain git in a temp repo, not with
  checkout.sh itself. The git command is the same one `replay` runs.
- LSP was not available.

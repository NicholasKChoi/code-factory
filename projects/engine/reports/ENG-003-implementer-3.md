# ENG-003 implementer 3 (Rework 2)

- Ticket: ENG-003, rework pass for Rework 2 (review-2 finding 1)
- Branch: eng-003-checkout-sh-task-fetch-remove
- Tip: e0b5570760547bd7f46d1b4ce49d07b8d05c7229 (one commit on top of 9440f9b)
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-003-checkout-sh-task-fetch-remove
- Status: **needs_review**

## Files touched

- `scripts/checkout.sh`: `is_dirty`, `untracked_hit`, `decide_reconcile`, and `guard_untracked` now fail closed (exit 1, prefixed message) when the git read fails.
- Ticket: ticked the three Rework 2 boxes.
- `.verify/` (untracked, not committed, as in earlier passes): added 5 verification cases and 5 mutations.

## Changes (per Required fix)

- `:292` cherry: `cherry=$(git -C "$ck" cherry ...) || die 1 "git cherry failed in $ck"`, then `ahead=$(grep -c '^+' <<<"$cherry" || true)`. This is the review's code, verbatim.
- `is_dirty`: `out=$(git status ...) || die 1 "git status failed in $1"; [[ -n $out ]]`. This is the review's code. It is called directly, not inside `$(...)`, so `die` exits the script even from the `if ... && is_dirty` condition.
- `:273` diff: the added-path list is read with `mapfile -d '' -t added < <(git ... diff -z ...)`, followed by `wait $! || die 1 "git diff failed in $ck"`. bash 5.2 supports this.
- `:269` ls-files --others: `others=$(git ... ls-files --others ...) || die 1 "git ls-files failed in $ck"`.
- One more change was needed for the review's fixes to work. `guard_untracked` called `hit=$(untracked_hit ...)`, so a `die 1` inside `untracked_hit` only ended that subshell, and the `if` read its exit 1 as "no hit". `untracked_hit` now sets `hit` (the caller's local) and returns 0 or 1, and `guard_untracked` calls it in its own shell. The "subshell" mutation below shows the old form fails open.
- I left the tracked-path `ls-files` check at `:270` unchanged. It already fails closed: an empty output counts as a hit, so the run exits 4. Review did not flag it.

## Tests

- `.verify/test_verify_checkout.py`: 43 tests OK. 5 are new (in `Repeat`):
  - `test_cherry_failure_keeps_local_commits`: control run exits 4. With `git cherry` failing: exit 1, `git cherry failed` in stderr, HEAD still at L, `l.txt` present.
  - `test_status_failure_keeps_edit`: rebased-origin reset layout plus an edited tracked `f.txt`. Control run exits 4. With `git status` failing: exit 1, `f.txt` still reads `dirty edit\n`, HEAD at the old sha.
  - `test_diff_failure_ff`: untracked `foo/x`, and origin adds file `foo` (ff move). Control run exits 4. With `diff -z` failing: exit 1, `git diff failed` in stderr, HEAD unchanged, `foo/x` kept.
  - `test_diff_failure_reset`: the same layout on the reset path.
  - `test_ls_files_failure_reset`: the same reset layout, with `ls-files --others` failing. Exit 1, `git ls-files failed` in stderr, nothing lost.
  - `git_wrapper` moved from `Create` to `Base` so `Repeat` can use it.
- `commands.lint`: pass.
- `commands.unit`: 67 OK (18 skipped).
- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`): 27 OK.

## Mutation checks

All run by `.verify/mutate.py`, which restores the script afterwards. `git diff` was clean apart from the intended change before the commit.

| break (`scripts/checkout.sh`) | test | failing assertion |
|---|---|---|
| cherry line back to `... \| grep -c '^+' \|\| true` (`:301-302`) | test_cherry_failure_keeps_local_commits | `0 != 1` (the run reset and exited 0) |
| `is_dirty`'s `\|\| die` changed to `\|\| true` (`:255`) | test_status_failure_keeps_edit | `0 != 1` |
| `wait $! \|\| die` dropped (`:264`) | test_diff_failure_reset | `0 != 1` |
| same break | test_diff_failure_ff | git's own refusal gives exit 1, so the `git diff failed` message assertion fails |
| ls-files `\|\| die` changed to `\|\| true` (`:276`) | test_ls_files_failure_reset | `0 != 1` |
| `guard_untracked` back to `hit=$(untracked_hit ...)` (`:311`) | test_diff_failure_reset, test_ls_files_failure_reset | `0 != 1` |

Every break was undone.

I updated one older mutation ("untracked dir at added path") to the reshaped line. It still fails both `test_untracked_dir_*` tests.

Two older race mutations ("race pre-check and no-clobber" and "race pre-check" alone) still report PASSED (bad). This is unchanged from earlier passes: the two race layers each cover the other, and removing both fails the test.

## Doc claims

- The comment on `untracked_hit` says: "Sets hit to the first untracked file in the tree that moving from one commit to another would overwrite. Runs in the caller's shell so a failed git read exits instead of reading as no hit."
  - True by `untracked_hit` (it assigns `hit=` and returns 0) and `guard_untracked` (it calls it without `$(...)`).
  - The second sentence names the alternative a reader would otherwise bring back. The subshell mutation shows that alternative fails open.
- The commit message describes the four guards. Each is backed by the code at the lines above.

## Invariant check

- **Merging stays gated:** holds. No `gh` call and no push were added.
- **Rules agree across agents:** holds. No header change was needed, because exit 1 already covers "git or filesystem failure".
- **State upgrades are never skipped:** not touched.

## Other

- Unverified assumptions added: none. The tests fake git failures with a wrapper, and the code relies only on a non-zero exit, which needs no new assumption.
- Codegen and build: not set in REPO.md.
- Pre-existing tests edited: none.
- Out-of-scope findings: none new.
- Processes: nothing was left running.

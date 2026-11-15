# batch ENG-005 tech-lead 1

Decision: **OPENED** - no blockers, no untested hotspots. One draft PR.

## PRs (bottom to top)

- ENG-005: https://github.com/NicholasKChoi/code-factory/pull/37 - base `main`, head `eng-005-migration-005-task-clones` at d3638a81faca45e3cee4b3918ae2fa42f3fb8703, draft.

### Merge risk
**high** - a revert does not undo it: the required migration rewrites the `.git` of every in-flight task checkout on each owner's machine at upgrade, and deletes detached legacy worktrees.

### Review focus
- [`scripts/checkout.sh:721-735`](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR721-R735) - a task worktree in the middle of a rebase has a detached HEAD. If the operation-marker check runs after the detached check, or misses a marker, the detached row `rm -rf`s it with the owner's in-progress work - check that the marker loop runs before the HEAD parse and covers every marker git writes to the worktree's admin dir - pinned by [`tests/acceptance/test_task_clones_migration.py`: test_detached_worktree_with_an_operation_marker_is_skipped_not_removed](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-c87fc19c980145db1e460c8c4b13ef21b3976a359175147bda24f20df17c3e5bR383-R403)
- [`scripts/checkout.sh:761-769`](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR761-R769) - the `.git` swap is the one non-atomic step. A failed `mv` after the `.git` file is removed would leave a work tree with no repository - check that the original `gitdir:` line is written back before exit 1, and that `git reset -q` keeps tracked edits and untracked files - pinned by [`tests/acceptance/test_task_clones_migration.py`: test_failed_move_of_the_new_git_restores_the_original_git_file](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-c87fc19c980145db1e460c8c4b13ef21b3976a359175147bda24f20df17c3e5bR525-R537)
- [`scripts/checkout.sh:819-826`](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR819-R826) - in the sandbox, a worktree's `.git` file is a read-only bind mount. If the mount check ran per worktree instead of before the loop, a run would convert some worktrees and then fail halfway - check that every legacy `.git` is tested before any conversion - pinned by [`tests/acceptance/test_task_clones_migration.py`: test_mount_point_with_a_space_stops_the_run_before_any_change](https://github.com/NicholasKChoi/code-factory/pull/37/files#diff-c87fc19c980145db1e460c8c4b13ef21b3976a359175147bda24f20df17c3e5bR473-R480)

How I confirmed each pin: I read each test's assertions, and they assert the outcome. The marker test checks the skipped line, an unchanged snapshot, and that the admin dir still exists, for all five markers. The mv test checks that the `.git` file is byte-equal, the snapshot is unchanged, and stdout is empty. The mount test checks exit 3, and that both the earlier and the target worktree are still legacy and unchanged. Acceptance-test's mutation log (`ENG-005-acceptance-test-1.md`) records that emptying the marker list, removing the restore, and changing `exit 3` to continue each fail these tests.

## What I reviewed

- Range: `origin/main` 1d369b7 to d3638a8 (3 commits: fc34620, 052e4d4, d3638a8). The stack is a single branch whose diff holds only this task.
- Files: `scripts/checkout.sh` +217/-19, `migrations/005-task-clones.sh` +43, `templates/REPO.md` +2/-2, `CHANGELOG.md` +7, `tests/acceptance/test_task_clones_migration.py` +799, `tests/acceptance/test_checkout.py` -1. Reviewable logic: +262/-21.
- Checked against these invariants:
  - State upgrades: migration `required: yes`, `stateVersion: 5`, and 005 is the highest migration.
  - Rules agree: the header contract matches the exit codes and output lines. `upgrade.md`'s handling of exit 3 with `normal-shell:` and of `cleanup:` lines matches what the migration emits.
  - Merging gated: no `gh` call and no push.
  - No open questions exist in PROJECT.md or the ticket.
- Read the rest of the acceptance tests for the ConvertBranchWorktree, ConvertClassification, and ConvertSafety rows.

## Non-blocking notes

1. A detached legacy worktree in the middle of a `git bisect` has no rebase, merge, cherry-pick, or revert marker, so the detached row deletes it. Committed work survives on the code repo's branch; only uncommitted files would be lost. Bisect in a task worktree is unlikely. If wanted, adding `BISECT_LOG` to the marker list is a follow-up.
2. When `git reset -q` fails after a successful swap (`checkout.sh:769`), the run exits 1 before it removes the admin dir. The code repo then still records the branch as checked out in a worktree whose `.git` is now a directory, so `git worktree prune` will not clear it. This needs manual `rm -rf`, and the error message does not say so. It is rare.
3. `mv -T` and `realpath -m` are GNU-only. `checkout.sh` already depended on `realpath -m` before this change. On macOS, every branch worktree would hit the mv-restore path and exit 1 safely. The migration's `"${args[@]}"` with an empty array under `set -u` breaks on bash 3.2, which would print the `allow.sh` cleanup line instead of running it. Neither loses data.
4. The PR body edit was done with `gh api -X PATCH repos/NicholasKChoi/code-factory/pulls/37`, as the manager instructed.

## Things the manager should know

- `git push` over SSH hung in this sandbox: `ssh git@github.com` never answered, and `git ls-remote origin` timed out. I killed the recorded push PIDs (11251, 11253) and pushed over HTTPS instead, with `gh auth git-credential` as the credential helper and the same commit and no new commits. The remote branch tip is confirmed d3638a8 through the API. I set the local branch's upstream to `origin/eng-005-migration-005-task-clones` with `update-ref` and `--set-upstream-to`. Babysitter and rebase agents that push over SSH may hit the same hang.
- I created no worktree, and no process I started is still running.

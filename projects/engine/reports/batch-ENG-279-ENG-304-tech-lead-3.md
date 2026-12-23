# Tech-lead gate: batch ENG-279 to ENG-304

## Decision

No blockers and no untested hotspots. I pushed all five branches and opened five standalone draft PRs, each based on `main`.

One deviation: the first `pr.sh create` for ENG-286 failed with `failed: gh pr create: Post "https://api.github.com/graphql": net/http: TLS handshake timeout`. `gh pr view eng-286-port-locate` then showed that no PR existed for the branch. I retried the create once and it succeeded (#388). That is why ENG-286's PR number is above the others.

## Opened PRs

All five PRs are standalone. The order below is the batch order.

### ENG-279: https://github.com/NicholasKChoi/code-factory/pull/384 (base main, new, head 6bc38130e2ffbc72f770ae693aac0981d69225cd)

## Merge risk
**medium** - changes the CLI that the tech-lead and rebase agents call to open PRs and rewrite bodies and footers (public surface); all callers move in this PR, and a revert restores `pr.sh`.

## Review focus
- [`scripts/pr.py:184-212`](https://github.com/NicholasKChoi/code-factory/pull/384/files#diff-2ab79939e5ac81271525758551d8d286da13e38939204cda547d5817c293bb52R184-R212) - a splice that loses the text above the stack marker, or a failed `gh pr view` treated as an empty body, would overwrite a PR description with the footer alone - check that a non-zero read raises before any PATCH and that the kept prefix is compared to the raw body - pinned by [`tests/acceptance/test_pr.py`: test_failed_read_sends_no_patch, test_keeps_the_text_above_the_marker_and_replaces_the_block](https://github.com/NicholasKChoi/code-factory/pull/384/files#diff-2d22ea0b58d7c364d1bb14c181e947217b0899f1e88aeb1ea1406c77e3291384R270-R301)

### ENG-286: https://github.com/NicholasKChoi/code-factory/pull/388 (base main, new, head bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02)

## Merge risk
**medium** - changes the CLI every command and `run.sh` call first to find the state dir (public surface); all callers move in this PR, and a revert restores `locate.sh`.

## Review focus
No hotspots: a one-function port whose every resolution branch (env, relative and absolute `stateDir`, default, legacy) the model test and `tests/acceptance/test_locate.py` assert by printed path.

### ENG-295: https://github.com/NicholasKChoi/code-factory/pull/385 (base main, new, head 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa)

## Merge risk
**medium** - changes the CLI `/code-factory:init` calls to create the state dir (public surface); the state layout is unchanged and a revert restores `init-state.sh`.

## Review focus
No hotspots: each create path (origin, local branch, new) and the exclude and worktree branches are driven against a real bare origin by the model test and asserted by output line and resulting clone config in `tests/acceptance/test_init_state.py`.

### ENG-296: https://github.com/NicholasKChoi/code-factory/pull/386 (base main, new, head ab88ff18a50b4189e3cd14b6a846df0fdc304429)

## Merge risk
**high** - rewrites a critical-path script whose run replaces a state dir's `.git` and deletes the code repo's worktree admin dir; a defect in a run is not undone by reverting this PR.

## Review focus
- [`scripts/migrate-state.py:78-95`](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-64d2dbb6f70af6198d65e13f07bf51a1b60d10f02c050790d11acd1ef8fb974fR78-R95) - a git failure that does not stop the run before `os.unlink`, or an unlink failure that falls through, would leave a state dir with no `.git` - check every pre-swap git call raises and an unlink `OSError` returns exit 3 with the `.git` file intact - pinned by [`tests/acceptance/test_migrate_state.py`: test_each_pre_move_git_failure_stops_the_run_with_the_old_git_file_in_place, test_an_unlink_of_the_git_file_failing_with_ebusy_exits_3](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-2bb5983839fa913058cae1937359627cad6851389312afc7805e77603d507006R104-R188)
- [`scripts/migrate-state.py:101-105`](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-64d2dbb6f70af6198d65e13f07bf51a1b60d10f02c050790d11acd1ef8fb974fR101-R105) - `rmtree(gitdir)` on a wrong path (the common dir instead of the worktree's git dir) would delete the code repo's history or another worktree - check `gitdir` comes from `--git-dir`, not `--git-common-dir` - pinned by [`tests/acceptance/test_migrate_state.py`: test_the_code_repo_and_its_other_worktree_survive](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-2bb5983839fa913058cae1937359627cad6851389312afc7805e77603d507006R247-R260)
- [`scripts/migrate-state.py:42-54`](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-64d2dbb6f70af6198d65e13f07bf51a1b60d10f02c050790d11acd1ef8fb974fR42-R54) - a mount-table match that misses the sandbox's bind mount would start the conversion inside a sandbox - check field 5 is compared whole with `\040` decoded - pinned by [`tests/acceptance/test_migrate_state.py`: test_a_mount_at_the_git_file_exits_3_before_any_git_call, test_a_mount_point_other_than_the_git_file_converts_normally](https://github.com/NicholasKChoi/code-factory/pull/386/files#diff-2bb5983839fa913058cae1937359627cad6851389312afc7805e77603d507006R137-R169)

### ENG-304: https://github.com/NicholasKChoi/code-factory/pull/387 (base main, new, head 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f)

## Merge risk
**medium** - changes the CLI the manager's reconcile calls to update the plugin's own checkout (public surface); a revert restores `pull-main.sh`.

## Review focus
No hotspots: every skip reason, `current`, and `pulled` is a model transition the model test drives on real repos, and `tests/acceptance/test_pull_main.py` asserts the checkout's refs, files, and untracked files are unchanged on each non-pull outcome.

## What I reviewed

- Every branch's merge base is origin/main 5351180519d178bd78d64707de780835537982d9. None is stacked, and each diff holds only its own task's commits.
- ENG-279 `origin/main...eng-279-port-pr`, 4 commits, 15 files: +320/-269 non-test LoC, +684/-7 test and model LoC. I compared `scripts/pr.py` with the deleted `pr.sh` subcommand by subcommand.
- ENG-286 `origin/main...eng-286-port-locate`, 2 commits, 17 files: +61/-33 non-test, +276/-13 test.
- ENG-295 `origin/main...eng-295-port-init-state`, 2 commits, 10 files: +109/-56 non-test, +490/-3 test.
- ENG-296 `origin/main...eng-296-port-migrate-state`, 3 commits, 7 files: +141/-53 non-test, +553/-2 test. This one is a critical path (`scripts/migrate-state.sh`). I traced every destructive step against the `.sh` and the caller `migrations/001-state-clone.sh`, which already prefers the `.py`.
- ENG-304 `origin/main...eng-304-port-pull-main`, 4 commits, 8 files: +128/-61 non-test, +434/-56 test.
- Callers: on each branch I grepped the prompts, scripts, the hook, the bot and the tests for leftover `.sh` names of the batch's scripts. Each branch moves all of its own callers. The hook and `allow.py` resolve scripts by name through `plugin.py`. The allow rules for `pr.py`, `locate.py` and `pull-main.py` already exist in `allow.py`.
- Invariants checked: Rules agree across agents, State upgrades are never skipped, Merging stays gated, and Plugin paths stay portable. None is violated. No layout or format changes, so no migration is needed.

## Non-blocking notes

- **ENG-295 (#385) and ENG-296 (#386) conflict, and whichever merges second needs a fix.**
  - ENG-296 edits `scripts/init-state.sh:23` to print `migrate-state.py`, while ENG-295 deletes that file. That is a modify/delete conflict on rebase.
  - ENG-295's `scripts/init-state.py:92` still prints `migrate-state.sh`.
  - ENG-296's `tests/acceptance/test_migrate_state.py:262-265` runs `scripts/init-state.sh`.
  - CI catches this either way, so nothing breaks silently. Without a fix, `test_init_state_model.py`'s `test_the_worktree_line_names_the_migrate_state_file_that_exists` or `test_migrate_state.py`'s `test_init_state_names_the_py_for_a_worktree_state_dir` fails.
  - The fix when rebasing the second PR: change `init-state.py:92` to `migrate-state.py`, and point the ENG-296 test at `scripts/init-state.py`.
- **Mechanical overlaps the rebase can resolve.**
  - `commands/init.md`: ENG-286 edits lines 12, 16 and 35; ENG-295 edits lines 22, 26 and 30. The hunks share context.
  - `commands/upgrade.md`: ENG-279 edits line 65, ENG-304 edits line 68.
  - `tests/acceptance/test_allow_coverage.py`: ENG-286, ENG-295 and ENG-304 edit different hunks.
- **ENG-295 relative-path handling.** `scripts/init-state.py:87` joins a relative `<state-dir>` to `os.getcwd()` (the physical path), where the `.sh` used `$PWD`. This only differs for a relative argument under a symlinked cwd, and `init.md` always passes an absolute path. ENG-296 copied bash's `PWD` rule; ENG-295 did not.
- **ENG-304 On merge item.** REPO.md's plugin-main-checkout convention still names `pull-main.sh` and is due to change when this merges.
- **Self-hosting transition.** A session that loaded the old prompts before a merge-and-pull will call a deleted `.sh` (for example `pr.sh`) until it reloads the new prompts. This is expected during M7 and needs no action here.

## Verdict
verdict: OPENED
pr: ENG-279 384 6bc38130e2ffbc72f770ae693aac0981d69225cd new
pr: ENG-286 388 bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02 new
pr: ENG-295 385 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa new
pr: ENG-296 386 ab88ff18a50b4189e3cd14b6a846df0fdc304429 new
pr: ENG-304 387 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f new

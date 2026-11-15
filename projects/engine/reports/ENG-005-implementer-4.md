# ENG-005 implementer report 4 (Rework 2, babysit)

- Ticket: ENG-005, branch `eng-005-migration-005-task-clones`, tip `714628ccbb911b9638004a5ad3b481a97c467dde`
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-005-migration-005-task-clones
- Base: origin/main. Committed locally, not pushed.

## Root cause

CI runner (ubuntu-26.04) has git 2.56.1 (from the run log, actions/checkout "Getting Git version info"); local is git 2.43.0. Since git 2.48, `git fetch` creates `refs/remotes/origin/HEAD` by default (`remote.<name>.followRemoteHEAD=create`). `convert` deletes every `refs/remotes/origin/*` in the tmp clone, then `fetch_origin` runs `git fetch --prune origin`; on new git that fetch recreates `origin/HEAD`, on old git it does not. The test compared the clone's full `refs/remotes/origin` list to origin's `refs/heads`, so it failed only on new git.

`scripts/checkout.sh` is not wrong: a `task` clone (made by `git clone`) also carries `origin/HEAD` on every git version (visible in CI's test_checkout ResourceWarnings: `worktrees/keep/.git/refs/remotes/origin/HEAD`), and the clone-contents contract only forbids origin refs naming local-only branches. The symref names no branch. So the expectation was environment-dependent; the test is fixed, not the script.

## Reproduction

Simulated new-git fetch locally by temporarily appending `&& git -C "$ck" remote set-head origin -a` to the fetch in `scripts/checkout.sh` `fetch_origin`, then ran `ConvertBranchWorktree` under `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null`: same failure as CI (`- refs/remotes/origin/HEAD <sha>` as the extra first line). With the test fix: 7/7 pass under the simulation. Simulation reverted (`git status` showed only the test file modified before commit).

## Files touched

- `tests/acceptance/test_task_clones_migration.py`: `ConvertBranchWorktree.test_origin_refs_come_from_origin_including_a_branch_pushed_after_the_worktree` drops the `refs/remotes/origin/HEAD ` line from the clone's ref list before comparing; everything else it pins (every origin branch with its sha, including `late` pushed after the worktree) is unchanged. Matches the sibling fallback test, which already filters `/HEAD`.
- Ticket: Rework 2 checklist ticked.

## Pre-existing test edited

- `tests/acceptance/test_task_clones_migration.py:test_origin_refs_come_from_origin_including_a_branch_pushed_after_the_worktree`: actual list now excludes the `origin/HEAD` symref. Allowed by Rework 2 required fix 2 ("make the test independent of the environment without weakening what it pins").

## Doc claims

- Test comment: "git 2.48+ fetch also creates the refs/remotes/origin/HEAD symref; it names no branch." True per git 2.48 release notes (fetch.followRemoteHEAD / remote.<name>.followRemoteHEAD default `create`), and CI output (git 2.56.1) shows the ref present after `convert`, absent locally on 2.43.

## Mutation checks

- Break: `scripts/checkout.sh:243` (`fetch_origin`) prefixed with `false &&`, so origin is never fetched and the code-repo fallback is used. Test failed at line 240 `self.assertEqual(got, want)` with `refs/remotes/origin/late` missing. Undone (git status clean apart from the test before commit).
- Simulated-new-git break above: failed before the fix on the same assertion, passes after. Undone.

## Stages

- codegen, build: not set in REPO.md.
- lint (`bash -n` all scripts/migrations, py_compile): OK.
- unit (`bot/tests`): 71 ran, OK (18 skipped, discord.py absent).
- acceptance (full, under clean git config): 233 ran, OK (1 expected failure, same as CI's).
- Not reproduced: a real git >= 2.48 run (none installed; only /usr/bin/git 2.43); covered by the simulation instead.

## Invariant check

- Merging stays gated: no `gh` call added. Scripts unchanged. Other invariants untouched.

## Unverified assumptions added

None (the test now tolerates either git behavior; no fake added).

## Out-of-scope findings

- CI log shows many `ResourceWarning: unclosed file` from `tests/acceptance/test_checkout.py:1084` and `:198` (`open(repo).read()` without a context manager). Harmless noise.

## Status

needs_review

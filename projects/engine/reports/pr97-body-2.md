## Summary
`checkout.sh clean` now prints one `cleanup:` line when the code repo's `.git/worktrees` holds stale admin dirs (no `gitdir` file, an empty one, or a target that is gone; a dir with a `locked` file is not counted). The line names the count and the `git -C <code repo> worktree prune` command to run from a normal shell. `clean` only reads the code repo; it never prunes. The manager logs the line in its `cleanup:` log line on every pass until the owner prunes.

Every `git fetch` the factory runs on the code repo (`discovery.sh due`, the manager's base fetch, and the ticket and spec-gate wording) now passes `--no-auto-maintenance`, so a fetch cannot start an automatic gc that rewrites objects under a sandbox.

Failure behavior: if the git dir of the code repo cannot be read, `clean` exits 1 before removing anything. Non-goals: no pruning, no change to `.claude/worktrees` handling, no once-only throttling of the line.

## Merge risk
**medium** - changes the stdout of a public script subcommand (`checkout.sh clean`, which the manager parses) by adding a line kind; backward-compatible, a revert undoes it, and no `criticalPaths` symbol (`read_rows`, `judge_checkout`, `clear_scratch_path`) changes.

## Review focus
- [`scripts/checkout.sh:767-784`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fb) - a miscount (relative gitdir, locked dir, empty file) tells the owner to prune dirs that are live, or hides stale ones - check the stale conditions match what `git worktree prune` removes - pinned by [`tests/acceptance/test_checkout.py`: StaleAdminDirTest.test_stale_dirs_are_counted_and_live_locked_ones_are_not](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099a)
- [`scripts/checkout.sh:792`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fb) - the report runs before the `[[ -d $root ]]` early return and before any removal; a failure there would block cleanup - pinned by [`tests/acceptance/test_checkout.py`: StaleAdminDirTest.test_line_prints_on_every_path_and_leaves_the_admin_dirs_alone](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099a)

## Preview checks
- [ ] Run `git fetch --no-auto-maintenance -q origin main` in the code repo; it succeeds (an older git than 2.29 rejects the option, and `discovery.sh due` would then silently skip its fetch).
- [ ] On a repo whose `.git/worktrees/<name>/gitdir` was written with `worktree.useRelativePaths` (git 2.48+), run `checkout.sh clean`; a live relative-path dir is not counted as stale (tests only produce absolute paths).
- [ ] With a stale admin dir present, run `checkout.sh clean`, then `git worktree prune` from a normal shell; `clean` run again prints no `cleanup:` line (prune removes exactly the counted dirs and skips a `locked` one).

## Reviewer guide
Reviewable change: +37/-9 LoC (scripts, commands, agents; CHANGELOG and acceptance tests excluded)
- [`scripts/checkout.sh`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fb) - new `report_stale_admin_dirs` called from `cmd_clean`; header documents the new line kind and exit-0 behavior; verify the stale test matches `git worktree prune`.
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - the manager logs the prune line in its `cleanup:` line each pass; base fetch gains `--no-auto-maintenance`.
- [`scripts/discovery.sh`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-43378606ecb13551388678949c815cac5d6bc9f987d1fff816c3a670c4abab05) - `due` fetch passes `--no-auto-maintenance`.
- [`agents/spec-gate.md`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-9da856264e19209fb5cd7c622e70e309d774dc8c34b3d1d783cd2047a29bc006) and [`agents/ticket.md`](https://github.com/NicholasKChoi/code-factory/pull/97/files#diff-853558b34c15d3ff0d25acc4dfc72dec873034e1e02b284a0954278884de782e) - fetch wording only.

## Invariants and scope
Invariants touched: none. It does not prune, write the code repo, or change how checkouts are judged or removed.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #97


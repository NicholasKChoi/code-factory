# ENG-005 implementer report 1

- Ticket: ENG-005 (migration 005 and `checkout.sh convert`)
- Branch: `eng-005-migration-005-task-clones`
- Tip SHA: `b751917`
- Base: `origin/main` at `6420584`. ENG-003's `checkout.sh` is merged there. The local `main` (2d54230) is behind and does not have it.
- Worktree: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-005-migration-005-task-clones`

## Files touched

- `scripts/checkout.sh`: adds the `convert` subcommand (mount check, six-way classification, in-place swap, detached removal), its header lines and usage text, and the dispatch entry. `load_context` is split into `load_factory` and `load_origin`. `clone_into_tmp`'s origin-ref drop and config table move into `drop_origin_refs` and `set_clone_config`, so `convert` can reuse them. `task`, `fetch` and `remove` behave the same as before.
- `migrations/005-task-clones.sh` (new): `required: yes` on line 2, usage on line 4. It detects the opt-in with Python, runs `allow.sh` (with `--with-run` when a `run.sh` rule matched) and passes its output through, prints a `cleanup:` line if `allow.sh` fails, then `exec`s `checkout.sh convert`.
- `templates/REPO.md`: `stateVersion: 5`; the `worktreeRoot` comment is now `# task and scratch checkouts (clones), relative to the state dir (gitignored there)`.
- `CHANGELOG.md`: an Unreleased entry for migration 005 and `convert`.

The exit 5 message (`die_legacy`) at the base already says `run /code-factory:upgrade, or rerun bash '<checkout.sh>' convert '<FACTORY_DIR>'` for `task`, `fetch` and `remove`, so I did not change it.

## Tests

The repo's only unit suite is `bot/tests`, and acceptance-test owns `tests/acceptance/test_task_clones_migration.py`, so this ticket commits no test file. I checked the work with a scratch unittest file built on `tests/acceptance/fixture.py`, ran it, then deleted it. It had 13 cases, 13 pass:

- A branch worktree keeps a commit, a modified tracked file, an untracked file and its `git log`. Afterwards it is a directory-`.git` clone with HEAD `refs/heads/eng-a`, no other local branch, no code-repo-only branch among its origin refs, and no alternates. Its config has `code-factory.checkout=task`, no `code-factory.project`, `code-factory.repo`, the origin URL, the full fetch refspec, and no upstream. The admin dir is gone, `locate.sh` prints the factory dir, and `task` at the path prints `reused` or `updated`. A second run prints nothing. The code repo's branch is kept.
- With origin unreachable, the clone falls back to the code repo's `refs/remotes/origin/*`; exit 0.
- Walk: `a/b/c` and `debug/x1` are found. Output follows sorted path order (`a-c` before `a/b/c`). A worktree reached through a symlink and a root-level `.tmp-x` worktree are untouched.
- Detached is removed, another repo's worktree is skipped, and a junk `.git` file is skipped as a broken link with its `cleanup:` line. The output order is checked.
- Branch differs from path, plus a detached worktree with `rebase-merge`: both are skipped with the design's exact `cleanup:` texts, and a second run prints the same lines. `task` at the skipped worktree exits 5, and its stderr names both `/code-factory:upgrade` and the rerun command. After the cleanup steps, a rerun converts the first and removes the second.
- Mount table: `CODE_FACTORY_MOUNTINFO` lists the later worktree's `.git`. The run exits 3, prints `normal-shell:`, and leaves the earlier worktree untouched. With a table that lists no such mount, the run converts both and removes the leftover `.cf-convert.old`.
- A stub `mv` that always fails: the `.git` file comes back with the same bytes, no `.cf-convert.*` is left, and the run exits 1. With the code repo's objects made unreadable, the clone fails with exit 1 and the `.git` file stays. Once fixed, a rerun converts both.
- With the admin dir's parent read-only, the run prints `cleanup: rm -rf '<dir>'` then `converted`, and exits 0. With no origin remote, it exits 1 with `checkout.sh: no origin remote in <code>` and the `.git` file is unchanged.
- Usage: no args exits 2, and no REPO.md exits 2. A run with no worktrees prints nothing on stdout or stderr and exits 0.
- Migration opt-in with a `graph.sh` and a `run.sh` rule: `allow.sh`'s `added` line comes first, then `converted`. The `checkout.sh` rule and the current-path `run.sh` rule are added. A second run adds 0 rules.
- Not opted in (a `graph.sh` rule without ` *`, or unparsable JSON): no stdout, and the file is byte-for-byte the same.
- Migration with a `lock.sh` rule under the mount stub exits 3. When `allow.sh` fails (`.claude` made read-only), the migration prints the `cleanup: bash '<allow.sh>' '<code>'` line, convert still runs, and it exits 0.
- `state-version.sh` exits 0 on a copy of `templates/REPO.md`.

## Mutation checks

I made each break on a copy, ran the covering test, and restored the file. `cmp` against a backup confirmed every restore.

| break | test | failed on |
|---|---|---|
| `exit 3` after normal-shell → `:` | leftover_and_mount | `0 != 3` |
| `.git` restore `printf` → `:` | clone_failure_and_mv_failure | ERROR: `open(.git)` FileNotFoundError (the missing file is the behavior, but it surfaced as an error rather than an assertion) |
| operation markers → `NONE` | differs_and_operation | list differs (`removed` instead of `skipped ... operation in progress`) |
| admin-dir `cleanup:` printf → `:` | admin_rm_failure_and_no_origin | list differs (no `cleanup:` line) |
| `sort` of the walk dropped | walk_nested_symlink_tmp_and_order | order differs |
| leftover `.cf-convert.*` rm → `true` | leftover_and_mount | `1 != 0` (mktemp collision/leftover) |
| `--remove-section branch.<b>` → `true` | branch_worktree_keeps_work | `'origin' != ''` (upstream still set) |
| root `.tmp-*` skip removed | walk_nested_symlink_tmp_and_order | list differs |
| `verdict=other` → `detached` | detached_other_broken | list differs |
| `load_origin` dropped | admin_rm_failure_and_no_origin | failed earlier than intended: `origin_url: unbound variable` in the first half of the test, not on the no-origin assertion |
| migration `--with-run` line dropped | Migration.test_opt_in | run rule assertion False |
| opt-in print → `pass` | Migration.test_opt_in | `'added' not found` |
| allow-failure `cleanup:` echo → `:` | Migration.test_allow_fail_and_exit3 | cleanup line not found |

All breaks were undone, and the committed files match the tested versions.

## Commands

- codegen: not set.
- build: not set.
- lint (`commands.lint`, through run.sh): passes; both new shell files pass `bash -n`.
- unit (`commands.unit`): 71 run, OK, 18 skipped (no discord.py).
- acceptance: not run. common.md reserves `commands.acceptance` for acceptance-test. My scratch run exercised `task` after conversion, which goes through the refactored `clone_into_tmp` path indirectly. The full `test_checkout.py` should be confirmed in acceptance-test's run, since `clone_into_tmp` was refactored by extraction.

## Doc claims

- `checkout.sh` header, convert block: the classification order, the reasons, deletion of detached worktrees "whatever it holds, uncommitted files included", "Skips change nothing and do not change the exit code; a rerun prints them again", and `CODE_FACTORY_MOUNTINFO` "for tests only". Code: `classify_legacy`, `convert_one`, `mount_points`.
- Header stdout: `cleanup:` is printed "after a skip other than `other repo` or when an admin dir cannot be removed". Code: `convert_one` (broken, operation, differs) and `remove_admin_dir`.
- Exit 1: "convert stops at the first worktree it fails to convert or remove, and those before it stay done". Code: `die 1` in `convert_worktree` and in the detached branch of `convert_one`.
- Exit 3 for convert: printed before any change. Code: the mount loop in `cmd_convert` runs before `load_origin` and the conversion loop.
- `drop_origin_refs` comment: "A clone of the code repo copies its local branches into refs/remotes/origin/*" (git clone behavior).
- `classify_legacy` comment: a `gitdir:` that is not `<common>/worktrees/<name>` is never removed. Code: the dirname check sets `broken`.
- Migration header: the opt-in rule, the run order and why, the `cleanup:` line, and the exit code. Code: `migrations/005-task-clones.sh` body.
- CHANGELOG entry: matches the above.

## Invariant check

- State upgrades are never skipped: the migration is `required: yes` and `stateVersion` goes to 5 in the same commit.
- Rules agree across agents: the header lists convert's exit codes and output lines. upgrade.md's `normal-shell:` and `cleanup:` handling is unchanged and is what the migration relies on. Prompts belong to ENG-006.
- Merging stays gated: no `gh` call or push in either file.

## Deviations and choices

- When the code repo has no origin, the exit 1 comes only after the walk finds legacy worktrees and the mount check passes. A run with no legacy worktrees exits 0 quietly even without an origin.
- Classification goes beyond the design in two places:
  - A `.git` file whose gitdir is not directly under `<common>/worktrees/` is judged `broken`, which guards against `rm -rf` of a main `.git`.
  - A HEAD that is neither a hex SHA nor `ref: refs/heads/...` is also `broken`.
- An unreadable mount table gives a stderr warning and is treated as listing no mounts, as `migrate-state.sh` does.
- No parent cleanup after a detached removal; the design does not list it for `convert`.

## Unverified assumptions added

None. Every behavior the scratch tests relied on ran against real git. The only fakes were the mount table and a failing `mv`/permissions, which the ticket already lists.

## Out-of-scope findings

- The local `main` in `/home/choin/git/code-factory` is at 2d54230, behind `origin/main` (6420584). Agents that take `main` as the base must use `origin/main`.

## Status

`needs_review`

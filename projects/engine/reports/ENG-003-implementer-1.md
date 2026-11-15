# ENG-003 implementer report 1

- Ticket: ENG-003 (checkout.sh task, fetch, remove)
- Branch: eng-003-checkout-sh-task-fetch-remove
- Tip SHA: d4af824
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-003-checkout-sh-task-fetch-remove
- Base: origin/main 118c181

## Files touched

- `scripts/checkout.sh` (new, 471 lines including a ~40-line header): `task`, `fetch`, `remove`, plus the shared helpers (load_context, valid_branch, valid_scratch_name, kind_of, blocked_ancestor, walk_checkouts, cleanup_parents, make_tmp, move_into_place, fetch_origin, clone_into_tmp, branch_source, check_source_not_legacy, fetch_branch, die_legacy).
- `scripts/allow.sh`: adds `Bash(bash $scripts/checkout.sh *)`. The header's always-allowed list now names `lock` (already in the rules but missing from the list) and `checkout`.
- `scripts/code-repo.sh`: header only. It names task and scratch checkouts.
- `CHANGELOG.md`: Unreleased entry.

## Design choices (left to the ticket)

- Clone method: `git clone -q --no-checkout --dissociate <code repo>`. Git hardlinks objects when it can and copies when it cannot (it does not pass `--local`). `--dissociate` removes any alternates copied from the code repo. The script then detaches HEAD, deletes every local branch (`branch -D`, which also drops the upstream config), deletes every `refs/remotes/origin/*` (`update-ref --no-deref --stdin`), sets the config table, runs `fetch --prune origin`, and falls back to the code repo's `+refs/remotes/origin/*` if that fetch fails. The branch is created with `update-ref` plus `symbolic-ref HEAD`, then `reset --hard`, so it has no upstream.
- Create race: `move_into_place` checks the path just before the move, then runs `mv -nT`. If the tmp dir still exists afterwards, the move did not happen and the exit is 1. With coreutils 9.4 here, `mv -nT` refuses an empty directory (checked by hand: `mv: not replacing`).
- Exit codes: the `trap 'exit 1' ERR` with `set -E` maps any unexpected git or filesystem failure to exit 1. Git's own stderr from action commands goes through `git_q`, which adds the `checkout.sh: ` prefix.
- Repeat `task`: every refusal (exit 4 for dirty, untracked, or local-only commits; exit 3 for an unresolved base) is decided before the first move. When HEAD is already on `<branch>`, the bare-name base is fetched before the reconcile, in design order. When HEAD is elsewhere, the branch is checked out first, so that a HEAD sitting on `<base>` does not block the forced fetch.
- Untracked overwrite check (`untracked_hit`): for each path the move adds (`diff --name-only --no-renames --diff-filter=A`), and each of its parent paths, it looks for something on disk that is not in the index. It runs for both the branch switch and the reconcile move.
- `fetch` target must be a valid task or scratch tag and must resolve to a path under `<root>`; otherwise exit 2.
- `remove` and source lookups treat a symlinked or non-directory ancestor below `<root>` as blocking. `remove` exits 2 for it; a source lookup treats the branch as absent. So no name resolves outside `<root>`.
- `worktreeRoot` that is absolute or contains a `.` or `..` segment is exit 2 (config input validation).

## Deviation

- `baseBranch` is listed under "Common resolution" in Scope, but none of `task`, `fetch`, `remove` reads it, so it is not parsed. Adding it would leave a variable nothing uses. The `scratch` or `clean` ticket can add it if it needs it.
- About 400 lines of business logic, above the ~320 estimate.

## Tests

No unit test lives in the repo: `scripts/` has no unit layer, and the acceptance harness (`test_checkout.py`) belongs to acceptance-test. To verify my work I wrote an uncommitted test file on the ENG-001 fixture, `.verify/test_verify_checkout.py` in the worktree, plus `.verify/mutate.py`. Both are untracked and not committed. Result: 32 tests, all pass. They encode:

- Create from `origin/main`: the `created` line, the config table, no alternates, only its own local branch, no upstream, no `.tmp-*`, no `.git/worktrees`, code repo refs unchanged.
- Origin refs leave out a branch that exists only locally in the code repo, both online and offline (offline also writes a `warn:`).
- Bare-name base: a three-segment branch `a/b/c`, and the base appears in the clone's local branches.
- Source 2 (the code repo's local branch) wins over origin.
- Exit 3 for no branch, and for an unresolved base on create (no tmp left) and on repeat (`refs/heads` unchanged).
- Tmp name `.tmp-test@x-XXXXXX` for `debug/x`, seen through a `git` wrapper. Race cases with an empty dir, a non-empty dir, and a file: each exits 1, the path is untouched, and no tmp is left.
- Slug containing `@`: exit 2 for all three subcommands.
- `worktreeRoot ""` with a trailing comment uses `worktrees`; another name is honored.
- `locate.sh` and `run.sh` work from inside a clone.
- Repeat: `reused` keeps a marker file; fast-forward gives `updated`; rebased remote with the same patches resets to `updated`; local-only commits give exit 4 with the count; dirty tree with no move gives `reused` plus `warn:`; dirty tree with a needed move gives exit 4; an untracked file the ff or reset would overwrite gives exit 4 and keeps its content; an untracked file the ff does not touch survives with no `warn`; HEAD on another branch is switched back.
- Base equal to branch is exit 2. A rewritten lower branch is re-fetched (forced) into the stacked checkout.
- `fetch`: order, exit 3 partway, exit 2 when the target's HEAD is a listed branch, exit 2 for a non-checkout target, same sha on a repeat, target HEAD unchanged.
- Legacy worktree as a fetch source: exit 5 with both remedies, and nothing was fetched. `task` at a legacy path exits 5.
- Source kinds untagged, scratch, and symlink fall through to origin.
- `task x main`: `main` is treated as a bare name. A base `origin/zz` while a task checkout `<root>/origin/zz` exists exits 3.
- `remove`: parent cleanup keeps a sibling and `<root>`; a dirty tree is removed anyway; absent prints `absent`; a plain dir holding a checkout exits 2; an untagged clone and a scratch with no project exit 2; a scratch tagged with another project is removed; bad names exit 2; a plain dir with a symlink to a checkout is removed and the symlink's target survives; a checkout three levels deep blocks the remove.
- `task` refusals: plain dir exits 1, untagged clone exits 1, inside a checkout exits 2, file and file ancestor exit 2, symlink exits 2.
- Usage errors exit 2 with the prefix.

Also checked by hand on the fixture: `allow.sh` adds the `checkout.sh` rule on the first run and 0 rules on the second. A logging `gh` stub saw no call during `task` and `remove`.

## Mutation checks (`.verify/mutate.py` breaks one thing, runs the named test, and restores the file in `finally`)

| break | test | failed on |
|------|------|-----------|
| drop `guard_untracked` on the reconcile move | test_untracked_reset, test_untracked_ff | `0 != 4`; `1 != 4` |
| `ahead > 999` in decide_reconcile | test_local_only_exit4 | `0 != 4` |
| remove both the pre-check and `mv -nT` plus post-check, use `mv -T` | test_tmp_name_and_race | `0 != 1` (created over an empty dir) |
| walk follows symlinks | test_remove_refusals | `2 != 0` (holds checkouts) |
| source accepts any clone | test_source_kinds_fall_through | wrong sha |
| no parent rmdir | test_remove | `True is not false` |
| drop the ancestor `.git` check | test_task_refusals | `0 != 2` |
| drop the fetch legacy pre-check | test_fetch_legacy_exit5 | `3 != 5` |
| drop the dirty guard | test_dirty | `0 != 4` |
| non-forced base fetch | test_restack | `1 != 0` |
| skip the origin-ref delete on clone | test_offline_fallback | `local-only` found |
| skip the offline fallback fetch | test_offline_fallback | `3 != 0` |
| skip the slug check | test_slug_at | `0 != 2` |

The two race layers back each other up. Removing only the pre-check, or only `mv -nT` plus the post-check, still passes the race test, because the other layer catches it. Every break was undone (the `finally` restores the file), and the full run of 32 tests passed afterwards.

## Stage results

- codegen and build: not set in REPO.md.
- lint (`commands.lint`): pass. shellcheck is not installed and was not run.
- unit (`commands.unit`): 67 tests, OK, 18 skipped (discord.py missing; already the case before this change).
- acceptance (`commands.acceptance`): 27 tests, OK (existing files; `test_checkout.py` is acceptance-test's to write).
- `git diff --stat origin/main`: only the 4 files listed above.

## Doc claims

- checkout.sh header. Each claim and the code that backs it:
  - Subcommand signatures: the arg-count checks in `cmd_task`, `cmd_fetch`, `cmd_remove`.
  - Source order: `cmd_task` code, then origin, then base.
  - Forced base fetch "on every call": `fetch_base` in both the create and the repeat path.
  - "checked out on <branch>, then reconciled": `reconcile`.
  - Stdout formats: the printf calls.
  - Name and slug rules: `valid_branch`, `valid_scratch_name`, `load_context`.
  - Tag rule: `kind_of`.
  - "no subcommand removes any other clone": `cmd_remove` deletes only kinds task, scratch, and plain with an empty walk.
  - Exit code list: the `die` calls.
- code-repo.sh header: "init-state.sh and checkout.sh record the code repo in the clone's config as code-factory.repo". Backed by `clone_into_tmp` (`config code-factory.repo`) and init-state.sh.
- allow.sh header list: matches the `rules` array.
- CHANGELOG entry: backed by `cmd_task`, `cmd_fetch`, `cmd_remove`, `untracked_hit`, and `decide_reconcile`.

## Invariant check

- Merging stays gated: the script makes no `gh` call and no push (grep, and the stub log check).
- Rules agree across agents: the header states the exit codes and line formats once. No prompt changes in this ticket.
- State upgrades are never skipped: no REPO.md field, template, or migration changed.

## Unverified assumptions added

None. Behaviors I rely on (`mv -nT` refusing an empty dir, `update-ref --no-deref --stdin` deleting the `origin/HEAD` symref, `clone --dissociate` with no `--reference`) are exercised for real in the verification run, not faked.

## Out-of-scope findings

- `scripts/allow.sh` header did not list `lock` even though the rule was there. Fixed as part of the header edit the ticket asks for.
- shellcheck is not available in the sandbox, so the bash scripts get only `bash -n`.

## Status

needs_review

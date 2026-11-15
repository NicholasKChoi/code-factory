# ENG-003 implementer 2 (Rework 1)

- Ticket: ENG-003. This is a rework pass that fixes the Rework 1 Required-fixes checklist. All four boxes are now ticked in the ticket.
- Branch: eng-003-checkout-sh-task-fetch-remove
- Tip: 9440f9b3365345a4808c4e5ece4d131b7aab708c (one commit on top of d4af824)
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-003-checkout-sh-task-fetch-remove
- Status: **needs_review**

## Files touched

- `scripts/checkout.sh` changed in 4 places:
  - `untracked_hit` now flags an untracked directory at an added path.
  - A new helper, `refuse_inside_checkout`, is shared by `check_task_target` and `cmd_remove`.
  - The ERR trap message now carries the `checkout.sh: ` prefix.
  - `mkdir -p` and `mktemp -d` failures in `make_tmp` and `move_into_place` now go through `die`.
  - The exit-2 header line now names a remove of a path inside another checkout.

## Fixes

1. `untracked_hit`: after the per-segment walk, if the added path itself is a directory on disk (not a symlink) and `git ls-files --others -- ":(literal)<path>"` prints anything, that path is a hit. Both the reset and the fast-forward then exit 4 through `guard_untracked` before any move. The check runs only on the added path itself, not on its parents. A parent that is a directory is the normal case for an added `dir/file`, and checking it would refuse unrelated untracked files.
2. `refuse_inside_checkout <rel>`: it checks each ancestor of `<root>/<rel>` strictly below `<root>`. If one has a `.git` (file, dir, or symlink), it exits 2 with `inside checkout <ancestor>`. It replaces the inline loop in `check_task_target`, and `cmd_remove` calls it after the `blocked_ancestor` check and before the kind switch.
3. ERR trap: `trap '(( BASH_SUBSHELL > 0 )) || printf "checkout.sh: failed: %s\n" "$BASH_COMMAND" >&2; exit 1' ERR`.
   - The subshell guard keeps a failure inside `$(...)` from printing twice. The parent's failed assignment prints the one line.
   - `mkdir -p "$root"`, `mktemp -d`, and the `mkdir -p` of the target's parent now silence their own stderr and call `die 1` with a prefixed message: `cannot create <dir>` or `cannot create a tmp dir in <root>`.

## Tests run

The verification cases are in the untracked `.verify/test_verify_checkout.py` in the worktree. They are not committed, because the acceptance harness belongs to acceptance-test. 38 tests ran and all passed. New cases:

- `Repeat.test_untracked_dir_ff`: origin adds file `foo`, and the checkout has untracked `foo/x` = `precious`. Expects exit 4, stderr names `untracked foo`, HEAD unchanged, content kept.
- `Repeat.test_untracked_dir_reset`: origin is rewritten onto a commit that adds file `foo` and carries the same patch, so `git cherry` shows no `+`. The checkout has the same untracked `foo/x`. Expects exit 4, HEAD still at the old sha, content kept.
- `Repeat.test_remove_inside_checkout`: `remove eng-1/sub`, where `eng-1` is a task checkout. Expects exit 2 with `inside checkout <root>/eng-1`, and `sub/f.txt` kept.
- `Create.test_unwritable_root_prefixed`: `<root>` is mode 555. Expects exit 1, every stderr line prefixed, and `cannot create a tmp dir` in stderr.
- `Create.test_err_trap_prefixed`: a `git` wrapper makes `update-ref --stdin` fail silently. Expects exit 1, every line prefixed, one `failed:` line, and no tmp dir left.
- `Create.test_err_trap_in_subshell_once`: a `git` wrapper fails the forced fetch into `refs/heads/eng-1`, which runs inside `$(fetch_branch ...)`. Expects exit 1, every line prefixed, and exactly one `failed:` line.
- `ok()` now also asserts that no `failed: ` line appears on a successful run. This catches trap output on normal paths across every success case.

Stage results:

- `commands.lint`: pass. shellcheck is not installed.
- `commands.unit`: 67 tests, OK, 18 skipped. The skips are the discord.py tests, as before this change.
- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`): 27 tests, OK.
- codegen and build: not set in REPO.md.

## Mutation checks

`.verify/mutate.py` applies each break, runs the named test, and restores the file in `finally`. `git diff --stat` was the same after the run, and the commit contains only the intended diff.

| break (scripts/checkout.sh) | test | failed on |
|---|---|---|
| `untracked_hit` directory branch becomes `if false &&` | test_untracked_dir_reset / test_untracked_dir_ff | `0 != 4` (file deleted) / `1 != 4` (git's own refusal) |
| drop the `refuse_inside_checkout "$name"` call in `cmd_remove` | test_remove_inside_checkout | `0 != 2` |
| empty the body line of `refuse_inside_checkout` | test_task_refusals, test_remove_inside_checkout | `0 != 2` both |
| ERR trap becomes plain `exit 1` | test_err_trap_prefixed | `'' is not true` (empty stderr) |
| drop `(( BASH_SUBSHELL > 0 )) ||` | test_err_trap_in_subshell_once | `2 != 1` (`failed:` printed twice) |
| `mktemp` without `2>/dev/null \|\| die` | test_unwritable_root_prefixed | raw `mktemp: failed ...` line is unprefixed |

The earlier mutations were rerun and are still caught, with the same caveat as report 1: removing only one of the two race layers passes, because the other layer catches it. Every break was undone.

## Doc claims

- Header exit 2: "remove of ... a path inside another checkout". Backed by `cmd_remove` → `refuse_inside_checkout`, which calls `die 2`.
- Header exit 4: "a move over ... an untracked file". It is now also true for an untracked file inside a directory at an added path (`untracked_hit`, new branch).
- Comment above the ERR trap: "Only the top-level shell reports, so a failure inside $(...) is not printed twice." Backed by the `BASH_SUBSHELL` guard and `test_err_trap_in_subshell_once`.

## Invariant check

- Merging stays gated: holds. No `gh` call and no push.
- Rules agree across agents: holds. The `allow.sh` header is untouched and the `checkout.sh` header matches the code.
- State upgrades are never skipped: holds. No REPO.md, state format, or migration change.

## Unverified assumptions added

None. `ls-files --others` with a literal pathspec on a directory lists the untracked files under it. That was observed in the real-git tests above, not faked.

## Pre-existing tests edited

None.

## Out-of-scope findings

- Non-git commands that `die` does not wrap can still print raw stderr before the prefixed `failed:` line. For example, a non-`git_q` git call such as `update-ref --stdin` writes its own unprefixed error. The ERR trap guarantees a prefixed line, but it does not prefix the raw lines. A full fix would route those calls through `git_q`. That is beyond the checklist.
- When the ERR trap fires on `git_q`'s failure, `$BASH_COMMAND` is `return 1`, so the line reads `checkout.sh: failed: return 1`. It is prefixed but tells the reader little. `git_q` has already printed git's own prefixed error before it.

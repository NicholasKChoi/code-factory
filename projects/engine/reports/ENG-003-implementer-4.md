# ENG-003 implementer 4 (Rework 3)

- Ticket: ENG-003. Branch: eng-003-checkout-sh-task-fetch-remove.
- Tip: e8d0e4d6cd9e2729426d02f7d442b8e557506388 (previous tip e0b5570).
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-003-checkout-sh-task-fetch-remove
- Base: main.

## Required fixes (all ticked in the ticket)

- [x] `walk_checkouts`: I replaced the `while read` loop over `find` with review 3's exact lines: `mapfile -d '' -t entries < <(find "$dir" -mindepth 1 -maxdepth 1 -print0 2>/dev/null | LC_ALL=C sort -z)` and then `wait $! || die 1 "cannot list $dir"`.
- [x] `cmd_remove` plain case: `found=$(walk_checkouts "$path") || exit 1` and then `[[ -z $found ]] || die 2 "$path holds checkouts"`. I added `found` to the `local` line.
- [x] Added the verification case and mutation-checked it. Re-ran lint, unit and acceptance.

## Files touched

- `scripts/checkout.sh`: the walk listing now fails closed, and `remove` checks the walk's status (5 lines added, 4 removed).
- `.verify/test_verify_checkout.py` (untracked, not committed, as in earlier passes): added 1 case.
- `.verify/mutate.py` (untracked): added 2 mutations, plus optional argv filtering by mutation name.

## Tests

- `.verify/test_verify_checkout.py`: 44 tests, all OK. The new test is `Repeat.test_remove_unlistable_subdir_keeps_all`:
  - Layout: a task checkout at `p/sub/eng-1` and a file `p/notes.txt`.
  - Precondition: `remove p` exits 2 while `p/sub` is readable.
  - It then sets `p/sub` to mode 000 and asserts the process cannot read it, so a root run fails loudly. Cleanup restores mode 755.
  - Expected: `remove p` exits 1, and stderr is exactly `checkout.sh: cannot list <root>/p/sub`.
  - Afterwards, `notes.txt` exists and `p/sub/eng-1/.git` is still a directory.
  - Invariant: `remove` never deletes a plain dir unless the walk has proved it holds no checkouts.
- `commands.lint`: pass.
- `commands.unit`: 67 tests OK (18 skipped, because discord.py is not installed).
- `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`): 27 tests OK.

## Mutation checks

Both ran through `.verify/mutate.py`, which restores the script afterwards. `git diff --stat` before the commit showed only the intended change.

| break | assertion that failed | undone |
|---|---|---|
| dropped `wait $! \|\| die 1 "cannot list $dir"` in `walk_checkouts` | stderr equality: `'checkout.sh: could not remove .../p' != 'checkout.sh: cannot list .../p/sub'` (rm ran) | yes |
| restored the old `[[ -z $(walk_checkouts "$path" \| head -1) ]]` line in `cmd_remove` | stderr equality: `cannot list` followed by `could not remove` (rm ran after the walk failed) | yes |

## Pre-existing tests edited

None.

## Doc claims

None added or changed. The commit message says "The walk now exits 1 with "cannot list <dir>" and remove stops before deleting anything". `walk_checkouts` `die 1 "cannot list $dir"` and `cmd_remove` `|| exit 1`, which runs before `rm -rf`, make it true.

## Codegen, build, lint

- Codegen and build: not set in REPO.md.
- Lint: passes.
- shellcheck: not installed.

## Invariant check

- Merging stays gated: upheld. There is no `gh` call and no push.
- No REPO.md field or state format changed, so no migration is needed.
- The existing CHANGELOG entry still holds, so I did not change it.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. Review 3's non-blocking notes 1 to 4 still stand.

## Status

needs_review

# ENG-210 implementer report 5 (Rework 1)

- Ticket ENG-210, branch `eng-210-state-scratch-files-ignored`, tip `a0d9f63adbd45031a646af400627855ed04ea7fd`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-210-state-scratch-files-ignored`
- The checkout pre-existed. The tip was unchanged by `checkout.sh task`, which printed `reused ... 965171787...`, so no own-commit check applied.

## Files touched (one commit on top of 9651717)

- `tests/acceptance/test_state_scratch_ignore_migration.py`: the four `.gitignore` rewrite tests are now one table test `test_gitignore_rewrite`. It uses `self.subTest` rows `(name, before or None, expected bytes)` and a fresh state dir per row. The nested-repo test is renamed to `test_state_dir_inside_another_repo_untracks_nothing_there`, with its assertions unchanged.
- `references/common.md`: the scratch bullet now ends "...the state commit tracks every file there that the state dir's `.gitignore` does not ignore." This is the exact replacement text the fix gave. The line is now long and not rewrapped.

All 5 Required fixes are done: the fold, the rename, the line-57 break, the line-54 break, and the prose fix. I did not tick the boxes in the ticket file.

## Tests

- Single-file run of `test_state_scratch_ignore_migration`: 6 tests, OK. The ticket's own acceptance spec for the migration is that file.
- I did not run `commands.unit`, and the build and codegen commands are not set. For lint I ran `bash -n` on the migration and `py_compile` on the test file, both OK. The `shellcheck` part of the repo lint was not run.
- I started the whole acceptance suite by mistake, which is acceptance-test's job. I killed my own PIDs (76585, 76659, 76661) and the run produced no result.
- Invariants encoded: the rules are added once, only the absent ones, after owner lines, and a missing final newline never glues a rule on. The `.gitignore` is created when absent. The migration never untracks anything in a parent repo.

## Doc claims

- `references/common.md` scratch bullet: "the state commit tracks every file there that the state dir's `.gitignore` does not ignore." That is how git behaves for a state commit made from the state dir. `scripts/init-state.sh` and migration 017 add `scratch/` and `scratch-*/` to the `.gitignore`.

## Mutation checks

`mutation-items.sh` at the final tip printed the table below. The tree-record hash of the task checkout was `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before and after, so the two match. The run lists no `at <sha> <hash>` line for me to quote, so I quote the tree hash instead. The tree was clean, with an empty status listing.

The breaks ran in the `mutate-ENG-210` scratch. I provisioned it with only `checkout.sh scratch`, because the tests need no dependencies. The scratch was removed afterwards. The script was `/tmp/implementer-ENG-210/mut2.py`.

All failing lines below are in `test_state_scratch_ignore_migration.py`.

| Item | Break | Failing line |
|---|---|---|
| `:59` table row "only absent rules are added" (`:69`) | `migrations/017-state-scratch-ignore.sh:24`: skip a rule when any `scratch` line is present. This breaks the other rows and tests too, so the row's own `[only absent rules...]` subtest line is the one cited. | 76 |
| row "owner rule that only contains a scratch rule" | `:24`: `grep -qF` (substring), the rejected alternative to whole-line `-x`. Only this row fails. | 76 |
| row "no trailing newline" | `:20`: the newline-supplying condition replaced with `false`. Only this row fails. | 76 |
| row "missing gitignore created outside a git repo" | `:18`: `exit 0` when `.gitignore` is absent. Only this row errors. | 76 (`read_ignore` at 29 raises FileNotFoundError) |
| `:54` (rules appended after owner lines) | `:25`: `printf ... > "$ignore"` (overwrite) | 54 |
| `:57` (second run byte-identical) | `:24-27`: the rule `printf` moved out of the `if` block, appending every run, with `added` still counting only absent rules. Line 56 passes. | 57 |
| `:94` (rename, assertions unchanged) | `:33`: drop the `pwd -P` equality check, so a parent repo counts as the state repo and its tracked scratch gets untracked | 94 |

The remaining lines in the item list (35, 53, 56, 80-84, 98-99, 104-105) are unchanged from the earlier passes, and I did not re-run their breaks.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: a0d9f63adbd45031a646af400627855ed04ea7fd

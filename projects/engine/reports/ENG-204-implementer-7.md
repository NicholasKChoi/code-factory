# ENG-204 implementer report

- Ticket ENG-204, branch eng-204-mutation-items-nested-repo-stderr, tip 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-204-mutation-items-nested-repo-stderr

## Files touched
- scripts/mutation-items.sh: untracked-file loop skips an entry that is a directory (nested repo, directory symlink) without a stderr line; header notes unreadable untracked files and untracked directories.
- tests/acceptance/test_mutation_items_stamp.py: `run_quiet` helper plus four cases (nested repo quiet and HEAD-sensitive; directory symlink quiet; uninitialized submodule dir quiet and unchanged by an outer commit; dangling-symlink `notes.txt` still named unreadable, exit 0).

## Tests
- `python3 -m unittest test_mutation_items_stamp test_mutation_items` in tests/acceptance: 23 run, all pass (single-file invocation derived from `commands.acceptance`). `commands.unit`: 129 run, OK, 52 skipped (discord not installed).
- Criterion 3 uses a dangling symlink, which fails to open as root too.
- No pre-existing test edited.

## Doc claims
- scripts/mutation-items.sh header: "An untracked file that cannot be read is named on stderr as skipped too; an untracked directory (a nested repo, a directory symlink) is not, and still counts in `hash`." True by the untracked loop (`os.path.isdir` continue, `except OSError` write) and `state_hash` (directory_state).

## Bug regression
- Base 691e43088038d38c81c72fc74ef5099cf7b87e2f (scratch regress-ENG-204, removed). Command: `python3 -m unittest test_mutation_items_stamp` in tests/acceptance. Failed with `AssertionError: 'unreadable' unexpectedly found in 'mutation-items.sh: skipped tests/sub/: unreadable'` (nested repo test) and the same for `tests/link` (symlink test).

## Mutation checks
`mutation-items.sh` run: `at 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe d0843eebadf40d5a`. The tip is unchanged since, so the hash is unchanged. Breaks ran in the `mutate-ENG-204` scratch. `tree-record.sh` of the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical. No provisioning needed (stdlib Python, no codegen).

| Item | Break | Failing line |
|---|---|---|
| test_mutation_items_stamp.py:54 (returncode in run_quiet) | mutation-items.sh isdir branch does `sys.exit(1)` | :54 (via :64 and :72) |
| :55 (no "unreadable") | drop the isdir skip (the base behavior) | :55 |
| :58 nested repo quiet test | drop the isdir skip | :55 via :64 |
| :66 HEAD moves changes hash | `directory_state` returns `"repo"` without HEAD | :66 |
| :68 symlink quiet test | drop the isdir skip | :55 via :72 |
| :74 uninitialized submodule test | drop the realpath top-level check in `directory_state` (the rejected alternative: treat the outer repo's HEAD as the dir's HEAD) | :84 |
| :84 outer commit leaves hash | same as :74 | :84 |
| :86 unreadable non-test file test | except OSError branch made `pass` (skip widened to silence every OSError) | :91 |
| :90 exit 0 | unreadable branch does `sys.exit(1)` | :90 |
| :91 names notes.txt unreadable | same widened-skip break | :91 |

## Build, lint
- `bash -n`, `shellcheck -S warning`, and `py_compile`: clean. No codegen or build command set.

## Invariant check
Merging stays gated: no effect. `directory_state` result unchanged. Hash unchanged for directories.

## Unverified assumptions
None added. The ticket's two are covered by the tests (nested repo listed as a directory entry; uninitialized submodule resolves to the outer repo, test :74).

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 0f90789b48f6261e1a4459c0a7e2dd3c726a5efe

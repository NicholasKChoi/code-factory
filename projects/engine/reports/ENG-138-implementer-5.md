# ENG-138 implementer 5 (Rework 1)

- Ticket: ENG-138 (rework pass, Rework 1 Required fixes; all 5 boxes ticked in the ticket)
- Branch: eng-138-mutation-record-untracked-fails-closed
- Tip: 2c1d0677d4ccac19077085d853a58cca98eb56e3 (one new commit on 8cd2248)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-138-mutation-record-untracked-fails-closed
- Own-commit check: skipped. The checkout had no `origin/<branch>` ref before the call; checkout.sh reused it at 8cd2248, so the tip did not change.

## Files touched (this pass)

- scripts/tree-record.sh: usage guard `[[ $# -eq 1 && -n $1 ]]` (exit 2 on an empty <dir>); the header exit line now says "2 usage, including an empty <dir>."; mode 100644 -> 100755.
- tests/acceptance/test_tree_record.py: new `test_empty_dir_is_a_usage_error_not_the_cwd`; `test_ignored_file_does_not_change_the_hash` split into two subTests ("ignored file appears", "ignored file content changes").
- references/common.md: the replacement text for lines 213 and 232, applied verbatim from review-4.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p 'test_tree_record.py'` (via run.sh): 10 tests, OK.
- `python3 -m unittest discover -s tests/acceptance -p 'test_allow_coverage.py'`: 19 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 tests, OK (37 skipped because discord.py is not installed).
- Invariants the tests encode: an empty <dir> never records the cwd; a failed record never prints a hash line; an ignored file never affects the hash, whether it appears or its content changes.
- I did not run the whole acceptance suite. That run belongs to acceptance-test.

## Pre-existing tests edited

- test_tree_record.py:test_ignored_file_does_not_change_the_hash was split into subTests. It is this ticket's own test, and Rework 1 box 3 requires the split.

## Doc claims

- tree-record.sh header: "2 usage, including an empty <dir>." Line 15, `[[ $# -eq 1 && -n $1 ]] || { ...; exit 2; }`, makes it true.
- common.md step 1: "A non-zero exit is reported in the role's own blocked verdict (`blocked` for the implementer, BLOCKER for acceptance-test), never recorded as a match." This is review-4's text, applied verbatim.
- common.md step 5: "a failed call is reported as in step 1." This is review-4's text, applied verbatim.

## Bug regression

This pass makes no change to the record. Implementer-3 recorded break 1 (base tracked-diff-only hash) against `test_editing_an_untracked_file_changes_the_hash`, and this pass did not change that test. The script does not exist at the base, so the base behavior is reproduced as a break.

## Mutation checks (this pass's added or changed items)

All checks ran in the `mutate-ENG-138` scratch, created from the branch at 2c1d067 after the commit, so nothing needed copying. No provisioning was needed: the tests use only the Python stdlib, and codegen and acceptanceSetup are empty. Each break was reset with `git checkout -- scripts/tree-record.sh && git diff --exit-code`, which printed "reset" each time.

1. tree-record.sh:15, reverted to `[[ $# -eq 1 ]]` (the review's break), run against `test_empty_dir_is_a_usage_error_not_the_cwd` returncode. It failed with `assertEqual(done.returncode, 2)`: 0 != 2. This is the rejected alternative, treating "" as the cwd.
2. tree-record.sh:15, the usage branch also prints `hash x` and still exits 2, run against the same test's no-hash assertion. It failed with `assertNotIn("hash ", done.stdout)`: 'hash x' found.
3. tree-record.sh:18,19,24,25, `|| exit 1` changed to `|| rc=1`, with `exit "${rc:-0}"` added at the end. Run against the `test_failures_exit_non_zero_with_no_hash_line` rows (plain, missing) and `test_failed_diff_is_not_hashed_as_empty_input`, all three failed at `assertNotIn("hash ", ...)` (lines 71 and 78). The returncode assertions passed, so each failure is on its own check.
4. tree-record.sh:25, ignored paths (`ls-files --others --ignored --exclude-standard`) appended to the hash input without content. Run against the subTest "ignored file appears", it failed on assertEqual. Row "content changes" passed.
5. tree-record.sh:20, `--exclude-standard` dropped. Run against the subTest "ignored file content changes", it failed on its own assertEqual (hash 0efbf82 != 788d034). Row "appears" failed too.

Task checkout record before and after the scratch, taken with `bash scripts/tree-record.sh <task checkout>`: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. The records are identical. The scratch was removed.

## Codegen, build, lint

- codegen and build are not set.
- lint (`commands.lint` via run.sh) exited 0. `bash -n`, `py_compile`, and `shellcheck -S warning` were all clean.
- `git diff --stat origin/main` shows only the 7 files the ticket names, with no tool-made changes.

## Invariant check

- Rules agree across agents: holds. common.md steps 1 and 5 now use the role's own blocked verdict, which matches step 3 and acceptance-test's BLOCKER.
- Merging stays gated: holds. The script is still read-only.
- Plugin paths stay portable: unchanged.

## Unverified assumptions added

None.

## Out-of-scope findings

None new. Review-4's non-blocking notes still stand: ls-files is scoped to a subdirectory <dir>, and a dangling symlink or nested repo fails closed.

## Status

needs_review

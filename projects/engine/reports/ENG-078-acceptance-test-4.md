# ENG-078 acceptance-test 4

Verdict: BLOCKED. No tests were run and nothing was committed.

## Why

The task checkout `$FACTORY_DIR/worktrees/eng-078-auto-pull-main` (HEAD 65f76344cfe6bf0ebedb5e19ae51f18a085462fa) has an uncommitted modification to the non-test file `scripts/pull-main.sh`. It looks like a mutation break left over from an earlier acceptance run that was never undone:

```
-g merge-base --is-ancestor "$old" "$new" || skip "not fast-forwardable (local $base has commits origin/$base lacks)"
+true
```

This removes the not-fast-forwardable guard. Any run against this working tree would produce a false failure of `test_skips_diverged`, and it must not be committed.

I tried `git checkout -- scripts/pull-main.sh` twice, which is the instructed undo. The permission classifier denied both calls as destructive. I did not work around the denial. The owner needs to run that command in the task checkout, or allow it. Then rerun this gate.

## State found

- `tests/acceptance/test_pull_main.py` is already committed (commits 787f2aa and 3b91b61) and covers: fast-forward, current, checkout-path resolution, state-dir resolution, untracked files, overwrite skip, fetch failure, failing git guard (corrupt index), bad arguments, and 9 skip rows (other branch, detached, modified, staged, diverged, merge, rebase, cherry-pick, bisect).
- No new tests were needed beyond this file. The Rework 1 and 2 criteria are covered by the failing-guard test and by the fetch row. The manage.md and CHANGELOG text criteria are not expressible in this harness beyond what `test_allow_coverage.py` already scans.
- Mutation checks: none done in this run. The leftover diff above is evidence that a prior run broke the diverged guard. I cannot confirm that run saw its test fail.

## Needed from the manager

1. Restore the file with `git checkout -- scripts/pull-main.sh` in the task checkout, with owner approval.
2. Rerun acceptance-test to run `commands.acceptance`, do the mutation checks, and commit if any test changes.

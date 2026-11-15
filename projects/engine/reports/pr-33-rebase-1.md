# PR 33 rebase 1

Rebased `eng-003-checkout-sh-task-fetch-remove` onto main 0878c21.

| branch | old tip | new tip | own commits | PR base | footer |
|---|---|---|---|---|---|
| eng-003-checkout-sh-task-fetch-remove | 61c803a | 5146be5fa7e3fda6cd5cecdd67e74c7212fb1075 | 5 | main | unchanged (single-entry stack, already correct) |

- Replay base: d4af824^ (old main). Verified main is an ancestor and `origin/main..HEAD` shows exactly the 5 `+` commits.
- Conflict: CHANGELOG.md `## Unreleased` only, in the first commit. Resolved by keeping both: main's two entries, then this branch's checkout.sh entry. Nothing else changed.
- `bash -n` on scripts/checkout.sh, allow.sh, code-repo.sh: OK.
- `python3 -m unittest discover -s tests/acceptance`: 125 tests, OK.
- Pushed with force-with-lease against 61c803a.

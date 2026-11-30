# PR 254 rebase

Branch eng-185-standalone-pr-base-check rebased onto origin/main (072c928) and force-pushed with lease.

| branch | new tip | own commits | PR base | footer |
|---|---|---|---|---|
| eng-185-standalone-pr-base-check | 35633381 (full SHA not recorded; old 871c1f0) | 1 | main | not touched (standalone) |

- Conflict: docs/guide.md PR row. Kept main's row text (includes `required-checks.sh`) and added the PR's phrase "refuses a standalone PR stacked on another task's branch" after `pr.sh (opens draft PRs`. No behavior judgment.
- No migration in the PR; `scripts/migration-check.sh` exit 0.
- `bash -n` and `shellcheck -S warning` on scripts/pr.sh pass; tests/acceptance/test_pr.py: 20 tests OK.

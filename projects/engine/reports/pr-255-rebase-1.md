# PR 255 rebase

Branch eng-184-rebase-above-hand-merged-pr rebased onto origin/main (072c928) and force-pushed with lease.
New head: fb484530 (full SHA in the push output; 2 own commits, PR base main). No children. Footer unchanged (standalone).

Conflict: docs/guide.md PR row. Kept this PR's wording and added main's `required-checks.sh (reads autoMerge.requiredChecks for both)` entry. No migration in the PR; migration-check.sh passes.

Checks: bash -n and shellcheck -S warning on scripts/pr.sh and scripts/rebase.sh clean; acceptance test_pr.py (23) and test_rebase*.py (24) pass.

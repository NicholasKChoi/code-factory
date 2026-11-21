# Tech-lead report: batch ENG-112-ENG-113

Decision: no blockers, no untested hotspots. Two independent draft PRs opened (no stack).

- #165 https://github.com/NicholasKChoi/code-factory/pull/165 base main, new, head facd3619df0d38d56395d9ea587e354cd54c6fde (ENG-112)
  - Merge risk: **low** - revert fully undoes it, no public surface or criticalPaths symbol, acceptance tests pin it.
  - Review focus: No hotspots (one-line default-path change; tests cover cross-TMPDIR, default dir, override, uncreatable dir).
- #166 https://github.com/NicholasKChoi/code-factory/pull/166 base main, new, head a286e797a22f3b9ddd4381afc36145c7d94e10f0 (ENG-113)
  - Merge risk: **low** - docs only.
  - Review focus: No hotspots: docs-only change.

Reviewed: each branch against merge-base 5b824ac. ENG-112: CHANGELOG.md, scripts/serve.sh, tests/acceptance/test_serve.py (+119/-3). ENG-113: CHANGELOG.md, docs/guide.md (+49). Branches are independent (neither is an ancestor of the other), each diff holds only its own task.

Notes: serve.sh with HOME unset fails under `set -u`, same as the sibling scripts (non-blocking, no production producer cited).

# Simplify: ENG-003 (batch-ENG-003-ENG-003-simplify-1)

Verdict: no change. Tip stays 61c803a.

Read common.md, CLAUDE.md, and LESSONS.md (empty). checkout.sh (494 lines) went through four review rounds of fail-closed guard fixes; every helper has multiple call sites or a hidden-constraint comment, and I judged no trim worth the risk to a script that deletes directories. The test file is already table-driven.

Tests: bot/tests OK (skipped=18); acceptance test_checkout.py 97 tests OK (29s).

Out of scope: `die_legacy` in scripts/checkout.sh says to "rerun bash '$self' convert '$factory'", but checkout.sh has no `convert` subcommand; confirm the message points at something that exists. The untracked `.verify/` dir in the worktree is not committed.

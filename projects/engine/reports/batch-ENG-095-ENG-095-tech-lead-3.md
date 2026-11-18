# Tech-lead gate: batch ENG-095-ENG-095

## Decision
PASS - draft PR opened.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/145 - base `main` - new - head 8d9f22bdbed59c06613a7f79552315cfc0096418
  - Title: `chore: Reconcile removes a merged PR's leftover merge-body files`

### Merge risk
**low** - prompt text in a non-critical passage plus a test; a revert fully undoes it, no public surface or `criticalPaths` symbol is touched, and the new instruction is pinned by a test

### Review focus
No hotspots: the change adds one idempotent cleanup call whose script is unchanged, and a test pins the instruction's wording and its position in reconcile step 0.

## Reviewed
- Range: 018674807bc5e931ba0d3cecee588f7aa2b8aec0...8d9f22bdbed59c06613a7f79552315cfc0096418 (1 commit)
- Files: commands/manage.md (+4), CHANGELOG.md (+3), tests/acceptance/test_merge_message.py (+36). 43 insertions total, 0 deletions.
- Checked: the invariants (Rules agree across agents: the failure wording matches Auto-merge's own `clean` call at manage.md:1341-1342, and drive mode / Auto-merge reconcile via "per `run` step 0 (Merges)", so a duplicate `clean` after Auto-merge is idempotent; Merging stays gated: no gh pr create/ready/merge added; Plugin paths: `${CLAUDE_PLUGIN_ROOT}` used). `merge-message.sh clean` header confirms it removes only `pr-<n>-merge-body-<k>.md`, exits 0 when none exist, and prints the path on exit 1. The PR has already merged when reconcile sees it, so removing the body file cannot race a pending merge call. Also one manager per project (lock).
- tests/acceptance/test_merge_message.py: 23 tests OK locally.
- No `GitHub issue #` in the ticket Source, so the body has no Fixes/Refs line.

## Non-blocking notes
- Open PR #143 also edits commands/manage.md, in a different passage. Whichever merges second may need a rebase.

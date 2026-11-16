# Tech-lead: batch ENG-063-ENG-063

## Decision
PASS - no blockers, no untested hotspots. Opened one draft PR.

## Opened PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/111 - base `main` - new - head `9a2e166b9f3fa564e8765fd53aeb26f74fcbb506` (branch `eng-063-simplify-skips-branch-below-update-task`)

  ## Merge risk
  **low** - prompt prose only: a revert fully undoes it, it touches no public surface (API, schema, CLI arguments, config, state format) and no `criticalPaths` file.

  ## Review focus
  No hotspots: the change is prose in one manager prompt, which no test can pin. It removes work rather than adding it (simplify skips some branches), adds no push, PR, or merge step, and a manager that misses a member still falls back to the existing exit 4 human-stop before anything is pushed.

The body has no issue line (Source is a BACKLOG item, no `GitHub issue #<n>`) and no Preview checks section (Unverified assumptions: none). Body file: /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/batch-ENG-063-ENG-063-tech-lead-pr-body.md

## Reviewed
- Range `a3b938e..9a2e166` (2 commits: 0a90b37, 9a2e166), merge base with origin/main `a3b938eb08a3a9d01f4650c346bf811dd73ae860`.
- Files: `commands/manage.md` (+11/-6, Batch gate steps 2 and 4), `CHANGELOG.md` (+7). Total +18/-6.
- Checked against invariants: Rules agree across agents (grepped commands/, agents/, pipelines/, references/, README.md, docs/ for statements that simplify rewrites an update branch or relies on step 4 stopping for it; none remain; `agents/tech-lead.md` step 3's "plain push suffices" claim does not depend on simplify and stays true); Merging stays gated (no push, PR, or merge step added; tech-lead no-force push unchanged). Plugin paths and state-upgrade invariants not touched.
- Traced: L(update) below U(update), origin unchanged: L skipped, U trimmed in place, rebase of U onto unchanged L is a no-op, step 4 sees no move, both pushes fast-forward. New-only stack and update-on-top stack keep the old trim-and-rebase path.

## Non-blocking notes
- README.md:49 still says simplify "trims each batch before suite"; already loose (low-risk tasks were skipped before), not a contradiction.

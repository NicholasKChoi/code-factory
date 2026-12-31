# Tech-lead report: batch ENG-328-ENG-328

## Decision
OPENED. No blockers, no untested hotspots.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/444 - base `main`, new, head `136c4d74bd439665efe51ccef5633d09a4b95f08`

## Merge risk
**low** - documentation only; a revert fully undoes it and no public surface or critical path changes.

## Review focus
No hotspots: the change adds prose to the guide and no runnable behavior.

## Reviewed
- Range `334396afa9aff5ffe166d78250ae7b89f4ed86cb..136c4d74bd439665efe51ccef5633d09a4b95f08` (one commit).
- One file, `docs/guide.md`, +39/-0.
- Read the claims against `scripts/ticket-deps.py` `main` and `scripts/ticket-lint.py` `read_critical_paths`, `spec_checks`, and `main`.
- Stack check: the single task sits directly on `origin/main`.
- The PR body ends the text above the stack footer with the session's attribution lines, so a footer rewrite keeps them.

## Non-blocking notes
- Outside the diff: the `templates/REPO.md` `criticalPaths` comment says "or a bare glob string", but `spec_checks` in `scripts/ticket-lint.py` compares exact strings, so the lint never matches a glob entry.
- `docs/guide.md` list forms: a bare path starting with `[` or `{` is rejected and must be quoted; the guide does not say so. The error is loud.

## Verdict
verdict: OPENED
pr: ENG-328 444 136c4d74bd439665efe51ccef5633d09a4b95f08 new

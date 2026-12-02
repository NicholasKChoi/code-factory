# Tech-lead report: ENG-213

Decision: no blockers, no hotspots. Prose-only diff to two agent prompts; the claim-row rule reads the same in both and no invariant is touched.

Opened:
- https://github.com/NicholasKChoi/code-factory/pull/302, base main, new, head 4dfa812e65c031cf70876d949215e42acc213759

## Merge risk
**low** - prose-only edits to two agent prompts; a revert undoes it and no public surface or `criticalPaths` symbol is touched.

## Review focus
No hotspots: prose-only change to agent instructions, no executable logic.

Reviewed: origin/main...4dfa812 (agents/implementer.md, agents/review.md; +16/-7).

Notes: none.

## Verdict
verdict: OPENED
pr: ENG-213 302 4dfa812e65c031cf70876d949215e42acc213759 new

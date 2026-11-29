# Tech-lead report: batch ENG-175

Decision: no blockers, no untested hotspots. Pushed and opened a draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/251, base main, new, head 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf

## Merge risk
**medium** - adds a new script and a new always-allowed `allow.sh` rule (public CLI and permission surface); backward-compatible and a revert undoes it.

## Review focus
- `scripts/decided.sh:112-118` - a substring or raw-glossed `blocks` match would show another ticket's answered decision on this item - check the first-token, exact-equality match - pinned by `tests/acceptance/test_decided.py`: test_blocks_matches_whole_first_token
- `scripts/decided.sh:47-75` - printing a still-open Owner decisions entry, or cutting a wrapped Defaults entry, would show the owner a wrong "decided" fact - check section boundaries and continuation joining - pinned by `tests/acceptance/test_decided.py`: test_all_three_sources_for_a_task

## Reviewed
Commits origin/main..42ce9bb (3 commits), 8 files, +302/-8. No invariant violation. `decided.sh` is read-only, has no network or git use, and guards the design path with a safe-name regex. An empty answer cannot crash it because `board.py` strips the answer first.

## Notes
- The `allow.sh` rule is read-only and low impact.
- The repo's CLAUDE.md reads "private" in the scratch checkout and "public" in the main checkout. This is not an issue for the PR.

## Verdict
verdict: OPENED
pr: ENG-175 251 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf new

# Tech-lead report: batch ENG-322-ENG-322

Decision: no blockers, no untested hotspots. Opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/407 (base main, new), head bd5542887d60f8182a673bbe9ee636db0302f4ed

## Merge risk
**medium** - changes `next.py`'s printed `forced:`/`why:` output, which `drive-loop.py` reads to rerun or stop; backward-compatible and a revert undoes it.

## Review focus
- `scripts/next.py:490-496` - every pick (including `wait` and `merge`) is forced while an answered item exists, so a pass that routes nothing is rerun once and then stops the drive loop with exit 1 - check the manager really routes before the mode's work - pinned by `tests/acceptance/test_next.py`: test_answered_items_force_the_pick_and_are_named_on_why (asserts pick, forced yes, and the ids named once in sorted order).

## Reviewed
Range origin/main...bd554288 (3 commits), 13 files, +163/-73: `scripts/next.py`, `scripts/drive-loop.py` (docstring), `commands/manage.md`, `references/manage/{lean,questions}.md`, and tests. Invariants checked: rules agree across agents (prose and docstring updated together), plugin paths portable, merging stays gated (no gh calls added). No state-format change, so no migration needed.

## Notes
- Non-blocking: long docstring lines in `scripts/next.py`; a stale clause near `next.py:28-29` (carried from review).

## Verdict
verdict: OPENED
pr: ENG-322 407 bd5542887d60f8182a673bbe9ee636db0302f4ed new

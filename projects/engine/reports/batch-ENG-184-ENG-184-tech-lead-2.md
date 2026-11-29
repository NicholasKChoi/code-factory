# Tech-lead gate: ENG-184

Decision: no blockers, no untested hotspots. Opened draft PR.

- #255 https://github.com/NicholasKChoi/code-factory/pull/255, base main, new, head 7d5c8ed72377e882510f305a288e2695293957a1

## Merge risk
**medium** - adds a `pr.sh` subcommand (a public CLI surface, backward-compatible) and a new manager caller of Rebases; a revert undoes both, and no `criticalPaths` symbol changes.

## Review focus
- `scripts/pr.sh:146-161` - a base re-point sent to the wrong PR or with a wrong value retargets a live PR to a dead branch - check the read-then-PATCH order and the string field - pinned by `tests/acceptance/test_pr.py`: test_retargets_a_pr_whose_base_is_the_merged_branch
- `commands/manage.md:1033-1035` - a reconcile call on a row already `integrated` would rebase the children twice - check the "turns integrated in this pass" condition - prompt prose, not test-pinned (the criterion is review-checked; not a code hotspot)

## Reviewed
`origin/main...eng-184-rebase-above-hand-merged-pr`: 6 files, +139/-19 (tests +65). Invariants checked: Rules agree across agents (rework fixes applied at manage.md:252 and 1033; Bookkeeping, babysitting, and guide statements agree), Merging stays gated (no pr create/ready/merge added), Plugin paths portable (`${CLAUDE_PLUGIN_ROOT}` used).

## Notes (non-blocking)
- The explicit `-*` check in `pr.sh base` is redundant with `git check-ref-format --branch`.
- No ticket names a `GitHub issue #n`, so the PR body has no Fixes/Refs line.

## Verdict
verdict: OPENED
pr: ENG-184 255 7d5c8ed72377e882510f305a288e2695293957a1 new

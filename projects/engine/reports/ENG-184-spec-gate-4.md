# ENG-184 spec gate (round 4)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-184-rebase-above-hand-merged-pr.md (risk standard, base origin/main).

Lint: exit 0, one warning (criterion 5, review-only). The warning is acceptable. The criterion covers manage.md and rebase.md prose that no test can run, and the `pr.sh base` script behind it is tested by criteria 1-4.

The round-2 gap is closed. Criterion 6 now uses the bottom PR of a stack as its worked input, and a separate middle-PR input goes under Needs you. Both match Scope.

Checked against origin/main:
- `pr.sh` has no `base` subcommand. Its header and `usage()` have the shape Scope describes, with `footer` as the model for the `gh api` PATCH.
- `agents/rebase.md` Bookkeeping 1 holds the inline `gh api ... -f base=<parent>`.
- `rebase.sh` `--merged` is described as the Auto-merge path and accepts `<parent>` or `<merged>` as the lowest child's base.
- `manage.md` Rebases, step 0.2 and the open-PR pass "No Rebases step follows" statement exist where Scope says.
- `docs/guide.md` line 150 holds the `PR` row and line 286 the `rebase` row.
- `test_pr.py` has a "usage errors without gh" test style to follow. No case pins usage text, so the implementer reports "none edited" for that Scope line.

## Notes
- Scope's "Existing tests" line about `test_pr.py` usage-pinning cases finds none. The implementer should report that and not hunt.

## Verdict
verdict: READY

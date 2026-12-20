# ENG-256 spec-gate (7)

Read at `origin/main`. ENG-252 and ENG-257 are not integrated, so I read their tickets and `design/M6.md`. ticket-lint printed no errors: sibling-overlap warnings only (hub file `commands/manage.md`, passages disjoint, which the ticket says) and the `review-only` warning on the "same decisions" criterion.

## Notes

- Gate 5's one gap is closed. Scope, criterion 6, and the Contracts criterion now pass `--skip-rebase-above <merged PR>` on every after-merge `reconcile.py run` call. That matches ENG-257's Arguments, Output, and Out of scope, and `design/M6.md` lines 164 to 176 and 233 to 234. The `run` step 0 sentence ("makes no reconcile call either", `commands/manage.md` line 1230 at base) is named in Scope, and ENG-257 replaces it.
- Review-focus decisions, each with a test criterion: the pin hand-off (the chain case in `test_automerge.py`), the checks call (the exit 124 row, plus ENG-252's usage-error cases), and the reconcile after a merge (ENG-257's `test_reconcile.py` cases).
- The "same decisions" criterion and the exit routing in the prose are text no test runs, so reviewer confirmation is allowed. The ticket says so under Unverified assumptions.
- The byte-shrink criterion is backed by `test_load_budget.py`.
- The Batch step 5 passages exist at base. Sibling tickets touch other passages of the same file.

## Verdict
verdict: READY

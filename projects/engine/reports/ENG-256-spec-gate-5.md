# ENG-256 spec-gate (5)

Read at `origin/main` (base prose present: Batch step 5, babysit On GREEN, Open-PR pass steps 3 to 5, Final summary decline rule, the `run` step 0 sentence "makes no reconcile call either"). ENG-252 and ENG-257 are not integrated (both `needs_spec`), so I read their Scope from their ticket files and the M6 design. ticket-lint: no errors; sibling-overlap warnings only (hub file `commands/manage.md`, disjoint passages, which the ticket now says); one `review-only` warning on the "same decisions" criterion.

## Notes

- Re-spec 2 closed gate 3's gaps: Type is Feature, Risk is high, Out of scope is fixed, and the three Review-focus decisions (pin hand-off, checks from a real call, reconcile after a merge) each point at a test criterion.
- The "same decisions for the same inputs" criterion (lint `review-only`) and the exit routing in the callers' prose are text no test runs, so reviewer confirmation is allowed. The chain case tests the scripts in call order; it cannot prove the prose follows that order, and the ticket already says so under Unverified assumptions.
- The byte-shrink criterion (4,000 fewer bytes) is a design budget target backed by `test_load_budget.py`, so it is acceptable.

## Spec gaps

- Scope, After-merge reconcile, and the Contracts criteria (6, 9) - the ticket tells the manager to call `reconcile.py run` and "ignore" its `rebase-above` line. ENG-257's Scope (Arguments, Output, Out of scope) adds `--skip-rebase-above <pr>` to `reconcile.py run`, which drops the `rebase-above` line of the PR just merged, and its Out of scope says ENG-256 "passes `--skip-rebase-above`". The M6 design contract has no such flag, and this ticket quotes the design's argument list. An implementer would write the call without the flag. A call without it prints the line, and the manager must then drop it by hand, which is the prose-level decision the flag exists to remove. A mismatch with a Depends-on ticket is a gap. Fix: Scope names that each call after a `merge.sh run` exit 0 (Auto-merge exit 0 bullet, Open-PR pass step 4, any Batch step 5 or babysit On GREEN reconcile wording) passes `--skip-rebase-above <the merged PR number>`. Criterion 6 then says the `rebase-above` line of the merged PR does not print, not that it is "ignored", and the Contracts criterion cites ENG-257's `--skip-rebase-above` cases in `test_reconcile.py`. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

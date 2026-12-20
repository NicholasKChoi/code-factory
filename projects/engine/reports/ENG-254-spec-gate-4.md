# ENG-254 spec-gate 4

Read at `origin/main`. The Depends-on ticket ENG-246 (`state.py`) is not integrated, so I read its ticket for the `state.graph` contract. Nothing in ENG-254 conflicts with it.

## Lint
`ticket-lint.py` printed no errors. It printed two kinds of warning.
- **sibling-overlap:** The warnings name `commands/manage.md`, `scripts/run-pass.py`, `docs/guide.md`, and the allow and load-budget tests, shared with ENG-247 through ENG-257. The ticket says the sibling tickets edit other `manage.md` sections and other `run-pass.py` functions, so the regions are disjoint. That covers the warnings.
- **review-only:** This is criterion 9, the `manage.md` prose. It is text no test can run, so reviewer confirmation is allowed. `test_load_budget.py` and `test_allow_coverage.py` back it.

## Checked
- **Grounded scope:** `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria`, `SOURCE`, `REWORK_HEAD`, and `CRIT_ITEM` exist in `scripts/run-pass.py`. `Pass.bounce` matches the described write half. Its order is no fixes, then the cap and threshold checks, then the criterion rewrite, then the write, then lint, then the row set. That agrees with the ticket's "no Required fixes wins over the cap" rule.
- **Respec 1 gaps from spec-gate 2:** All three are closed.
  - Unparsed is exit 2 and a non-bounce word is exit 3.
  - The `append` seam is defined: it takes write and row-set callables and returns N, the new `reworkCount`, and the lint warnings. Its errors carry the handoff inputs. A criterion pins a single `set` line per bounce.
  - `--rebase` is dropped, and the `--text` rules are stated and tested.
- **Seam fit:** The driver's `write_ticket` and `set_row` have the signatures the ticket uses. `set_row` logs `set <id> rework reworkCount=<n>` and keeps the move and touched bookkeeping. `lint_ticket` logs the warnings. The driver's `text_only` rule is `gate == "review" and text-only == yes`, which matches the new flag rule.
- **Test and doc dependents:** No test or script outside `run-pass.py` references the moved names. The only doc that states the Source format is `commands/manage.md:978`, and Scope names it. `docs/guide.md` stays true.
- **Other items:**
  - Risk `standard` fits. No `criticalPaths` entry applies, and the Invariants are named.
  - `On merge: none` is correct, with no migration.
  - Size is about 240 LOC.
  - The only exception clause is `--text` agreement with `text-only`, and that is stated in the script.

## Notes
- `append` reads `reworkCount` and `branchTip` from the graph file, while the driver's cap check reads its in-memory row. The driver sets rows through `graph.sh` on every move, so the two agree today. The implementer should keep it that way.
- `rework.py` imports `state.graph`, so the implementation stays blocked until ENG-246 lands. The Depends-on already says so.

## Verdict
verdict: READY

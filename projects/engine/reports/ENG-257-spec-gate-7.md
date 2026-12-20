# ENG-257 spec gate (report 7)

Checks run: `git fetch`, `code-repo.sh`, `ticket-lint.py --graph --spec` (no errors; 17 sibling-overlap warnings, the LOC warning, the review-only warning on criterion 15). Reads at `origin/main`: `scripts/declines.py` (`HEX` exists), `scripts/merge.sh` (cites run step 0.5; labels kept), and `design/M6.md` `scripts/reconcile.py` (lines 162-195), Contracts caller table, and Failure table. The ENG-246 and ENG-251 tickets are unchanged since report 5.

## Notes

- The gap from report 5 is closed. `design/M6.md` now gives `run <PROJECT_DIR> <host/repo> <baseBranch> [--always-read] [--skip-rebase-above <pr>]`, the flag's meaning, the no-effect row, the bad or repeated option row, and both caller rows. The ticket's Open questions is `None`, and Scope and criteria 2 and 14 match the design.
- Sibling-overlap warnings on `commands/manage.md`, `test_load_budget.py`, `TASK-GRAPH.md`, `checkpoint.json`, `declines.py`, and `merge.sh` are textual conflicts in different sections or reads. The rebase agent resolves them, so the tickets can run in parallel.
- LOC 430 has a stated reason: one ordered read, write, and print sequence with one rerun rule. Accepted.
- Criterion 15 (review-only warning) covers `manage.md` prose. The two decisions left in prose are keyed on lines that criteria 3, 101, and 102 pin. Reviewer confirmation is acceptable.
- Risk `high` is right. Each hotspot has a test that fails when it breaks: write order and `lastBaseSha` last (criterion 8), the `UNKNOWN` hold-back (7), `rebase-above` children and `--skip-rebase-above` (2), a non-`baseBranch` base (3), dedupe latest-line and tip (12), and the two commands agreeing on the line (13).
- `scripts/state.py` and the `--caller` flag are not on main. Their names were checked against the ENG-246 and ENG-251 tickets.

## Verdict

verdict: READY

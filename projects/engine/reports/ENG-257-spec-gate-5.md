# ENG-257 spec gate (report 5)

Checks run: `code-repo.sh`, `ticket-lint.py --graph --spec` (no errors; 17 sibling-overlap warnings, the LOC warning, the review-only warning on criterion 15, the open-question warning), reads at `origin/main` of `scripts/declines.py` (`HEX` exists), `scripts/graph.sh` (`add`, `set`, `archive` forms match Scope), `templates/REPO.md` (`humanReviewSignal` exists), `design/M6.md` (`scripts/reconcile.py` Contract, caller table, Failure table), and the ENG-246 and ENG-251 tickets (`state` names `graph`, `deps`, `checkpoint`, `recorded_head`, `update_checkpoint`, `run_logs`, `StateError` match; ENG-246 adds the `reconcile.py` allow rule). `scripts/state.py` is not on main yet, so those names were checked against the ENG-246 ticket.

## Notes

- Sibling-overlap warnings: `commands/manage.md`, `docs/guide.md`, and `test_load_budget.py` overlaps are mechanical conflicts the rebase agent resolves; the `checkpoint.json`, `TASK-GRAPH.md`, `declines.py`, and `merge.sh` overlaps are reads or mentions, not edits of the same lines. They can run in parallel.
- LOC 430: the estimate says why it is one unit (one ordered read/write/print sequence with one rerun rule). Accepted.
- Criterion 15 (review-only warning) covers `manage.md` prose, and the decisions it names are tested by criteria 1 to 14. Reviewer confirmation is acceptable.
- Risk `high` is right. The `high` hotspots each have a failing test: write order and `lastBaseSha` last (criterion 8), `UNKNOWN` hold-back (7), `rebase-above` children and `--skip-rebase-above` (2), non-`baseBranch` base (3), dedupe latest-line and tip (12), the two commands agreeing on the line (13).
- Items 1, 2, 4, 6 to 9, 11 to 13, 15, 17 hold on the earlier gate's search and my re-reads; no test, agent, or doc outside `commands/manage.md` pins the changed wording.

## Spec gaps

- Contracts / Open questions - the ticket adds `--skip-rebase-above <pr>` to `reconcile.py run`, but `design/M6.md` `scripts/reconcile.py` still gives the usage as `run <PROJECT_DIR> <host/repo> <baseBranch> [--always-read]` and says that after `merge.sh run` exit 0 the `rebase-above` line "is ignored" by the manager (prose). The ticket's own Open questions still holds the designer question asking for this flag to be confirmed and added to the design's usage and caller row. Until it is, the ticket contradicts the design on a `high` ticket's hotspot, the Auto-merge rebase caller (ENG-256 passes the flag), and an implementer cannot tell whether the design's prose rule or the ticket's flag wins. Fix: the designer adds the flag (name, meaning "drops only the named PR's `rebase-above` line") to the `reconcile.py run` usage, the caller row, and the "line is ignored" sentence in `design/M6.md`, then the ticket's open question is deleted (or the ticket drops the flag and restores the prose rule, which then needs a test-covered alternative).

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

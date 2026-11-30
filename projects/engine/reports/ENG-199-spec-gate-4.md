# ENG-199 spec gate 4

Lint: 0 errors, 1 warning (criterion 8 review-only; accepted below).

The ENG-194 helpers `scope_paths`, `depends_on`, `reaches` and `DONE` exist at the tip of `eng-194-lint-sibling-overlap-warning`. `read_critical_paths`, `read_graph` and `find_state_file` exist at the base. The graph has `pr` and `ticket` columns. The `stateVersion: 12` literal at `tests/acceptance/test_pass_driver_migration.py:124` is named, and `test_task_clones_migration.py:645` already asserts the highest-migration rule. `tests/acceptance/test_allow_coverage.py` exists. The standalone and docs `dependsOn=<sibling id>` bullets are named correctly. The two gaps from spec gate 2 are closed by Re-spec 1.

## Notes

- Criterion 8's lint warning: the prose half is text a reviewer may confirm, and the allow-rule half is already pinned by `test_allow_coverage.py`, which the criterion names.
- ENG-200 edits `scripts/ticket-lint.py`, and this ticket generalizes `read_critical_paths` in the same file. Both depend only on ENG-194, so they can conflict at merge. The rebase agent handles it, but a `Depends on` between them would avoid it.
- `ticket-lint.py` `sibling-overlap` still warns on hub files that the new script skips. The ticket accepts this.

## Verdict
verdict: READY

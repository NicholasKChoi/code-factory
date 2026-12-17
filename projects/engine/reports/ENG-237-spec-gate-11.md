# ENG-237 spec-gate report 11 (re-spec 3)

Read at origin/main after fetch. ENG-234, ENG-236, and ENG-238 are all `integrated` in TASK-GRAPH. Lint: no errors. The warnings were sibling-overlap (ENG-226, ENG-227, ENG-228) and the review-only warning on criterion 4. Criterion 4 is doc, prompt, and comment text and may stay reviewer-confirmed. The sibling tickets edit different sentences of the same files, and the rebase path resolves any merge conflict.

## Notes

- The re-spec 3 change closes the earlier gap. Scope Tests and criterion 2 now require every refusal case to run for a milestone row (only `no row` is skipped). They also forbid a `milestone != "none"` skip and a simplify pass dropping the cases.
- `ForkTest` at the base confirms the sites: the `milestone` row of the refusal table (line 413), `test_two_graph_rows_for_the_branch_are_a_mismatch`, and `test_a_pr_stacked_above_the_child_is_a_mismatch` all use `milestone="none"` rows. No other test pins milestone refusal.
- `scripts/rebase.sh` lines 39 and 223 match the ticket's quoted claims.
- `scripts/refresh.py` line 55 also refuses a non-`none` milestone. That is ENG-236's `merge.sh refresh` selection, which Scope and Out of scope exclude, so it is correct to leave it.
- Item 17: the ticket adds no exception clause and lists every statement of the rule it removes.
- High risk: the force-push gate is the row-status, merge-state, row-count, and stack check in `rebase.sh`. Criteria 1 and 2 name `ForkTest` tests that fail when the gate breaks in either direction. Criterion 3 covers the conflict (exit 3) path.

## Verdict

verdict: READY

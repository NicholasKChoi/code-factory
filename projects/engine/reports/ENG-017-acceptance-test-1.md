# ENG-017 acceptance-test 1

Verdict: PASS. Commit 6f8f3f7 on eng-017-graph-list-without-columns. Harness ran: `python3 -m unittest discover -s tests/acceptance`, 235 tests, OK.

## Tests
- `test_list_without_columns_prints_ids` (implementer's, kept): bare `list` exits 0, prints the id. Passes.
- `test_list_without_columns_prints_only_each_rows_id_in_order` (new): two rows with other cells set; bare `list` prints only ids, in row order. Passes.
- `test_rejected_inputs_leave_graph_unchanged` (implementer's, "unknown column on list" asserts stderr `unknown column: nope`): passes.
- Existing `test_list_prints_id_and_named_columns_tab_separated` still passes (criterion 2).
- CHANGELOG criterion is a doc check, not expressible in the harness; seen in the diff: the expected-failure sentence is gone and the new Unreleased entry is present.

## Mutation checks (all undone, `git diff --exit-code scripts/` clean)
- scripts/graph.sh:30 packing made unconditional again: both bare-list tests fail with `1 != 0 : unknown column: `.
- scripts/graph.sh:72 message changed to drop the column name: `test_rejected_inputs_leave_graph_unchanged [unknown column on list]` fails with `'unknown column: nope' not found in 'unknown column\n'`.

## Failures
None. No criteria unexpressible except the CHANGELOG wording.

# ENG-273 acceptance-test 9

## Tests written

- `tests/acceptance/test_babysit_start_graph.py` `test_an_unreadable_graph_fails_with_a_message_naming_graph_py`: babysit-start with a missing graph, and with a graph with no table, exits 1 with empty stdout and stderr `babysit-start.sh: graph.py list: ` (the one shell-caller message the existing tests left unpinned; rebase and checkout clean were already pinned by `test_rebase.py` and `test_checkout.py`).

The diff already carries the model (`test_graph_model.py`), `test_graph.py`, and the run-pass rows. They cover the other criteria, so I wrote nothing else.

## Run

Harness ran. `commands.acceptanceSetup` is empty.
- `test_babysit_start_graph test_graph test_graph_model test_babysit_start test_run_pass`: 634 tests, OK.
- `test_checkout test_rebase test_gate test_reconcile test_rework test_rebases test_fixture test_checkout_model`: 576 tests, OK.
- Skipped tests: none shown.
- Commit: 16ff92f00cce9fd7ebb76730f0530a88e18023b7.
- Lint: `py_compile` of the new file only. The full `commands.lint` was not run.

## Mutation checks

Run in scratch `mutate-ENG-273` (provisioned by `checkout.sh scratch`; no install needed). The new file was copied in and committed there.
- `scripts/babysit-start.sh:121` message changed to `graph.sh list:` (the rejected alternative). Both subtests failed on `assertIn("babysit-start.sh: graph.py list: ")`. Reset.
- `scripts/babysit-start.sh:52` `fail` exit 1 changed to 2. Both subtests failed on `(2, '') != (1, '')`. Reset.
- Test file: the setup run changed to use a branch with no graph row. It failed on `1 != 0`, which covers the good-run assertion. Reset by `git checkout`, and `git diff --exit-code` was clean after each.

tree-record.sh on the task checkout, before and after: `?? tests/acceptance/test_babysit_start_graph.py`, hash 0b9acfa758680b1568f142c13969a6d380778e0a both times, so the two match. The scratch was removed.

## Failures

None.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 16ff92f00cce9fd7ebb76730f0530a88e18023b7

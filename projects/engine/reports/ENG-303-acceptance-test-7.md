# ENG-303 acceptance-test 7

Tip checked: 69fe24b99b5c2f146a459527899d2d391db05d3e (branch eng-303-port-mutation-items).

## Tests written

None. The spec files the diff adds or edits already cover every criterion observable through the boundary:

- `tests/acceptance/test_mutation_items_model.py` with `models/mutation-items.json`: listing states, listing failures (plain dir, bad base, no merge-base), usage exits, and `check` mode, including `impl-9` versus `impl-10` numeric newest-report ordering and `check` on a plain directory. Exits 0, 1 and 2 all appear.
- `test_mutation_items_port.py`: the `.py` against the archived `.sh` for the six work-tree states (hash included) and for each `check` problem, a stdlib-named module beside the script, and a failed `git diff` exiting 1 with empty stdout.
- The existing `test_mutation_items.py`, `test_mutation_items_check.py` and `test_mutation_items_stamp.py`.

## Run

`python3 -m unittest discover -s tests/acceptance -p 'test_mutation_items*.py'` in the task checkout: 243 tests ran and all passed. `commands.acceptanceSetup` is empty, so there was no setup to run. No test was skipped. `py_compile` of `scripts/mutation-items.py` and the five spec files passes. I made no commit, so the branch is clean at the tip.

## Skipped tests

None.

## Mutation checks

None required. I added no tests, rows or assertions, and I changed none in any pre-existing test. I created no `mutate-<id>` scratch, so there is no `tree-record.py` pair to report.

## Criteria not expressible

None.

## Verdict
verdict: PASS
tip: 69fe24b99b5c2f146a459527899d2d391db05d3e

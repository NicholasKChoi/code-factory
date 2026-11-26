# ENG-156 acceptance-test 11

Verdict: PASS (no tests added)
Branch: eng-156-drive-cost-agent-lines at 6f21686542bea0bb040d3be0feb0508e0dc6cfd3. No commit made.

## Tests written

None. The implementer's spec file `tests/acceptance/test_drive_cost.py` already drives `drive-cost.py` through its CLI for every criterion that can be observed at that boundary:

- driver pass with `agent:` lines of several agents (criteria 1, 2)
- stray and `agent:`-later-in-line rows are not passes (criterion 6)
- mixed log (criterion 3)
- non-ticket ids (criterion 4)
- subagents keep their own types and tickets (criterion 5)
- missing transcript, `session=None` and `cost=-` (criterion 4)
- repeated id, sum of costs, first line's owner (criterion 7)
- logged-cost split without cost-state

Adding more would duplicate them.

## Run

- `test_drive_cost.py`: 25 tests, OK.
- Full `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`): 702 tests, OK. The harness ran.
- Task checkout stayed clean (`git status` empty).

## Mutation checks

None run: I added no tests, rows, or assertions. The implementer's breaks are recorded in implementer-5, -7 and -9, and review-10 traced them.

## Failures

None.

## Criteria not expressible

Criterion 8 (header wording has no contradiction): a review check; the repo rules forbid a test of wording.

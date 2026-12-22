# ENG-278 review 8

- Branch `eng-278-port-stale-body`, tip `5e4370c06a82bae7e5936c6cb84868dc72bf20c2`, base `origin/main` 0e8336a3.
- Rework 1 of a tip this gate bounced (`4c855f3`, review 6). Following the bounced-tip delta rule, I checked only that each Required fix landed verbatim and that the change touches nothing else.
- Scratch `review-eng-278-port-stale-body` (removed after this report).

## Blocking findings

None.

## Required fixes check

1. `tests/acceptance/models/stale-body.json:170-176`, (text): **landed verbatim**. The delta `4c855f3..5e4370c` is one commit that changes only these seven lines. In each `impossible` entry with `"input": "unsaved"` (matching, retry-pending, stale, moved, several, other-pr, owner-deleted), only the `why` value changed, and it now matches the review's text character for character. `from` and `input` are unchanged. The JSON parses, and it still holds 7 impossible entries, all `unsaved`.
2. `tests/acceptance/test_stale_body_model.py:151`, claim row: **landed**. `ENG-278-implementer-7.md` holds the exact row `| claim tests/acceptance/test_stale_body_model.py:151 names next.py only | unsaved-idle pattern accepts next\.(py\|sh) (rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |`. It records the break as run this pass against the current model (`next\.py exit 1` changed to `next\.(py|sh) exit 1`, failing at :156).
   - The failing line is the claim's own assertion: `assertFalse(re.search(patterns[0], line % "next.sh"))`.
   - The break is a working version of the rejected alternative.

## Acceptance criteria

Criteria 1-11 stand as review 6 recorded them; none is tagged `(rework N)`. The delta changes only `why` text, which the loader requires but does not interpret, so no criterion's evidence moved. Criterion 1 rests on the implementer's run after the change: 245 tests pass on both impls.

## Invariants touched

The delta touches only model `why` text, so it affects no invariant. Merging stays gated, Rules agree across agents, and Plugin paths stay portable all hold as review 6 found.

## Test files across the branch

`git diff 4c855f3..HEAD` changes no test file except the model JSON. No test was deleted or weakened.

`mutation-items.sh check` ran over the task checkout with base `origin/main` and reports `ENG-278-implementer-5.md` and `ENG-278-implementer-7.md`. I ran it without `--skip-hash`, since no acceptance-test report of this ticket exists. It exited 0 with no problem lines, so the record is current; it skipped `models/stale-body.json` as an unrecognized kind.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the review bot was skipped.

## Non-blocking notes

The review 6 notes still stand, all outside the rework:
- the empty-PR `open` behavior change;
- `first` is reused as a name;
- no `ModelOriginTest`.

## Coverage

- Read the full delta `4c855f3..5e4370c` (1 file, 7 lines).
- Read `test_stale_body_model.py:150-156` and `ENG-278-implementer-7.md`.
- Ran `mutation-items.sh check`.
- Did not rerun lint: the delta is JSON text only, and no linted file changed.
- No UI changed, so no inspection ran.
- No acceptance or model tests were run (gate rule).

## Verdict
verdict: APPROVE
tip: 5e4370c06a82bae7e5936c6cb84868dc72bf20c2

# ENG-252 acceptance-test 17

Tip 3b45cd9db0b0ed87f48111c37b590cfd27414b4a. Harness: `tests/acceptance` unittest on `ScratchCase`, run through `run.sh` in the task checkout (`commands.acceptanceSetup` empty, so no setup was needed).

## Tests written

None. The diff already adds `tests/acceptance/test_automerge.py`, which covers the criteria through the `automerge.py` and `merge.sh open` boundaries. I judged it complete and wrote no duplicate. No commit made; the branch is unchanged.

## Results

- `test_automerge.py`: 21 run, 21 pass.
- `test_merge*.py` (existing `merge.sh` component specs): 53 run, 53 pass.
- Skipped tests: none.
- The harness ran: I saw both runs report OK.

## Mutation checks

I added no test, row, or assertion, so there is nothing of mine to break. The implementer's spec was mutation-checked in acceptance-test 11 (11 breaks, each failing its own assertion). The edits since that tip are the implementer's.

## Criteria not expressible in this harness

The prose criteria (`manage.md` section content, citations, the guide row) are read by review, not tested.

## Failures

None.

## Verdict
verdict: PASS
tip: 3b45cd9db0b0ed87f48111c37b590cfd27414b4a

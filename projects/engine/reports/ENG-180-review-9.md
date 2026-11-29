# ENG-180 review 9 (delta, ff6a96d..5ab67c0)

Scope: Rework 1 Required fixes from ENG-180-review-6.md. The delta touches only bot/tests/test_sync.py.

## Required fixes check
- `settled()` added beside `answered`. It adds an item, reconciles, calls `board.set_answer(b, qa, "net", "terminal")` through `board.update`, reconciles, and returns the id. It replaces the setup at the three sites (the two tests and the subTest loop). The answer is still "net".
- `reused()` added. It runs `answered()`, adds the follow-up and reconciles, and returns `(qa, qb)`. It replaces the setup in all four tests (followup posted into thread, reply in reused thread, last followup closes once, restart). No assertion changed.
- The diff contains no assertion edits and nothing outside test_sync.py.

## Checks
- Mutation items: no test, row, or assertion was added or changed, so there are no new items. The earlier implementer records stand.
- Test run, `python3 -m unittest discover -s tests -p test_sync.py` from bot/: 34 tests, OK.
- I did not run the linter, though the new helpers match the style of `answered`.

## Blocking findings
None.

## Verdict
verdict: APPROVE
tip: 5ab67c096125cfa4c20f0b2ccc862d59c0d80422

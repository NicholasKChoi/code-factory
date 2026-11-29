# ENG-180 review 8 (delta, ff6a96d..5ab67c0)

Delta mode: I checked only the change since the tip I bounced. It touches `bot/tests/test_sync.py` and nothing else.

## Required fixes from review 6

- `settled()` was added beside `answered`. It adds an item and reconciles. It then sets the answer "net" with source "terminal" through `board.update`, reconciles, and returns the id. It replaces the repeated setup at three sites: the settled-thread announce test, the quiet-after-rebind test, and the `if settled:` branch of the subTest loop. The diff shows each replaced block as identical to the helper body. Landed.
- `reused()` was added beside `answered`. It runs `answered()`, adds `qb` with `followup=qa`, reconciles, and returns `(qa, qb)`. It replaces the repeated setup at four sites: the posted-into-thread test, the reply-answers-followup test, the last-in-chain test, and the restart test. Landed.
- No assertion changed. The diff has no `-`/`+` assertion lines outside the setup swaps. The test files were not otherwise touched, so no test was deleted or weakened.

## Findings

No blocking findings. The mutation and lint checks from review 6 are unaffected: no production code and no assertion changed.

## Coverage

I read the delta diff only. I ran no tests.

verdict: APPROVE
tip: 5ab67c096125cfa4c20f0b2ccc862d59c0d80422

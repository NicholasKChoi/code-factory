# ENG-230 review 3

Tip reviewed: 4a46b72c9ec9b66229a35fb436b41e4bfd6838a4 (full branch; one new file, tests/acceptance/test_load_budget.py).

## Blocking findings
None.

## Acceptance criteria
1. Real file passes: pass. manage.md is 175146 bytes; `python3 -m unittest test_load_budget` ran 4 tests, OK.
2. Helper tests: pass. Exactly at the limit returns None (:32). One byte over fails (:34-39). The bytes-not-characters test uses 8 "é": 8 characters, 16 bytes, limit 10 (:41-45). The helper reads bytes and uses `<=`; the implementer's `<` break fails :32 and the character-count break fails :45.
3. Appended byte fails the real-file test with file, size and limit named: pass. The message names path, size and limit, and the limit-minus-one break fails :49. The implementer's record shows it. I ran no mutation.
4. Pre-existing tests keep assertions: pass. The diff adds one file only.
5. No INVARIANTS regressions: pass. The test only reads commands/manage.md and makes no wording assertion.

Ticket type is Chore: no owner-visible behavior changes and no existing assertion changes. Scope matches; the constant comment states only the rule.

## Mutation record
`mutation-items.sh` at hash 2798257e4002cd9e equals the newest implementer report's hash (no acceptance-test report exists). Every item it prints has a row with a failing line in its own test. Claim rows exist for the "file, size, limit" claims (:37, :38, :39) and the "bytes not characters" claim (:45). Not blocking: no row covers "one byte over fails" against an implementation that accepts over-limit files. The name-claim assertion at :37 would raise TypeError on None, so it can fail.

## Linter
py_compile of the file passes. The shell lint parts do not apply, since the diff adds no shell.

## Bot
`REPO.md` has no `reviewBot` block, so the review-bot section was skipped.

## Conventions
Imports `PLUGIN_ROOT` from `fixture`, as tests/acceptance/test_fetch_wording.py:5 does. Uses a plain `unittest.TestCase`. The four tests differ in intent, with no copied blocks. No ticket ids appear in the file.

## Non-blocking notes
None.

## Coverage
Reviewed the full diff and ran the single test file. I ran no UI inspection (no UI) and no full acceptance suite.

## Verdict
verdict: APPROVE
tip: 4a46b72c9ec9b66229a35fb436b41e4bfd6838a4

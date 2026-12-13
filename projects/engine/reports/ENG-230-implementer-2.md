# ENG-230 implementer report

- Ticket ENG-230, branch eng-230-load-budget-ratchet, tip 4a46b72c9ec9b66229a35fb436b41e4bfd6838a4
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-230-load-budget-ratchet

## Files touched
- tests/acceptance/test_load_budget.py: new. `budget_failure(path, limit)` helper (bytes, `<=` passes), `MANAGE_LIMIT = 175146`, four tests.

## Tests
- Single-file: `python3 -m unittest test_load_budget -v` (in tests/acceptance): 4 pass. py_compile (lint's relevant part) ok. `bot/tests` unit: 155 ok (61 skipped, discord.py absent). The full acceptance suite was not run (acceptance-test's job; my attempt timed out and was killed). The shell lint (shellcheck, migration-check) was not run; the change adds no shell.
- Invariants encoded: file exactly at the limit passes; one byte over fails with the file, size and limit named; size is bytes not characters; the real manage.md (175146 bytes) is within the limit.
- Pre-existing tests edited: none.
- Doc claims: the comment "Lower whenever the file shrinks; never raise it." (test_load_budget.py:7) states the rule only. The failure message says growth must lower the file and a split lowers the constant (budget_failure).
- Pinned outputs: none.
- Not a Bug ticket.

## Mutation checks
`mutation-items.sh` line: `at 4a46b72c9ec9b66229a35fb436b41e4bfd6838a4 2798257e4002cd9e` (same hash at final tip). Run in scratch `mutate-eng-230` (no provisioning needed; stdlib only). tree-record of the task checkout before and after: empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times (match).

| Item | Break | Failing line |
|------|-------|--------------|
| test_load_budget.py:31 (test, exactly at limit passes) and :32 | `size <= limit` to `size < limit` (the `>=` alternative) | test_load_budget.py:32 (also fails :49) |
| :34 (test) claims: file named / size / limit | file is not named in the message | :37 |
| :38 assertion | size shown as size+1 | :38 |
| :39 assertion | limit shown as limit+1 | :39 |
| :41 (test, bytes not characters) and :43, :44 | read as decoded text (`open(..., encoding="utf-8")`, len of str) | :45 |
| :43 | test text changed to `"é" * 12` (char count over limit) | :43 |
| :44 | test text changed to `"é" * 4` (byte count at or under limit) | :44 |
| :47 (test) and :49 | MANAGE_LIMIT 175145 (a byte appended to manage.md is the same condition) | :49 |
| :45 | covered by the character-count break above | :45 |

## Codegen/build/lint
Codegen and build are not set. Lint: py_compile ok; the rest of lint was not run (see above).

## Invariant check
Upheld: the test only reads commands/manage.md and asserts nothing about its wording.

## Unverified assumptions added
None.

## Defects fixed / Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 4a46b72c9ec9b66229a35fb436b41e4bfd6838a4

# ENG-180 spec-gate report (4)

`ticket-lint.py` reported no errors or warnings. Code read at `origin/main`: `bot/sync.py` (`reconcile`, `settle`, `handle`, state fields), `bot/board.py` (`FIELD_ORDER`), `commands/manage.md`, `docs/guide.md`, `templates/QUESTIONS.md`, `templates/REPO.md`, `migrations/`, and the `stateVersion` tests.

## Prior gaps (reports/ENG-180-spec-gate-2.md)

- Migration number collision with ENG-181: closed. Scope now takes the next number above the highest at the implementer's base, `stateVersion` equal to it, re-check at rebase, and the pinning test is changed to hold later migrations. No literal `013` remains. ENG-181 stays independent in the graph.
- Delete-before-add race: closed. Scope and `commands/manage.md` say add first, then delete. Criterion 2 covers both orders and delete-reconcile-add.
- Settled, restart mapping, two follow-ups, and an already-taken thread: closed. Scope states one ownership rule resolved from the board before posting. Criteria 8, 9 and 10 each have a test that fails if the rule breaks.
- Withdrawn branch on the reuse path and order of operations: closed. Scope states both, and criterion 11 tests the withdrawn case.
- `commands/manage.md` line 607 missing from Scope: closed. It is listed and covered by the prose criterion.

## Notes

- Grep of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/` and `bot/*.py` for the close rule finds only manage.md:607, guide.md:436, and the `bot/sync.py` docstring. All three are in Scope.
- Only `tests/acceptance/test_pass_driver_migration.py` pins `stateVersion: 12` (line 124) and the pending list. `test_task_clones_migration.py` checks `stateVersion` against the highest migration number and is unaffected.
- Criterion 5 ("Deleting Qb closes the thread once") holds when the followed item is gone. If Qa is still on the board with the same `thread` field, the thread correctly stays open under the ownership rule. The test should delete Qa first.
- Item 3 (open questions), item 4 (invariants), items 5 to 12 and 14 to 17 all pass: the unverified assumptions are listed, the high-risk hotspots (ownership, ordering, withdrawn close, restart) each have a failing test, and the rule exception is edited at every statement.

## Verdict
verdict: READY

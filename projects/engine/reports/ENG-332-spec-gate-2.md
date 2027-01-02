# ENG-332 spec-gate report 2

The lint script printed nothing, so it found no errors or warnings.

## Checks

- **Grounded scope.** I read these at `origin/main`, and each exists as the ticket describes it:
  - `bot/board.py` has `FIELD_ORDER`, `check_fields` and the module docstring's field notes. `FIELD_ORDER` ends `backlog, criterion, thread, answered`.
  - `check_fields` raises `ValueError` for `followup` and `criterion`, as the ticket says.
  - `board.digest` returns 12 hex characters.
  - `templates/QUESTIONS.md` has `backlog:`, `criterion:` and `thread:` lines in the item-shape block.
  - `migrations/024-board-answer-fields.py` matches the model the ticket describes, and the highest migration is 024.
  - `templates/REPO.md` has `stateVersion: 24`.
- **Migration number.** The ticket leaves the number to implementation time, which follows LESSONS. The design says 026, and the ticket's "025 today, never a number already taken" is consistent with it. Its migration test asserts "at least", as LESSONS requires.
- **Contracts.** The field forms, the tag and priority sets, `DIGEST_MAX = 6`, the `auto` forms and the field order all match design/M8.md C6. Dependencies: none. ENG-331 and ENG-335 depend on this ticket, not the other way round.
- **Tests that depend on the change.** `FIELD_ORDER` and the item-shape block are not pinned by any test in `bot/tests` or `tests/acceptance`. Tests that copy `templates/QUESTIONS.md` as a board (`test_board.py`, `test_sync.py`, `test_discord.py`) only parse it, and the ticket's criteria cover that.
- **Docs made untrue.** I found no other list of board fields in `commands/`, `agents/`, `references/`, `docs/` or `README`. `commands/init.md` has no field list, although design M8.6 mentions one. The ticket's claim that no prompt file changes holds.
- **Risk.** Standard is right. The contract is new and the design gives it with exact names. The change touches no `criticalPaths` entry, since `bot/sync.py` is untouched. The listed invariants are respected: the migration ships with a `stateVersion` bump, and the change only adds validation and no answer path.
- **Size.** About 180 lines, under the limit.
- **Diagrams and On merge.** A single-component change needs no diagram, and `On merge: none` is correct.
- **Unverified assumptions.** None are needed, because there is no external service.
- **Criteria.** Each is observable by a test, the lint command or the unit command. None pins a stale list or number. The entry-cap criterion states an off-by-one case the test must catch.

## Notes

- The design says `stateVersion` "ends at 26". The ticket bumps it to its own migration number, which is right given the merge-order rule.
- The implementer should reuse migration 024's helpers rather than copy them. The lines to insert must equal the template's, as criterion 7 states.

## Verdict
verdict: READY

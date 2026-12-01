# ENG-209 spec gate (3)

Ticket-lint: no errors. One warning, sibling-overlap with ENG-208 on `bot/board.py`. Judged fine: ENG-208 lists "changing `bot/board.py`" as out of scope and touches only `migrations/015` and `016`, so the two can run in parallel.

Checked against `origin/main`: `board.delete`, the `delete` branch of `main`, `is_open`, `update`, `handoff` and `handoff_decision` in `scripts/retro-gather.sh`, the `manage.md` retro handoff paragraph, the `guide.md` NEXT row, and the existing `HandoffTest` and `test_board.py` delete cases. The scope is grounded and the quoted text matches the code. The existing tests use unanswered items and plain delete, so they are unaffected.

## Notes

- Scope does not say which reason wins for an item that is both answered and not clear (for example no `retro` field). The board is unchanged either way, and `keep` is the only possible line. Say so in a sentence if the implementer should not guess.
- `docs/guide.md` has no other stale statement. The `board.py` row ("reads and edits") does not name the delete condition.

## Spec gaps

- Acceptance criteria 2 - "a test records an answer on the item and then runs the guarded delete, and the item survives. A mutation that checks the answer before taking the lock ... fails it." A sequential test cannot fail under that mutation, since the answer is already on disk before either ordering reads it. The criterion's own mutation can never fail, and the lock-ordering decision on the `No owner answer is lost` path (a high-risk hotspot) has no test that fails when it breaks. Fix: require a test that holds the lock (`board.locked(path)` in the test process), starts the guarded CLI delete so it blocks on the lock, writes the answer to the board file while the lock is held, releases it, and asserts the item survives with a refusal exit and an unchanged answer. A check-before-lock mutation then deletes the item and fails the test.
- Acceptance criteria 4 - "the test makes the answer land between the read and the delete, e.g. through the `board.py` the script calls" leaves the mechanism open, and the test must fail "when `handoff` relies only on its first read". The existing `HandoffTest` copies `board.py` into `plugin/bot`, so a stand-in `board.py` there is possible. Fix: name the rule. The test replaces the copied `plugin/bot/board.py` with a wrapper that records an answer on the item and then runs the real `delete` with the script's arguments. Without the flag the wrapper's delete deletes it, so the test fails at the base and under a "first read only" mutation.

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=0

# ENG-209 spec gate (5)

Ticket-lint: no errors. One warning, sibling-overlap with ENG-208 on `bot/board.py`. Judged fine: ENG-208 lists changing `bot/board.py` as out of scope and touches only migrations, so the two run in parallel.

Checked against `origin/main`: `board.delete`, the `delete` branch of `main`, `locked`, `update`, `handoff` and `handoff_decision` in `scripts/retro-gather.sh`, `HandoffTest.setUp` (copies `board.py` into `plugin/bot`), the `manage.md` retro handoff paragraph, the `guide.md` NEXT row, and `templates/QUESTIONS.md` (its text stays true).

The two gaps from gate 3 are closed:
- The lock-ordering test is now specified. The test holds `board.locked`, confirms the child is blocked on the lock, writes the answer under the lock, then releases it. A check-before-lock mutation deletes the item and fails it.
- The answer-arrives-late mechanism is a wrapper over the scratch plugin's `board.py` copy. The answered-and-not-clear precedence is stated, and criteria 2, 4, and 5 are testable.

Other items hold:
- Risk `high` is justified. The lock-ordering decision, the answered-wins precedence, and the late-answer keep each have a test that fails when that logic breaks.
- Unverified assumptions `none` is fine, since `/proc/locks` and flock are local.
- There are no rule exceptions.
- Docs: the `manage.md` paragraph, the `guide.md` row, and the two headers are all in Scope. No other stale statement turned up in `agents/`, `pipelines/`, `references/`, or `templates/`.

## Notes

- Scope leaves the refusal exit code to the implementer. The `retro-gather.sh` handoff code and the `board.py` header must name the same value. The ticket already requires both headers to describe it.
- `/proc/locks` is Linux-only. That is acceptable here, because the factory environment is Linux.

## Verdict
verdict: READY

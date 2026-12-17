# ENG-240 spec-gate report 2

Lint: `ticket-lint.py` exit 0, no errors or warnings. Base `origin/main`.

## Notes

- `commands/manage.md` is 175132 bytes and `MANAGE_LIMIT` is 175132, so it sits exactly at the cap. The ticket already depends on ENG-238 and says to edit only after it lands. That is right.
- Reviewed and fine: `scripts/mutation-items.sh` has a two-argument usage guard. `agents/implementer.md`, `agents/review.md` and `docs/guide.md` carry the prose the ticket names. `scripts/allow.sh` already allows `mutation-items.sh *`. `tests/acceptance/test_mutation_items.py` has `test_usage_errors`.
- No other file (`agents/tech-lead.md`, `agents/acceptance-test.md`, `README.md`, `pipelines/`) mentions `mutation-items.sh`.

## Spec gaps

- Scope (row definition) - "a row is a table line of its own that carries the item's `file:line` token" is ambiguous in three ways. (a) A claim row also carries the item's `file:line`, and Scope says claim rows are not checked. As written, an item with only a claim row, and no item row, counts as having a row. (b) Break and failing-line cells hold other `file:line` tokens, so row X could "carry" item Y's token. (c) A token such as `a.py:1` is a prefix of `a.py:12`. An implementer must guess how the script tells an item row from a claim row, and which cell holds the token. Fix: define an item row as a table line whose first cell is exactly the item's `file:line` (token boundary, not a substring) and which is not marked as a claim row. State the claim-row marker the script recognizes, and have `agents/implementer.md` name that same marker. Say the empty, `none` or `gap` last-cell check applies to item rows only. Add criteria for these cases: an item with only a claim row is reported missing; `a.py:1` and `a.py:12` do not satisfy each other; another item's token in the break cell does not make a row.
- Type (item 13) - Type is `Chore`, but Scope adds a new script mode with new output, makes the manager continue the implementer on a nonzero exit, and makes review's `check` output lines blocking `test` findings. That is new behavior on a standalone ticket (Milestone `none`), not a no-behavior-change Chore. Decide whether it stays a `Chore` or becomes a `Feature` planned in a milestone, as the standalone-ticket rule requires for new behavior. [owner]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=1 mechanical=0

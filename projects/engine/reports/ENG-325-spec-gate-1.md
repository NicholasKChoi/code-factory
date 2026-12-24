# ENG-325 spec-gate report 1

Checked at origin/main (fetched). ticket-lint: 0 errors, 1 warning (criterion 6, the `MONTHS` comment). I judge that warning acceptable: it is a code comment, and the criterion is a wording search over a comment, which the rules allow.

## Notes

- Items 1, 3 to 5, 7 to 12 and 14 to 17 pass.
  - `parse_reset`, `_RESET_FORMS`, `MONTHS` and `limit_reset` exist in `scripts/drive-loop.py`.
  - `reset_rows` and `LimitResetTest.test_reset_text_waits` exist in `tests/acceptance/test_drive_loop_port.py`.
  - No docs outside the code comment name these forms (`docs/guide.md:361` mentions the usage limit only in passing).
  - No other test calls `parse_reset`.
  - The test runs with `TZ=UTC`, so the zone-ignored check in criterion 2 can fail.
- Depends on lists ENG-310, 317, 320 and 324. None of them touches `drive-loop.py`, and the ticket does not say why it waits for them. Drop the dependencies if they are not needed. They only delay the ticket.
- I ran GNU `date -d` here on candidate forms to ground the gap below: `3pm CET`, `3pm Z`, `3pm A`, `3pm HST` and `3pm AKST` all parse. `3pm XYZ` and `13/21 3pm` are invalid.

## Spec gaps

- Scope 1, zone names - "the ones `date -d` reads (UTC/GMT and the US abbreviations)" is an open set. `date -d` also reads `Z`, single military letters, `CET`, `HST` and `AKST`, and the ticket does not say which are in. Criterion 3 requires that an unknown zone word waits the hour fallback, and the parity test compares against the shell loop's result. An implementer cannot tell whether `CET` or `Z` must parse, so they guess the set. Fix: Scope fixes the exact set of zone words read and its boundary. For example, UTC, GMT, and EST/EDT/CST/CDT/MST/MDT/PST/PDT as the full set, with every other word, `CET` and `Z` included, left unparseable. Criterion 3 then adds a boundary row for one excluded word. If the set must equal everything `date -d` reads, say so and name the rows that prove it. This needs the owner or ticket author to pick the set. A set that is smaller than `date -d`'s would break the parity-with-shell claim in Context.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

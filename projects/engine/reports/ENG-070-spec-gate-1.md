# ENG-070 spec gate 1

Verdict: READY

## Checks
- Grounded: `$FACTORY_DIR/LESSONS.md` exists with the header format the ticket names (rule, Why, Paths, Retire when). It holds one entry now. The retro text (retro-2026-11-16.md, pattern 6, lines 219-228) exists and matches the ticket's four fields. The five evidence tickets (ENG-030, 032, 042, 049, 054) all exist and are integrated.
- Criteria are observable (entry present and appended last, fields present, earlier entries byte-identical). No search-over-code, stale-count, or test-dependency issues. There is no code, so no tests are affected.
- No open questions. Invariants none: correct, since no code path is touched. No contracts, dependencies, or diagrams apply. On merge `none` is valid. Risk low is correct. The docs and input-validation checks do not apply. Unverified assumptions `none` is correct. No overlapping open ticket: ENG-069 appends a different entry, and append-only makes the two order-independent.

## Notes (non-blocking)
- ENG-069 and ENG-070 both append to the same file. If they are applied at the same time, the byte-identical criterion is judged against the file as it stood just before this edit, not as it stood when the ticket was written.
- Ticket ids inside LESSONS.md Why lines are fine; the existing entry does the same, and it is a state file, not shipped code.

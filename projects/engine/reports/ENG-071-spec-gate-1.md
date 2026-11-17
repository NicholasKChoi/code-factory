# ENG-071 spec gate 1

Verdict: READY

Checked against `$FACTORY_DIR/LESSONS.md` (one entry today, header comment defines the format), retro-2026-11-16.md pattern 7 (its "Proposal (repo)" block matches the ticket's rule, Why, Paths and Retire when text), and TASK-GRAPH rows ENG-069 to ENG-071.

- Grounded scope: LESSONS.md exists with the header format the ticket names. The proposal text exists in the retro. `tests/acceptance/` is the repo's acceptance directory.
- Criteria are observable by reading the file and diffing the earlier entries; "pre-existing entries byte-identical" is checkable with a diff.
- No open questions, no invariants touched, no contracts, no code, no docs made stale. On merge `none` is valid. Risk low fits a one-entry docs edit. No throwaway overlap: ENG-069 and ENG-070 append different entries.
- Unverified assumptions `none` is right: no external service is called.

Notes (non-blocking):
- If ENG-069 or ENG-070 land first, "pre-existing" in criterion 3 means entries present when ENG-071 is applied. The Scope already says to append after any of them.
- The Why and Retire when lines are copied from the retro, which is an acceptable source (BACKLOG item tied to the retro).

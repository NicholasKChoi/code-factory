# ENG-069 spec gate 1

Verdict: READY

Checked against: LESSONS.md as it stands (one entry, header format rule / Why / Paths / Retire when), retro-2026-11-16.md pattern 3 "Proposal (repo)", TASK-GRAPH rows for ENG-069 to 071.

- The content the ticket names (rule, Why evidence, Paths globs, Retire when) matches the retro proposal text exactly, so the implementer has a verbatim source.
- Each criterion is observable by reading LESSONS.md. The byte-identical check on existing entries is a rule, not a stale count.
- Risk low, Docs, no code, no invariants touched, On merge none, Unverified assumptions none: all consistent.
- No open questions. No throwaway overlap; ENG-070 and ENG-071 append other entries to the same file, and Scope already says to leave them untouched.

Notes (non-blocking):
- The siblings ENG-070 and ENG-071 also append to LESSONS.md. Applied one after another, none conflicts. Order between them does not matter.
- The existing entry and the retro text both say "tests/acceptance/test_allow_coverage.py lands"; that file does not exist yet, and BACKLOG has it only as a proposed chore. The Retire when stays valid until that lands.

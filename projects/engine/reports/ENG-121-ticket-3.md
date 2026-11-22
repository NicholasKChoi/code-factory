# ENG-121 ticket (report 3, re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-121-ticket-lint-invariants-must-list-every-match.md

## Summary

ENG-121, "ticket-lint requires the Invariants field to list every entry whose Paths match Scope" (Chore, scripts, standard risk, about 30 LOC, no dependencies, Source GitHub issue #175). Re-spec 1 folds in the single blocking gap from spec-gate report 2. The `Invariants` field now also lists "State upgrades are never skipped" (`templates/**` via `templates/ticket.md`) and "No owner answer is lost" (`bot/**` via `bot/tests/test_ticket_lint.py`), each with its read-only reason: confirm only, no edit expected, no migration or bot code touched. Scope item 1 now says substring title matching is intended, including the prefix-title edge from the spec-gate notes. There are two new `(respec 1)` criteria. The first is a mixed case: Scope matches two entries, the field names one of them in a different case, and only the other is reported. The second is that this ticket lints clean against INVARIANTS.md under the new rule. `## Re-spec 1 - 2026-11-21` is appended. No branch work exists.

Cause of the bounce: the Invariants field was written without re-matching every backticked Scope path against INVARIANTS.md `Paths:`. The two read-only paths were missed.

## Checks

- I matched every backticked Scope path by hand against INVARIANTS.md. `scripts/**`, `agents/**`, `templates/**` and `bot/**` are all now covered by the field. `tests/acceptance/**` and `CHANGELOG.md` match no entry.
- ticket-lint (`--graph`, `--spec <code repo> origin/main`): exit 0, no output.
- Low-risk self-check: n/a (standard; spec-gate runs).

Diagrams: none. It is a single script change outside any control loop, and the ticket has the "no diagram required" line.
Open questions: none.
Overlap with other tickets: none found (spec-gate report 2 also found none).

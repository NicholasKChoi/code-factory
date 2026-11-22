# ENG-121 spec-gate (report 2)

**Verdict: NEEDS_SPEC**

`ticket-lint.py --graph --spec` on the ticket at origin/main: exit 0, no output.

## Gaps

1. **Invariants (check 4)**: the `Invariants` field omits two entries whose `Paths:` match files Scope names.
   - `templates/ticket.md` (Scope item 3) matches "State upgrades are never skipped" (`templates/**`).
   - `bot/tests/test_ticket_lint.py` (Scope item 4) matches "No owner answer is lost" (`bot/**`).
   - The ticket would fail the very rule it adds. An implementer would guess whether these are adjacent.
   - Proposed fix: either list both entries in the field with a short reason (read-only confirm, no edit expected), or reword the Scope lines so they name no backticked path. For example, say "the ticket template and the bot's ticket-lint test" without backticks. Listing is the safer choice and matches what the new lint would require.

## Checked and fine

- Grounded scope: `scripts/ticket-lint.py` (`lint`, `read_invariants`, `scope_paths`, `find_invariants`), `agents/ticket.md` line 231 ("`Invariants: none` against INVARIANTS.md"), the module docstring sentence, and `tests/acceptance/test_ticket_lint_invariants.py` all exist and match the description. The current check is gated on `== "none" and not template`, as the ticket says.
- Criteria are behavior-based, with no stale numbers or searches over code. The existing `:8: invariants` assertion is an existing test and stays valid.
- Existing tests: every case in `test_ticket_lint_invariants.py` that lints with a non-`none` field lists an entry that matches its Scope, so the "keep assertions" rule holds. No other doc states the old rule (grep found only `agents/ticket.md:231`, the docstring and the CHANGELOG history).
- Docs, On merge (`none`), Risk (standard; the script is not in `criticalPaths`), Unverified assumptions (none, pure local logic), size (about 30 LOC) and Open questions (none) are fine. Diagrams are correctly waived.
- No overlap with other tickets found.

## Notes

- Add one case where the field lists an entry in a different case and Scope matches two entries, so the "report all" and "case-insensitive" criteria are not satisfied by the same trivial path.
- The title substring match means a title that is a prefix of another entry's title would be satisfied by the longer one. This is fine under the current INVARIANTS.md. The ticket could say substring matching is intended.

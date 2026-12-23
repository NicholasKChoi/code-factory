# ENG-320 spec gate (report 6)

Ticket: `tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md`. Risk high. Read at `origin/main`. ENG-284 is `spec_ready` with no branch, so `scripts/rebase.py` is read as the new file, from `rebase.sh` at main and ENG-284's ticket.

Lint: `ticket-lint.py --graph --spec` exit 0, no errors or warnings.

## Checked and fine

- The one gap of report 4 (the header-equality test) is closed: Scope has a Header-equality test line with its rule, and criterion 9 (respec 2) holds it, including the still-fails case.
- Grounding: `reconcile.py` step 0.5 `in_review` selection, `rebase.sh` fork-form check (`[[ $row_status == in_review ]]`, pr-cell skip), `declines.latest(project, pr)`, and the three named tests all exist as the ticket describes.
- Rule exceptions (item 17): statements of the `in_review`-only rule are `agents/rebase.md:32-33`, `references/manage/merge.md:42-43`, and the `rebase.sh` header (lines 44, 81, 82) and `reconcile.py` header. All are in Scope (the `rebase.py` header covers the line 82 "awaiting_merge row included" text under "refusal text"). No other statement in `agents/`, `commands/`, `references/`, `docs/` found.
- Untested hotspots: the force-push gate (decline check, `resolved:` clearing, unreadable decline file, non-numeric pr cell) and the selection each have a test criterion that fails when the logic breaks, with named mutations.
- Risk high is right (force push on a PR; refusal decision change).

## Notes

- `rebase.py` importing `declines` is fine; ENG-284's subprocess-only rule concerns scripts.
- A human who starts reviewing after a `merge-failed` line is rebased anyway; the ticket accepts this by rule.

## Verdict
verdict: READY

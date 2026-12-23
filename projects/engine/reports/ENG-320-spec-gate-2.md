# ENG-320 spec gate (report 2)

Ticket: `tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md`. Risk high. Read at `origin/main`. ENG-284 has no branch yet, so `scripts/rebase.py` is read as the new file the ticket says it is, from `rebase.sh` at main.

Lint: `ticket-lint.py` printed no errors or warnings.

## Checked and fine

- Grounded scope: `reconcile.py` step 0.5 and `declines.latest` exist. `rebase.sh` fork-form check exists (`[[ $row_status == in_review ]]`). The tests named (`test_selection`, the two `test_rebase.py` tests) exist at main.
- Cause text matches the code. `declines.latest` returns class `merge-failed` and is cleared by `resolved: ... (merged|closed)`, as the ticket says.
- Hotspots (decline check gating the force push, selection) each have a criterion with a test and a mutation.
- Invariants: the touched paths are covered by the entries listed. Risk high fits a force-push gate.
- Open questions: none. On merge `none` is right. Size is well under 400.

## Notes

- `rebase.py` will import `declines`. ENG-284 says other scripts are called only as subprocesses. `declines` is a library module (like `state`), so this is fine, but the implementer could ask.
- `declines.latest` raises `OSError` on an unreadable run log. In `reconcile.py` the logs are already read first (`read_logs`, exit 2), so this is a narrow race. A unit case there is optional.
- Edge: a human may have started reviewing a PR after its `merge-failed` line. The ticket accepts this by rule.

## Spec gaps

- Scope Tests / criterion 6 - the model change does not say how the new accepting transition coexists with the `sh` impl. The model test runs transitions against both the `sh` impl (the base `rebase.sh` via `old_scripts`) and the `py` impl, and `sh` still refuses an `awaiting_merge` row with a `merge-failed` decline. An implementer would guess and the model test would fail on `sh`. Fix: state that the transition for an `awaiting_merge` row with a latest `merge-failed` decline (accept, and the pushed path) carries `impls: ["py"]` in `rebase.json`, that the no-decline refusal rows stay on both impls, and that totality still holds with the new input. [mechanical]
- Acceptance criterion 4 - the fork-form refusal cases omit the case Scope's rule names: a `merge-failed` decline cleared by a later `resolved: PR #<n> ... (merged)` or `(closed)` line must stay refused. Only reconcile's criterion 1 covers it. Fix: add the cleared-by-`resolved:` case to criterion 4's list, so a test covers it in the fork form. [mechanical]
- Scope Docs / criterion 7 - `references/manage/merge.md` (Accepted cost, "an `awaiting_merge` PR that stays `DIRTY`" as a retryable decline that never clears) describes the state this ticket resolves, and the doc search looked only for the `in_review`-only rule. Fix: add `references/manage/merge.md` to Scope's docs. It must name an `awaiting_merge` PR that stays `DIRTY` only where the rebase cannot clear it (conflict handed to the rebase agent, or the `behind:` dedupe blocking it), or drop the example. Name it in criterion 7's scope. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=3

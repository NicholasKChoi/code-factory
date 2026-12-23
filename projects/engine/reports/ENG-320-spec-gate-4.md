# ENG-320 spec gate (report 4)

Ticket: `tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md`. Risk high. Read at `origin/main`. ENG-284 is `spec_ready` with no branch, so `scripts/rebase.py` is read as the new file, from `rebase.sh` at main and ENG-284's ticket.

Lint: `ticket-lint.py --graph --spec` exit 0, no errors or warnings.

## Checked and fine

- The three gaps of report 2 are closed: the `impls: ["py"]` marking of the new model transition, the cleared-by-`resolved:` fork-form case (criterion 4), and `references/manage/merge.md` Accepted cost in Scope and criterion 7.
- Grounding: `reconcile.py` step 0.5 selection (`status == "in_review"` at the `behind` line), `rebase.sh` fork-form check (`[[ $row_status == in_review ]]`), `declines.latest` (merge-failed class, cleared by `resolved: PR #n ... (merged|closed)`), and the named tests (`BehindTest.test_selection`, the two `test_rebase.py` tests) all exist and match the ticket's description.
- Selection happens only in the batched read, which includes every tracked PR and `mergeStateStatus`, so an `awaiting_merge` row's PR is visible to the new case. No scope change needed.
- Stale-doc search: `agents/rebase.md:32-33` (the "above all" statement), `references/manage/merge.md:42-43`, and the `rebase.sh` and `reconcile.py` headers are the statements of the rule. `commands/manage.md:411`, `commands/init.md:184`, `commands/upgrade.md:52` and `docs/guide.md` do not state it. The ticket's list is complete.
- Risk high is right. The force-push gate and the selection each have a criterion with a test that fails when the decline check is dropped or the `resolved:` line is ignored.

## Spec gaps

- Scope Tests / criterion 8 - ENG-284's criterion "the module docstring of `rebase.py` equals the base header of `rebase.sh` with only the script name changed" (a test comparing against `old_scripts`) will fail once this ticket edits the `rebase.py` header (Scope requires updating the fork-form and refusal text). The ticket's Scope names the tests it changes but not this one, and criterion 8 says pre-existing tests keep their expected values, so an implementer must guess between leaving the test red, deleting it, or editing its expected text. Fix: name that header-equality test in Scope and state the rule it follows after this change (for example, it compares only the text outside the fork-form and refusal statements this ticket rewrites, or it is dropped because the header is now the source), and add it to the rows criterion 8 excepts.

## Notes

- `rebase.py` importing `declines` (a library module) is fine; ENG-284's subprocess-only rule is about scripts.
- `declines.latest` raises `OSError` on an unreadable run log; criterion 4 already requires a refusal for it.
- A human who starts reviewing after a `merge-failed` line is rebased anyway; the ticket accepts this by rule.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

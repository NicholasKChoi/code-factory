# ENG-116 spec-gate report 2

**Verdict: NEEDS_SPEC**

ticket-lint --graph --spec at origin/main: no errors, no warnings (exit 0).

## Gaps

1. Invariants - the field lists only "State upgrades are never skipped". Scope edits `agents/ticket.md`, which matches `Paths: agents/**, commands/**, pipelines/**, references/**` of "Rules agree across agents". Lint does not catch it because the field is not `none`. - An implementer would not know the rule applies, and would leave the `Docs:` rule stated only in `agents/ticket.md` and the template. - Fix: add "Rules agree across agents" to Invariants. Say which other agents and pipelines state what a Bug ticket carries (the debug RCA path in `agents/ticket.md`, `pipelines/standalone.md`, `pipelines/debug.md`), and either update them or state that none says it.

2. Scope, agent prose, RCA path - `agents/ticket.md` has a second Bug path: when Source is a confirmed RCA, "the root cause is done" and Context gets `### Cause (from the RCA)`. Scope says to change only "Explore and Write for a bug". It does not say whether the RCA path must also find and record the docs, nor where the `Docs:` line goes when Context ends in that subheading. - The implementer would guess. A `Docs:` line inside the `### Cause` subsection is still found by lint, but reads wrongly. - Fix: state that the RCA path also records `Docs:` (the docs search is separate from the root-causing), and that the line comes after the Cause subsection as the last line of Context.

3. Scope, report heading - "a proposed docs item ... in the report under a heading the manager can file from". No heading is named, and no manager, pipeline, or command file is in Scope to consume it. - The implementer invents a heading nobody reads, so the "docs item filed" never exists. - Fix: either name the exact heading and add the manager-side step (`pipelines/standalone.md` or `commands/manage.md`) to Scope, with the Invariants entry above, or drop the manager-filing half. In the dropped case, `Docs: none` names a docs item the ticket agent itself writes as a `BACKLOG.md` item title it proposes, and the report just lists it.

4. Testable criteria - criterion 2 and the lint rule say a `Docs: none` "with nothing after it naming the filed docs item" warns. "Naming" cannot be tested. - Fix: state the rule as "`Docs: none` with no non-empty text after `none` warns". The docs item is free text, a BACKLOG title or a Docs ticket id, and the lint does not verify it exists.

## Notes

- Backticked tokens on the `Docs:` line that are headings or contain spaces are skipped by `missing_at` and the existing token filter. `missing_at` ignores extension-less tokens, so a docs item title in backticks cannot false-error. Say in the rule that only the existing path-token filter applies.
- Existing lint fixtures (`tests/acceptance/test_ticket_lint_invariants.py` `TICKET`, `test_ticket_lint_spec.py`) use `Type: Chore`, so the new Bug warning cannot break their exact-output assertions. `bot/tests/test_ticket_lint.py` lines ~61 lint Bug tickets only for the type check. Confirm it does not assert empty output.
- Template Context says "1-3 sentences". Add that the `Docs:` line is not counted.
- Risk `standard`: `scripts/ticket-lint.py` is not in criticalPaths. OK.
- The names in Scope exist at origin/main (`templates/ticket.md`, `agents/ticket.md` Explore first and Write, `scripts/ticket-lint.py` `missing_at` and `spec_checks`, `tests/acceptance/test_ticket_lint_spec.py`). Searches of `docs/guide.md`, `README.md`, and `agents/spec-gate.md` found no description of Bug ticket contents that the change makes untrue.

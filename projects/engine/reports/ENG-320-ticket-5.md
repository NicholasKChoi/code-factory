# ENG-320 ticket (report 5, re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md`

## Summary

ENG-320 is a Bug in the scripts component, risk high, standalone. It makes the `behind` rebase path, in both `reconcile.py` selection and the fork form of `rebase.py`, accept an `awaiting_merge` row when its PR's latest decline is `merge-failed`. It is about 45 business-logic LOC. Its dependencies are unchanged: ENG-284, ENG-295, ENG-304, ENG-308, ENG-309, ENG-310 and ENG-317.

This re-spec closes the one gap in spec-gate report 4:
- **The gap:** ENG-284 adds a test asserting that the `rebase.py` docstring equals the `old_scripts` `rebase.sh` header, with only the script name changed. That test breaks once this ticket rewrites the header's fork-form and refusal statements.
- **New Scope line:** it names that test and gives the rule it follows. It keeps comparing against the `old_scripts` header, with the same name substitution, and leaves out only the fork-form graph-check and refusal statements this ticket rewrites. Any other difference still fails the test. How the left-out text is marked is up to the implementer.
- **New criterion (respec 2):** the test passes with the rewritten statements and still fails on a difference anywhere else.
- **Criterion 8 (respec 2):** this test is now one of its exceptions.
- **Pattern search:** I looked for other header-equality tests in the dependency tickets and in `tests/` at origin/main and found none. That includes `reconcile.py`, whose header this ticket also edits.

Diagrams: the existing component flowchart, unchanged.

Open questions: none.

Overlap: none new. ENG-284 is still a dependency, and its `rebase.py` is described as its end state.

Lint: `ticket-lint.py --graph --spec` first flagged that `rebase.py` is not at origin/main on the new Scope line. I reworded the line to say it is the new file ENG-284 adds. The lint now exits 0 with no errors or warnings.

The lint fix was a wording change only: the line now marks `rebase.py` as the new file ENG-284 adds. The risk-tier self-check (items 1-15, 17) does not apply, because the ticket is high and spec-gate runs it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md
risk: high
questions: 0

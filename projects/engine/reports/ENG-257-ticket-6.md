# ENG-257 re-spec 3 (ticket report 6)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md

The gap was one item: the ticket added `--skip-rebase-above <pr>` while `design/M6.md` did not have it. The designer has since added it. I read the design's `scripts/reconcile.py` usage, caller rows, after-merge sentence, and failure rows. The ticket's Scope already matched the usage, the line semantics, and the Auto-merge caller rule.

Changes:
- I deleted the designer Open question. The section now reads `None.`
- I added the design's remaining rows to Scope, Arguments. A PR the flag names that is not merged in this call has no effect and exits 0. A non-numeric or non-positive value, or a repeated option, is exit 2 with nothing written and empty stdout.
- I updated criterion 2 (retagged `respec 3`) with the no-effect case.
- I updated criterion 14 (retagged `respec 3`) so a repeated `--skip-rebase-above` option is also exit 2.
- I appended `## Re-spec 3 - 2026-12-20`.

I made no other change. Type, Risk (high), dependencies, and LOC (430) are unchanged. No diagram changes. No sibling overlap beyond what spec-gate already accepted.

Lint (`ticket-lint.py --graph --spec`): no errors. Two non-overlap warnings stand, both accepted by spec-gate report 5. The LOC estimate states why it is one unit. The criterion 15 `review-only` warning is for `manage.md` prose, and the hotspots it names are covered by tests in criteria 1 to 14. The sibling-overlap warnings are unchanged (spec-gate report 5 lists them).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md
risk: high
questions: 0

# ENG-194 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-194-lint-sibling-overlap-warning.md

Folded in both mechanical gaps from the round-2 spec-gate report:
- Scope Tests line: dropped the wrong example (`test_ticket_lint_invariants.py` never passes `--graph`); now the rule only, "every existing lint test keeps its assertions" (respec 1).
- Criterion 3: replaced the circular wording with the integrated/superseded/discarded no-warning cases plus an open-status control that warns (respec 1).
- Appended `## Re-spec 1 - 2026-11-29`.

Not changed: the spec-gate notes on directory-mode double warnings and a rowless linted ticket were notes, not gaps. The implementer decides both, and tests must not pin a warning count.

Lint (--graph, --spec): exit 0, one warning (review-only on criterion 7: both targets are prompt text, so it stands). No diagrams. No open questions. No overlap with other tickets.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-194-lint-sibling-overlap-warning.md
risk: standard
questions: 0

# ENG-229 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-229-lint-structure-claim-warning.md

Summary: "Warn on a criterion that asserts how code is organized". Chore, component scripts, standard risk, about 30 LOC of business logic, no dependencies. Scope adds a `structure-claim` warning in `scripts/ticket-lint.py` `spec_checks` next to `review-only`, with its docstring entry. It extends the "Criteria describe behavior" bullet in `agents/ticket.md` and adds test cases to `tests/acceptance/test_ticket_lint_spec.py`. The criteria cover:
- both phrasing families, as a table;
- a no-warning case for behavior phrasing;
- a no-warning case for "shares a file with" about data;
- no output without `--spec`;
- the advice the message gives;
- the docs and prompt edits;
- pre-existing test assertions staying as they are.

Type judgment: kept Chore. The new warning is agent-facing lint output. The exit code and every other rule are unchanged, and no owner-visible behavior changes. If you read ticket-lint output as owner-visible script output, the Chore rule would send this to NEEDS_DESIGN, because a standalone ticket cannot add new behavior.

Finding: the issue's regex would match a legitimate criterion in ENG-194 ("a sibling that shares a file with the linted ticket"). Scope and a criterion require the implementer to exclude that case.

Diagrams: none. Open questions: none. Overlap: none with ENG-230 or ENG-231. ticket-lint --graph --spec exits 0 with no warnings after I removed a Scope mention of `docs/guide.md` that had triggered sibling-overlap warnings. Low-risk self-check: n/a, because the ticket is standard.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-229-lint-structure-claim-warning.md
risk: standard
questions: 0

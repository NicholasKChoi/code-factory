# ENG-192 ticket report 3 (re-spec)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md (Bug, standard, 70 LOC, no dependencies, no open questions). ticket-lint exited 0.

Folded in the 3 spec-gate gaps:
1. Acceptance-test commits: review skips the hash comparison (no "stale record" finding) when an earlier acceptance-test report exists and keeps the row-by-row check; second scenario criterion added.
2. Implementer record format: `## Mutation checks` heading required, failing-line cell last, alternative before it.
3. Table shapes: a no-table section, or a table plus prose, is unaffected; `none.` fails, `gap: reason` is text; criterion 2 amend wording clarified.

Appended `## Re-spec 1 - 2026-11-29`; criteria 2, 3, 4 tagged `(respec 1)`. No diagrams. No overlap with other tickets.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-192-tie-mutation-record-to-test-file-state.md
risk: standard
questions: 0

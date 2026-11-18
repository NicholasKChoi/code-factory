# ENG-091 ticket 5 (re-spec 2)

Ticket: tickets/ENG-091-squash-commit-type-badge-and-body.md. Lint passes.

- Scope step 4 now defines the title as `<badge> <text>`, passed with `--title`. The text is the ticket title (id and colon removed). A multi-ticket PR uses the title of the highest-type ticket, first in graph order on a tie.
- The badge order feat > fix > chore > docs is recorded as owner answer Q108.
- Criteria: the title criterion is restated and tagged (respec 2). The step 5 criterion says the PATCH rewrites badge and text.
- Appended `## Re-spec 2`. Open questions: none. No diagrams (prose only).

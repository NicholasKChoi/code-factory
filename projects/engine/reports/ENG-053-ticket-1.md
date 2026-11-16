# ENG-053 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-053-auto-merge-not-qualified-ready-pr-wording.md
Lint: ticket-lint.py clean.

Bug, component commands, Milestone none, Priority low, Risk standard, about 6 lines of prose, Depends on none, On merge none. Prose-only
fix in commands/manage.md: Auto-merge ("A PR that does not qualify stays draft") and Open-PR pass step 5 ("a draft stays draft") assume a declined PR is a draft, but an awaiting_merge
row under humanReviewSignal: undraft is already ready. The ticket makes both say a declined PR keeps its current state (draft stays draft, ready stays ready) and aligns other
declined-PR statements. Criteria: the two wording fixes, no statement that a declined PR is or becomes a draft, unchanged qualification and no-un-draft rules, a base-reading record (prose-only
bug), CHANGELOG entry, no invariant regressions.

Diagrams: none. Open questions: none. No overlap with open tickets; other Auto-merge BACKLOG items are listed out of scope.
No scratch checkout made.

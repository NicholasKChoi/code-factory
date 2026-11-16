# ENG-036 ticket 2 (re-spec 1)

Ticket: tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md. Lint clean.

- Owner answer folded in (option A): sync moves to Batch gate step 1 (before simplify and suite); step 4 re-runs the suite once if the tip moved again; review re-runs in delta mode only when `git range-diff` shows a changed own commit; acceptance-test not re-run.
- Scope: manage.md bullet rewritten, tech-lead.md bullet states the same rule (Rules agree). Two criteria added (respec 1). Open question deleted (now "none"). Re-spec 1 section appended.
- checkout.sh scope, diagram, and script criteria unchanged. Base code re-read at origin/main: the quoted step 4 and tech-lead step 3 text still match.
- No overlap with other tickets checked beyond the ticket's own scope.

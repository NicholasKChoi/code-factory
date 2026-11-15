# ENG-027 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-027-close-source-issue-on-merge.md

Summary: Bug, component agents, milestone none, Risk standard, ~20 lines of prompt text, no dependencies. Root cause: tech-lead's PR body template has no closing line, and a backlog item's issue number reaches no ticket field (Source is free text; ENG-007 carried `GitHub issue #27` by hand). Fix: ticket agent and the ticket template's Source comment standardise `GitHub issue #<n>` (also alongside an RCA path); tech-lead writes `Fixes #<n>` in the PR body for each such ticket, regenerated on update PRs. No header field change, so no migration or lint change. Criteria are prompt-text checks, since no harness covers prompts; plus ticket-lint on a ticket using the form, and a CHANGELOG entry.

Diagrams: none (single-component).

Open question (owner): whether every ticket naming a milestone issue should carry `Fixes`, or only the last one.

Notes: Priority was given as `standard`, which is not one of the template's values (blocker|high|medium|low), but ticket-lint accepts it. No overlap with open tickets. Lint: no errors. No scratch checkout used.

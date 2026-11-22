# ENG-125 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-125-mutation-checks-in-scratch-checkout.md

Chore, component agents, Milestone none, Priority medium, Risk standard, ~25 LOC of prose, Depends on ENG-124, Source GitHub issue #178.
Mutation checks (implementer, acceptance-test, shared rule in common.md Tests) run in a scratch checkout `mutate-<id>` of the task branch with the uncommitted files copied in, never in the task checkout; scratch removed after; non-zero `scratch` exit is `blocked`; Report back says the checks ran in the scratch and left the task checkout unchanged. Scope is written against ENG-124's end state (same paragraphs). Criteria cover each of those, other statements of the rule, existing tests, and invariants.

Diagrams: none (single component, no control loop).
Open questions: none.
Overlap: ENG-124 edits the same paragraphs, hence Depends on. No other overlap found.
Lint: ticket-lint clean. No scratch checkout made.
Note: breaks and test files are uncommitted in the task checkout during mutation, so the ticket requires copying changed files into the scratch (as the Bug regress step does) rather than scratching from the branch tip alone.

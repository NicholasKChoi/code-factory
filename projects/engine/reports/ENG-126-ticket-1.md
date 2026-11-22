# ENG-126 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-126-ticket-existing-tests-set-members.md

Chore, component agents, Risk standard, ~12 LOC, no dependencies, On merge none, Source GitHub issue #180. Prose-only edit: `agents/ticket.md` Write existing-tests bullet gains the set-member trigger (search the set's name and siblings; a test pinning the whole set depends on the change). Also extends `agents/spec-gate.md` item 2's parallel search list (the issue said no change needed, but the two lists would otherwise disagree under the "Rules agree across agents" invariant), a doc check for other copies of the list, and a CHANGELOG entry. Criterion uses the prose-only scenario (PATCH added to an Allow list with a unit test pinning the whole header).

Diagrams: none (single-component). Open questions: none. Overlap with open tickets: none found. ticket-lint: no errors or warnings. Standard risk, so spec-gate runs; no low-risk item walk done.

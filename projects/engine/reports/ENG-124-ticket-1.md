# ENG-124 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-124-mutation-check-rejected-alternative.md

Chore, component agents, Milestone none, Priority medium, Risk standard, about 20 lines of prose, no dependencies, On merge none, Source GitHub issue #176. Scope: `references/common.md` Tests (the rejected alternative is a working-implementation mutation, and on a Bug one mutation reproduces the base), `agents/implementer.md` (Unit tests paragraph consistent, Report back names the alternative per stated choice), `agents/acceptance-test.md` Report back (same line), CHANGELOG. Criteria are prose-state checks, since CLAUDE.md forbids tests on prompt wording. Invariant adjacent: Rules agree across agents.

Diagrams: none (single-component, no diagram line). Open questions: none. Overlap: siblings #178 and #181 are not covered. They edit the same implementer Report back line and the mutation paragraph, so they should land after this ticket or be rebased.

Notes: `gh issue view` failed on the Projects classic deprecation, so I read the issue body with `gh api`. Lint (`ticket-lint.py --graph --spec`) printed no errors or warnings. No scratch checkout was made.

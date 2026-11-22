# ENG-124 implementer-3

Branch eng-124-mutation-check-rejected-alternative, tip bcbf768ea81f74fb7fc6221972ed0b1b6430d7f2, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-124-mutation-check-rejected-alternative

Files:
- references/common.md: Tests gains a paragraph requiring a rejected-alternative mutation (working implementation) per stated choice, and a base-behavior mutation on Bug tickets.
- agents/implementer.md: Unit tests paragraph refers to the common.md rule; Report back Mutation checks names the alternative per stated choice.
- agents/acceptance-test.md: Report back Mutation checks, same addition.
- CHANGELOG.md: one Unreleased entry.

Grep of "mutation" across agents, commands, pipelines, references, docs: review.md, spec-gate.md, ticket.md only consume or check the record; no change needed.

Tests: bot/tests 114 OK (37 skipped, discord.py absent); tests/acceptance 551 OK. No tests added or edited (prose only). Lint/build/codegen: not set or not relevant to prose.
Doc claims: all added sentences restate the ticket's Scope.
Mutation checks, bug regression, pre-existing test edits, unverified assumptions: n/a.
Invariants: rules agree across common.md, implementer.md, acceptance-test.md.
Out-of-scope findings: none.
Status: needs_review

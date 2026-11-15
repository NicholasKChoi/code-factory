# ENG-012 implementer report 1

- Branch eng-012-babysitter-no-git-add-all, tip 15d5db89533202f547f3e0ffa515d6033a681bb4
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-012-babysitter-no-git-add-all

Files:
- agents/babysitter.md: Mechanical fix block now runs `git status --short`, then `git add -u` (comment says to name newly generated files with `git add <path>`), then commit and push. Paragraph after the block says to read `git status` before staging, escalate without staging on anything unintended, and never stage the whole tree.
- CHANGELOG.md: line under Unreleased.

Tests: none (agent prompt, ticket says no harness). Acceptance grep `git add (-A|.|--all)` over agents, commands, pipelines, references: no matches. The first draft of the sentence named the forbidden commands and matched the grep, so it was reworded.
Mutation checks: n/a. Bug regression test: n/a (no test possible per ticket).
Lint (commands.lint) was not run; only .md files changed. Codegen/build unset.
Doc claims: "Read `git status` before staging" is true by the block order (status precedes add).
Invariant check: rules agree across agents; no other file restates the stage command (grep clean).
Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review

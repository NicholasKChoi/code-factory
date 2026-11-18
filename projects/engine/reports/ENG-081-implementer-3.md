# ENG-081 implementer report 3

- Ticket: ENG-081. Branch: eng-081-mutation-check-tables-and-assertions. Tip: 3b617ffae76702f47647b0a1f31bb4ba3990740d (base 7f40dca, origin/main).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-081-mutation-check-tables-and-assertions

## Files
- agents/implementer.md: mutation paragraph now takes each test, table row, claimed case, assertion as the unit; own-check failure required; dead assertion deleted; Report back "Mutation checks" line per row/claimed case/assertion.
- agents/acceptance-test.md: same restatement; undo steps (`git checkout -- <file>`, `git diff --exit-code` on non-test files) kept; Report back line updated.
- references/common.md (Tests): one sentence stating the unit.
- CHANGELOG.md: one Unreleased entry.

Checked agents/review.md, ticket.md, spec-gate.md, tech-lead.md: none states the unit as "per test" (review's "a mutation check that a different assertion caught do not downgrade it" kept; ticket/spec-gate only say a mutation criterion can fail). No edits needed.

## Tests, mutation checks, codegen/build/lint
Prompt text only; no tests, no mutation checks applicable. No script changes, so lint (bash -n, shellcheck) unaffected and not run. No codegen or build. No absolute plugin paths added (grep of agents/ references/ clean).

## Doc claims
- common.md Tests: "A mutation check covers each table row, each case a test's name claims, and each assertion, not the whole test: a row or assertion that no break can fail is dead and is deleted." Matches the implementer/acceptance-test paragraphs.

## Other
- Pre-existing tests edited: none. Unverified assumptions added: none. Invariant check: rules agree across implementer, acceptance-test, common.md; review unchanged.
- Out-of-scope findings: none.
- Note: checkout made with base `origin/main` (the prompt's command omitted a base).

Status: needs_review

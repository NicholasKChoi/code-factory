# ENG-042 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-042-changelog-merge-duplicate-bullets.md (branch eng-042-changelog-merge-duplicate-bullets)

Summary: Chore, component `scripts` (closest fit; CHANGELOG is plugin-level), standalone, low risk, ~0 business-logic LOC, no dependencies. Merge the two backlog-intake bullets and the two `.gitattributes` bullets in CHANGELOG.md `## Unreleased` (at origin/main) into one each, keeping every fact and checking against `commands/manage.md`. Criteria: one bullet per change, no lost facts, other bullets unchanged, acceptance suite passes with no test edited. Scope names three acceptance tests that assert on the Unreleased text (scratch/clean, `scripts/checkout.sh`, migration 005) so the merge does not drop those mentions.

Diagrams: none (one-line statement). Open questions: none. Overlap with other tickets: none checked beyond tickets listing; no code touched. Lint: clean. No scratch checkout made.

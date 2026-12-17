# ENG-240 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md

Summary: Chore (Type kept as launched; the only new surface is a script mode, no owner-visible behavior change), component scripts, Risk standard, ~110 LOC, Depends on ENG-238 (edits commands/manage.md). Adds `mutation-items.sh check <checkout> <base> <report> [--skip-hash]`, which flags a missing `## Mutation checks` section or `at` line, a stale hash, an item with no own-line row, and an empty/`none`/`gap` last cell. It is wired into agents/implementer.md (run before handoff), commands/manage.md (run before launching review; one resume of the implementer on failure), agents/review.md (replaces the by-eye comparison; `--skip-hash` when an acceptance-test report exists), and docs/guide.md. Claim rows stay review-read. The existing two-argument form and the exit 2 usage test are kept.

Diagrams: none required.
Open questions: none.
Lint: no errors. `sibling-overlap` warnings stand for ENG-225, 226, 227, 228, 233, 236, 237 and 239. They share commands/manage.md and docs/guide.md, which are REPO.md `hubFiles` (mechanical conflicts, rebase agent resolves), plus README.md and scripts/allow.sh. The ticket does not edit allow.sh, since the `mutation-items.sh *` rule already covers the new mode. ENG-238 is the only dependency added.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md
risk: standard
questions: 0

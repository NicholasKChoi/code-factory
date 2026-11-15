# ENG-011 spec-gate 3

Verdict: READY

Read at origin/main (after `git fetch origin`): commands/manage.md (Batch gate, Rebases, babysit), agents/tech-lead.md, commands/upgrade.md (Writing a migration), templates/REPO.md, scripts/state-version.sh, tests/acceptance/test_task_clones_migration.py, INVARIANTS.md, CONTEXT.md, REPO.md, TASK-GRAPH.md, migrations/.

## Gate 2 gaps

1. Invariants field now lists "State upgrades are never skipped". Closed.
2. The key is fixed as `openPRs.<PR>.headSha` (string, absent means unknown). Scope adds it to CONTEXT.md line 31, and criterion 8 requires every prompt and the migration to use that one name. Closed.

## Checks

- Grounded: "No PRs exist yet, so nothing is pushed" (Batch gate step 2), "Skip tasks that already have a PR", "Restart babysitting after it clears the gates", the "expected head SHA" in the babysit launch, `openPRs.<PR>.rerunTally`, "Record the new tips", and tech-lead steps 2-5 and "Blockers found" all exist as quoted. Migrations stop at 005 and `stateVersion` is 5, so 006 is next free.
- Testable: criteria 1-4 and 6 are checkable by reading the two prompts. Criterion 7 is a wording check on docs and prompts, not code. Criterion 8 is checkable from the migration file, `templates/REPO.md` and CONTEXT.md. No criterion pins a count or line number.
- Tests: the only literal tie to `stateVersion` is `test_template_version_is_the_highest_migration_and_state_version_agrees`, which is rule-based (template equals the highest migration). It passes once the bump matches 006 and needs no edit. Scope's "no test edits expected, implementer confirms by search" is acceptable.
- Open questions: none. The body-rewrite question is answered by the owner and folded in.
- Invariants and contracts: the Invariants field is complete. The criteria hold the force-push and merge gates (push is not create, ready, or merge). The `headSha` contract is named in CONTEXT.md and used consistently.
- Dependencies, size, On merge: none, 70 LOC of prose, `none`. Risk `high` is right: it changes the batch-gate control flow and ordering. No input validation, no code, and the diagram is present.
- Throwaway overlap: ENG-012 (in_review) edits other lines of agents/babysitter.md, and the ticket notes the rebase risk. ENG-010 is unrelated.
- Unverified assumptions: `checkout.sh task` reconciliation, `gh pr edit --body-file`, and `gh pr view --json headRefOid` are listed, and they are the only external behaviors relied on.

## Notes

- Simplify runs on update tasks too, so a simplify trim commit changes the tip again. That is fine, because the tip already differs from the recorded head.
- Migration 006 is a prose-only `required: no` migration. `/code-factory:upgrade` sets `stateVersion` after each migration, so a doc-only one is legal.
- If another ticket takes 006 first, this one moves to the next free number (already stated in Scope).

# ENG-099 implementer report 3

- Branch eng-099-auto-merge-gh-pr-ready-failure, tip dba5db5cfb72230ed6c69cf22430e7427fee325c, base main 2b7c22d.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-099-auto-merge-gh-pr-ready-failure

## Files
- commands/manage.md: Auto-merge exit 0 bullet gets a sentence for a non-zero `gh pr ready` (no permission denial): no `gh pr merge`, no retry, state kept, `merge-failed` decline, first stderr line as detail, PRs above fail `stack` (as for preparation failure). End-of-Auto-merge paragraph, Decline line intro and `merge-failed` bullet, Open-PR pass step 5 (both sentences), Batch gate step 5 updated to agree.
- CHANGELOG.md: one Unreleased bullet.

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 435 OK. The pinned PROSE phrases were not reworded. No test or script file changed; no new unit test (prose only, spec-gate's PROSE row optional, not added).
- `bash -n scripts/*.sh`, `shellcheck -S warning scripts/*.sh`: clean. Build, codegen: not set. `commands.unit` (bot tests) not run: no bot change.
- No mutation checks: no tests written. No pre-existing tests edited. Not a Bug ticket.

## Doc claims
- manage.md exit 0 bullet: "A non-zero `gh pr ready` exit other than a permission denial runs no `gh pr merge`, is not retried this call, keeps the PR's current state ... logged under Decline line with the `merge-failed` class, the first line of the `gh pr ready` stderr as the detail." This is the ticket's stated intended behavior; the manager performs the call.
- The permission paragraph is untouched, so a denial stays handled there.

## Invariants
Rules agree across agents (grepped commands/, pipelines/, agents/; no other reader contradicts); merging stays gated (no condition changed).

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review

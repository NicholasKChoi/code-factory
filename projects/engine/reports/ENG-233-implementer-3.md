# ENG-233 implementer report 3

- Ticket: ENG-233; branch eng-233-manage-load-budget; tip 276008720d524ebf80e2225052295dcbf6f3f9b4
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-233-manage-load-budget (new, so no own-commit check)
- Base: origin/main at ace800b, which contains ENG-238 (MANAGE_LIMIT = 180000 with headroom comment).

## Files touched
- docs/guide.md: added `### Load budget` under `## Developing` (after the `--plugin-dir` sentence).

## Tests
Docs only, with no code or test change. No unit tests were added, so there are no mutation items. Codegen, build and lint do not apply to a docs-only diff, and I ran none of them.
Checks: `git diff --name-only origin/main` lists docs/guide.md only. `wc -c commands/manage.md` is under the `MANAGE_LIMIT` in test_load_budget.py at base (the doc itself quotes no figure). I did not run the acceptance suite.

## Doc claims (each checked against origin/main tests/acceptance/test_load_budget.py)
- "calls `budget_failure(path, limit)` on the file with `MANAGE_LIMIT`": test_manage_md_is_within_its_limit.
- "counts bytes, not characters, and a file exactly at the limit passes": `len(f.read())` on a "rb" read, and `size <= limit` returns None.
- "fails with a message naming the file, its size, and the limit": the f-string in budget_failure.
- "round figure above the file's size ... Only a split or trim ticket changes the constant ... Raising it is an owner decision": the MANAGE_LIMIT comment in the test file.
- Trim rules and `wc -c`: taken from the ticket Scope.
- No byte figure is quoted.

## Invariant check
Rules agree across agents: the doc adds no rule. Merging stays gated: not touched. Plugin paths stay portable: it uses repo-relative paths in prose only.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 276008720d524ebf80e2225052295dcbf6f3f9b4

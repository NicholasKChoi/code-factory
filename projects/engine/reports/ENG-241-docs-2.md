# ENG-241 docs report

- Ticket: ENG-241
- Branch: eng-241-claude-md-prompt-tests-before-commit
- Tip: 7362412bf8c85bfc1d48dcde22d681e3595f7281
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-241-claude-md-prompt-tests-before-commit

## Docs touched

- `CLAUDE.md`: one new bullet directly after the shellcheck bullet.

## Doc claims

- "Before committing a change to `commands/`, `agents/`, `pipelines/`, or `references/`, run `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same command with `-p 'test_allow_coverage.py'`." Both files exist: `tests/acceptance/test_load_budget.py`, `tests/acceptance/test_allow_coverage.py`. I ran both: 4 tests OK and 19 tests OK.
- "CI runs both, and a red main turns every open PR red." `.github/workflows/ci.yml` acceptance job runs every acceptance module, sharded by `scripts/ci-shard.py`, which includes both. The red-main claim is the ticket's stated premise.

## Removed claims

None.

## CONTEXT.md Design docs rows

None.

## Lint, codegen, link-check

No doc lint or codegen applies. No links added.

## Out-of-scope findings

None. The ticket's `$PROJECT_DIR` was not an env var, so I passed the literal path to checkout.sh.

## Verdict

verdict: needs_review
tip: 7362412bf8c85bfc1d48dcde22d681e3595f7281

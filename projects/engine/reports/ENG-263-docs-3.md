# ENG-263 docs report

- Ticket: ENG-263. Branch: eng-263-guide-load-budget-caps. Tip: bb1619872b04cc0b5cd5cb6d64220627838222de
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-263-guide-load-budget-caps

## Docs touched

- `docs/guide.md` Load budget: lists all four caps, applies the set/lower/raise rule to each, trimming paragraph applies to any capped file.

## Doc claims

- "The files under `references/manage/` are read on demand (`commands/manage.md` Reference files), so each has its own cap": `commands/manage.md` line 19 `## Reference files`; test header comment.
- `MANAGE_LIMIT` / `REFERENCE_LIMITS` (one entry per file; new file needs an entry) / `TOTAL_LIMIT` (moving text must not grow the whole) / `DRIVE_PASS_LIMIT` (core plus `DRIVE_PASS` files, heaviest pass): `tests/acceptance/test_load_budget.py` constants and comments.
- "Each cap is a round figure about 10% above its file's (or sum's) size when it was set ... lowering it after a substantial shrink ... Raising any cap is an owner decision": test header comment. The "(or sum's)" extension to total and drive caps is the ticket's scope item 3.
- Trimming paragraph now says "a capped file": ticket scope item 4.

## Removed claims

- "caps its size in bytes at `MANAGE_LIMIT`" as the only cap: the test also caps references, total, and drive pass.

## CONTEXT.md Design docs rows

None.

## Checks

- No lint command run (docs-only; no markdown lint configured in the task). Not run: `test_load_budget.py` (no code or prompt files changed).
- `git grep` of `MANAGE_LIMIT|load budget|load_budget` over `docs/` and `README.md` finds only this section. No byte figures in the section. No links added.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: bb1619872b04cc0b5cd5cb6d64220627838222de

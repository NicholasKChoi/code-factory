# ENG-130 implementer 11 (Rework 3)

Branch eng-130-board-questions-link-code-permalinks, tip 9ab1c6ea5e37d5f7fcde5bed5ee676153489cc4b, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-130-board-questions-link-code-permalinks. Committed locally, not pushed.

## Files touched
- commands/upgrade.md: `code-repo.sh` named at the three places, with the review's replacement text verbatim (always-look-up list, no-flag list, cost clause).
- CHANGELOG.md: Unreleased entry now says "(init and upgrade list it)" after the `code-repo.sh` base-group rule, so the entry matches the branch diff (allow.sh, init.md, upgrade.md, research.md, test row).
- Ticket (state dir, uncommitted by design): criterion amended to "`templates/QUESTIONS.md` and `bot/` are unchanged; `scripts/` is unchanged except the one `scripts/allow.sh` rule for `code-repo.sh` and its row in `tests/acceptance/test_allow_coverage.py`; no test asserts the new wording." Rework 3 box ticked. ticket-lint: rc 0, no output.

## Checks
- `python3 -m unittest discover -s tests/acceptance`: 571 tests OK.
- Prose-only change; no unit tests added, no mutation checks needed. No codegen/build step applies.

## Doc claims
- upgrade.md "without the `code-repo.sh` rule research's code-repo lookup is denied, so its board items cite code as plain `path:line`": the claim is verbatim from review-10; the rule is scripts/allow.sh:62 and the plain fallback is in agents/research.md Board item.
- CHANGELOG "(init and upgrade list it)": commands/init.md:170 and commands/upgrade.md Permissions check.

## Whole-entry reread
Entry's claims against the branch diff: permalink at fetched `origin/<baseBranch>` tip, at most one or two, pointer only, other citations and Sources plain (research.md); allow.sh rule (scripts/allow.sh:62). All true.

## Status
needs_review. Out-of-scope: none new (review-10 note 2, the `CALL` regex blind spot at tests/acceptance/test_allow_coverage.py:13, stands as a BACKLOG candidate).

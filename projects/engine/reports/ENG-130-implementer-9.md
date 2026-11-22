# ENG-130 implementer 9 (Rework 2)

- Branch eng-130-board-questions-link-code-permalinks, tip 8514302add7329a49f9dc6e8f0339d0b2fce129c, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-130-board-questions-link-code-permalinks. Not pushed.
- Rebased onto origin/main 2e56153 (checkout.sh reused without rebasing, so I ran `git rebase origin/main`; no conflicts; no origin/<branch> own-commit list to compare, tip equalled origin/branch before).

## Cause
The coverage test's CALL regex consumes the rest of a line after the first `${CLAUDE_PLUGIN_ROOT}/scripts/` match. In spec-gate.md:38, ticket.md:238, manage.md:615 `code-repo.sh` sits after `ticket-lint.py ... --spec "$(bash ...`, so it is swallowed and never checked (blind spot). research.md:56 is the only place where it is the first match on its line. No allow.sh rule covered any caller, so per the checklist I added one.

## Changes
- scripts/allow.sh: base rule `Bash(bash $scripts/code-repo.sh *)` and header list mention.
- tests/acceptance/test_allow_coverage.py: base-rules test row for `code-repo.sh "$PROJECT_DIR"` (count 7 to 8). Pre-existing test edited: `test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs`, added one call and bumped the count; allowed because the ticket requires an acceptance row for a new rule.
- commands/init.md:170: base allow list now names `code-repo.sh`.
- CHANGELOG.md Unreleased: ENG-130 entry gains a sentence about the `allow.sh` rule.
- agents/research.md unchanged (call form kept).

## Verification
- `python3 -m unittest discover -s tests/acceptance`: 571 tests OK (236 s). Run before the init.md/CHANGELOG edits, which touch no code.
- Lint: `bash -n scripts/*.sh`, `py_compile`, `shellcheck -S warning scripts/allow.sh` all clean. Full `commands.lint` string not run via run.sh as one command; equivalents run individually. Unit command (bot tests) not run: no bot changes.
- Mutation (in mutate-ENG-130 scratch, no dependency provisioning needed; task checkout clean after, status empty): removed the `code-repo.sh` rule from scratch allow.sh; both `test_base_rules_cover_...` (new row) and `test_every_prompt_call_is_allowed_or_exempt` failed with "bash code-repo.sh: no allow.sh rule matches"; reset with `git checkout`, `git diff --exit-code` clean; scratch removed. Before/after status and diff hashes were not recorded separately; task checkout was never edited and `git status --short` was empty after commit.

## Doc claims
- allow.sh header "code-repo" in the always-allowed list: true per the added rule in `rules=(...)`.
- init.md `code-repo.sh` in base list: same rule.
- CHANGELOG sentence: same rule.

## Out-of-scope findings
- tests/acceptance/test_allow_coverage.py CALL regex swallows later `scripts/` mentions on the same line (`ticket-lint.py ... "$(bash .../code-repo.sh ...)"`), hiding unchecked calls.
- docs/guide.md:149 allow list is not exhaustive; left alone.

Status: needs_review

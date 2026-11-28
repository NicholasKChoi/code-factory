# Tech-lead gate: ENG-149 (batch ENG-149-ENG-149)

Decision: PASS. Draft PR opened, no blockers, no untested hotspots.

- PR #222 https://github.com/NicholasKChoi/code-factory/pull/222, base main, new, head f2a5e4d91497c1471b5081ff2678acb01c50596f.

## Merge risk
**medium** - adds a CLI option and a saved-run state file to `scripts/question-bot.sh`, backward-compatible for every existing invocation; a revert undoes it, and acceptance tests pin the behavior.

## Review focus
- `scripts/question-bot.sh:285-297` - a stale `bot.only` record could make a manager auto-start defer to a bot that is gone, so a board never posts - pinned by `tests/acceptance/test_question_bot_only.py`: test_a_bot_started_by_run_after_an_only_bot_died_is_not_deferred_to
- `scripts/question-bot.sh:143-150` - `--only` against an installed systemd unit would fight the service restart loop - pinned by `tests/acceptance/test_question_bot_only.py`: test_refused_with_an_enabled_unit

## Reviewed
d9b8722..f2a5e4d, 7 files, +340/-23 (about +87/-22 outside tests and CHANGELOG). Files: scripts/question-bot.sh, commands/{manage,drive,file}.md, docs/guide.md, CHANGELOG.md, tests/acceptance/test_question_bot_only.py.

## Notes
- `bot.only` lives in the XDG state dir, not the factory state dir, so no migration or stateVersion bump applies.
- The Feature type without a milestone triggers the known ticket-lint error (owner answer Q156); not a blocker.
- The branch is behind origin/main; review found it merges cleanly.
- No issue line in the PR body: the ticket Source names no GitHub issue.

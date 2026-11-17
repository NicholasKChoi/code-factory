# ENG-079 acceptance-test report 12

Verdict: PASS. Tip 4b7630ecaf90fc280cac0e6faa5775deab06d749 (unchanged; I wrote no new tests and made no commit).

Harness: `python3 -m unittest discover -s tests/acceptance` ran in the task checkout, 343 tests, OK.

## Tests (already on the branch, tests/acceptance/test_question_bot_stale.py, ScratchCase with_state=False)
- test_restarts_after_bot_change: criterion 1, commit to bot/run.py then start prints "started". PASS.
- test_unchanged_head_keeps_running: criterion 2, second start prints "running". PASS.
- test_change_outside_bot_keeps_running: criterion 3, README-only commit keeps "running". PASS.
- test_no_git_ancestor_still_starts: criterion 4, plugin under scratch root with no git ancestor; asserts rev-parse fails, start exits 0 and prints "started", then "running". PASS.

Criteria 5 (docs) and 6 (lint) are not acceptance-harness material; docs diff present in docs/guide.md and commands/manage.md. I did not run commands.lint.

## Mutation checks (all in scripts/question-bot.sh boards_list, each undone with git checkout, git diff --exit-code clean)
- Line 87, drop "$botTree" from sig: test_restarts_after_bot_change failed ("'started' not found in 'running (pid ...)'").
- Line 86, `HEAD:bot` to `HEAD`: test_change_outside_bot_keeps_running failed ("'running' not found in 'started ...'").
- Line 87, add "$RANDOM" to sig: test_unchanged_head_keeps_running failed (also outside-bot and no-git, which share the keep-running assertion).
- Line 86, drop `|| true`: test_no_git_ancestor_still_starts failed on exit code ("128 != 0").

## Failures
None.

## Not expressible
The systemd restart branch (ticket's stated unverified assumption) is not exercised.
No stray bot processes remain.

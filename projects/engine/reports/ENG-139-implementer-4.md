# ENG-139 implementer report 4 (rework 1)

- Branch: eng-139-question-bot-stale-messages, tip 882eb46c1640eb1f9c0fcb09d149b900fd9ccab0
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-139-question-bot-stale-messages

## Changes
- tests/acceptance/test_question_bot_service.py: `assert_mismatched_bot_left_running` now calls `self.start()` without `assertIn("started", ...)`. No break could fail that assertion alone (the success echo is covered by `test_disabled_unit_starts_own_copy`), so it was deleted (Rework fix 1, delete option).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_question_bot_service.py`: 12 run, OK.
- Lint stage (bash -n, py_compile, shellcheck -S warning): clean, no output. Unit/build/codegen: not rerun; no production code changed this pass.
- No pre-existing test edited.

## Mutation checks (rerun against the final test, in the `mutate-ENG-139` scratch)
Scratch equalled the task tip (task checkout was clean, committed). All run with `-k mismatched_bot` (both tests: disabled unit, INVOCATION_ID). Each reset with `git checkout -- scripts` and `git diff --exit-code`.
1. `scripts/question-bot.sh:150` message prefixed with "the session cannot reach the service" (base behavior): fails `assertNotIn("cannot reach", ...)` in both tests.
2. `:150` restart command replaced with "restart it": fails `assertIn(RESTART, stderr)` in both.
3. `:151` `exit 1` -> `exit 0`: fails `assertEqual(returncode, 1)` ("0 != 1") in both.
4. `:151` `stop; exit 1` (kills the running bot): fails `assertTrue(self.bot_running())` in both.
Scratch removed. Task checkout before and after: `git status --porcelain --untracked-files=all` empty both times; `git diff --binary HEAD | git hash-object --stdin` = e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both times (match).

## Bug regression at base
Unchanged from earlier reports; this pass touched no production code.

## Other
- Doc claims added: none. Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review

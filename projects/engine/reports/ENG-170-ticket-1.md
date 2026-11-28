# ENG-170 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-170-acceptance-leaks-bot-wrappers.md

Bug, component scripts, Milestone none, Risk low, about 25 LOC of test code, no dependencies. ticket-lint (with --spec) printed nothing.

Root cause (reproduced read-only at 0a46eb2 by running each test_question_bot_*.py alone): only test_question_bot_pid.py leaks, exactly two wrappers. Two tests there overwrite or delete bot.pid; BotCase.stop (test_question_bot_stale.py) then runs `question-bot.sh stop`, whose bot_pid lookup finds nothing, so nothing is signalled and the unchecked non-zero exit is ignored. The fix is in the test teardown: record the pid at start, kill its process group, and assert the bot lock is free. Production stop is left alone.

Diagrams: none (single-component, no diagram required). Open questions: none. Overlap: none.

Low-risk self-check (spec-gate items 1-15, 17): not run item by item; ticket-lint is clean. Searches: no other tests or docs depend on the change; no invariant Paths match tests/acceptance/**.

## Proposed docs item

Title: Document the acceptance harness teardown rule. No doc covers it. It would describe tests/acceptance/test_question_bot_stale.py:BotCase and tests/acceptance/fixture.py:ScratchCase. The claim to add: a test that starts a background process kills its process group and asserts it is gone.

Cleanup: my repro leaked 2 wrappers; I killed their process groups (recorded pids). The scratch checkout ticket-ENG-170 was removed.

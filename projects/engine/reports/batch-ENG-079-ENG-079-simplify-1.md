# ENG-079 simplify 1

Branch eng-079-bot-restart-on-change. Loaded common.md, styleSources (CLAUDE.md, common.md, upgrade.md), LESSONS.md (no applicable rule).

Reviewed diff vs main: question-bot.sh botTree signature, test file, docs. Logic is minimal and the test is already table-light and uses the shared fixture; no reuse or efficiency changes needed.

Trim (one commit):
- scripts/question-bot.sh: comment cut from 4 lines to 2 (comment bar).
- commands/manage.md, docs/guide.md: wrapped the over-long lines the change introduced.

Checks: bash -n, shellcheck -S warning clean; tests/acceptance/test_question_bot_stale.py 4 tests OK (acceptance harness task, so run once). Nothing pushed or removed.

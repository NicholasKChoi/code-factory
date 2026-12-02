# ENG-211 acceptance-test

Branch eng-211-question-bot-bot-tree-mismatch, tip a7ea89a35f7456a13a405a340faf2e4b38a60689.

## Tests written

None. The implementer's spec files in the diff (`tests/acceptance/test_question_bot_service.py`, `tests/acceptance/test_question_bot_service_edges.py`) already cover every boundary-observable criterion:
- exit 5 plus `needs-you:` and the enable command, for a changed board set and for a changed `bot/` tree, with `bot.pid` and `bot.signature` unchanged and no restart call
- own copy replaced (exit 0, `started (pid`, new signature, no restart or enable call), for both a unit with no main process and a unit whose main process is not the bot's pid
- failed main-process query: exit 1, no `needs-you:`, bot and state untouched
- inside the unit: exit 1, restart command on stderr, no `needs-you:`
- unit with no bot running starts its own copy, an enabled unit restarts through systemctl, and the unreachable manager gives exit 4

Writing duplicates would break the instruction not to duplicate covered criteria. No commit was made.

## Run

One `run.sh` command in the task checkout (no `acceptanceSetup` set):
`python3 -m unittest discover -s tests/acceptance -p 'test_question_bot_*.py' -v`
Result: 49 tests ran, all passed, 0 skipped. This covers the service, service_edges, only, stale, pid, and mode-migration specs for the touched component. The harness ran.

## Skipped tests

none

## Mutation checks

None required: I added no tests, rows, or assertions. I added or changed no pre-existing assertions, so no scratch checkout was made. The implementer's record covers the existing specs.

## Criteria not expressible

Criteria 7 and 8 (the `commands/manage.md` prose and the `docs/guide.md` and header prose) are review-checked prose, not testable here, per CLAUDE.md.

## Verdict
verdict: PASS
tip: a7ea89a35f7456a13a405a340faf2e4b38a60689

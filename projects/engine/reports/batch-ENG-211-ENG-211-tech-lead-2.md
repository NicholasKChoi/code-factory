# Tech-lead report: ENG-211

Decision: no blockers, no untested hotspots. Opened one draft PR.

PR: https://github.com/NicholasKChoi/code-factory/pull/296 (base main, new, head a7ea89a35f7456a13a405a340faf2e4b38a60689)

## Merge risk
**medium** - adds an exit code to a CLI the manager parses and changes which bot `start` stops; backward-compatible, and a revert undoes it.

## Review focus
- `scripts/question-bot.sh:152-161` - a wrong answer kills a bot the unit runs; failed or non-numeric query must exit 1 before any stop - pinned by test_question_bot_service.py: test_failed_main_process_query_exits_1_and_stops_nothing
- `scripts/question-bot.sh:191-199` - the branch must not fire inside the unit (INVOCATION_ID) - pinned by test_inside_the_unit_with_a_mismatched_bot_running_exits_1_with_the_restart_command

## Reviewed
Range 3abbd8d..a7ea89a, 5 files: scripts/question-bot.sh (+29/-4), commands/manage.md, docs/guide.md, two acceptance test files. INVARIANTS checked: Rules agree (manage.md Bot step consistent with drive/file, which show message), Merging stays gated, Plugin paths portable: no violations. No producer-less correctness claims.

## Notes
Non-blocking: none.

## Verdict
verdict: OPENED
pr: ENG-211 296 a7ea89a35f7456a13a405a340faf2e4b38a60689 new

# ENG-211 spec-gate report 2

Ticket-lint: exit 0, no errors or warnings. Read at origin/main.

## Checks

- Grounded scope: `start` refusal branch (`question-bot.sh` lines 171-173), the exit-4 branch, header exit-code list (lines 21-24), manage.md Bot bullet, guide.md line ~413, and both named tests exist as described.
- Behavior reading: the branch is reached only after the unreachable-manager check (exit 4) and the enabled check, so "unit installed, reachable, not enabled" is exact. Inside the unit (`INVOCATION_ID` set) the first `if` is skipped and the same branch fires, so the split on `INVOCATION_ID` is needed and correct.
- Tests: only the two named tests pin the refusal's exit 1 and restart command (`assert_mismatched_bot_left_running` is shared with the inside-the-unit test, so the implementer must split the helper). `test_question_bot_only.py` and `test_question_bot_stale.py` do not hit it.
- Docs: drive.md and file.md "non-zero exit: show message, then stdout" already covers the new line. The guide paragraph is the one stale doc.
- Risk standard is right: no criticalPaths or strongModelTriggers hit; criteria 5 and 6 are on prose, so reviewer-confirmed is allowed.

## Notes (non-blocking)

- `forget` while boards remain calls `start`, so it can also exit with the new code. The header already says "and of forget while boards remain", and guide.md says "`forget` does the same"; the implementer should keep both wordings true.
- The new exit code is "the issue suggests 5". Pin 5 in the implementation so manage.md, the header, and guide.md name one number.
- The manage.md Handoffs paragraph (about line 1388) lists Needs-you item kinds ("a `normal-shell:` or cleanup command"). Handoffs files "everything under Needs you", so the new item is covered, but adding the enable command to that list keeps it consistent.
- The test for the changed refusal should accept the enable command on the `needs-you:` line or the next line, since Scope leaves that to the implementer.

## Verdict
verdict: READY

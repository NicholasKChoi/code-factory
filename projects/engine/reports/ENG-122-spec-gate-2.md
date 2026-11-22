# ENG-122 spec gate (report 2)

Verdict: NEEDS_SPEC

Lint (ticket-lint.py): clean, no errors or warnings. Base read at origin/main.

## Gaps

1. **Risk (item 10) - Risk is `standard`, should be `high`.**
   PROJECT.md `strongModelTriggers` has "changes an existing core control loop or state machine".
   The ticket changes `changed` in the `drive-loop.sh` pass loop, and `changed` decides continue, stop,
   and the forced-pick skip count. The ticket also changes the agent-launch rule that decides how every
   drive pass runs. The implementer guesses a lower tier and review runs on the weaker model.
   Fix: set `Risk: high`.

2. **Untested hotspots (item 16) - the ticket has criteria for the detection but none for how the forced `changed=yes` interacts with the rest of the loop.**
   Each of these needs a criterion naming a test that fails when the logic breaks:
   - (a) A pass with an unfinished background agent AND a forced `next.sh` pick AND no file movement
     must not count toward the "two passes in a row changed nothing" stop (`skipped` count), and
     must not print "skipped next.sh pick". The forced `changed=yes` has to be applied before that
     branch. Without a test, setting it after the skip block leaves the loop stopping with exit 1.
   - (b) A pass whose result is not ok (killed, `is_error`, no result) with an unfinished-agent
     stream: say what is logged and whether the failure path (retry, `failed` count, rerun marker)
     is unchanged. Today the ticket is silent; an implementer can add the `issue:` line or the
     forced change inside the failure path and alter the retry/stop decision. Proposed rule: the
     failure path is unchanged, and the test asserts the same stop/retry outcome as the same stream
     without the launch.
   - (c) Repeated unfinished passes: the loop re-runs until the existing pass cap (`CODE_FACTORY_DRIVE_MAX`).
     A test with every pass unfinished asserts the loop stops at the cap with exit 0 and the cap
     line, not looping on. Without it the check can turn a manager that keeps backgrounding into
     an unbounded paid loop.
   - (d) Matching the completion to the launch by `tool_use_id`, not by count or by position:
     criterion 4 (two launches, one completed) covers this only if the test completes the
     second-launched agent, or the notification arrives out of order; state that the test pins the
     id match.
   The prompt rule in `commands/manage.md` is text no test can run. The loop check is the code that
   backstops it, so the tests above are the right place; no separate fix is needed for the prompt.

## Notes (non-blocking)

- Real stream confirmed: `$XDG_STATE_HOME/code-factory/drive-81c9f98dadbd36f9.out` has background
  `Agent` launches with `run_in_background` and a `task-notification` whose
  `<tool-use-id>` is the launch's id. That notification sits inside a JSON-escaped string in a user
  message, so the check must find the id in the text, not as a JSON field. The assumption is
  plausible. Add this nesting to Unverified assumptions. The same stream's text says a notification
  fires each time an agent stops, so a repeat notification for one id must not count it twice (or
  un-complete it).
- Criterion 2 and 4 say "names how many". State the content rule so the test can assert it: the
  `issue:` line carries the unfinished count as a decimal number. The ticket does not fix the exact
  wording, which is right; do not quote it.
- `pipelines/milestone.md` line 86 launches the `milestone` discovery scanner in the background in
  the `manage <new slug>` first run, which is interactive, not a drive pass. Leaving it is
  consistent with the ticket's "other modes keep launching as today"; the implementer should
  confirm that and leave it.
- `commands/manage.md` line 957 and the babysit section (1459-1463) use background shell
  commands, not agents; the ticket's carve-out covers them.
- Tests: the existing STUB prints only init and result lines. The new case needs a step key that
  makes it print tool_use and task-notification lines; this is within "its existing stub style".
- Items 1, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15: no gap found. Scope names real files
  (`scripts/drive-loop.sh` `summarize`, `tests/acceptance/test_drive_loop.py`,
  `commands/manage.md` Subagents paragraph, `docs/guide.md` driveOnAnswer paragraph), the quoted
  manage.md sentences match origin/main lines 179-183, and no other open ticket touches them.

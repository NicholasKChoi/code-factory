# ENG-187 acceptance-test report

## Tests written

None. The diff already adds `tests/acceptance/test_agent_foreground_guard.py` and edits `session_hooks` in `tests/acceptance/test_drive_loop.py`. Between them they cover every criterion observable through the boundary, so I added nothing:

- Deny for `run_in_background` true, absent, null, and the string "false". Allow for false. The deny reason says to relaunch with `run_in_background false`.
- Decision independent of `subagent_type`: prefixed and unprefixed code-factory agents, `general-purpose`, `Explore`, and a payload with no `subagent_type`.
- Fail open: empty stdin, non-JSON, a JSON array, no `tool_input`, and a non-object `tool_input`.
- `run_claude` `--settings` carries both the cap hook and the foreground hook (`SessionLaunchTest.test_session_flags_and_env`). `PassDriverTest.test_driver_env_and_claude_args` keeps the driver args hook-free and compares the session argv with the hooks removed.

## Run

One `run.sh` command in `tests/acceptance` (`commands.acceptanceSetup` is empty). It ran `test_agent_foreground_guard`, `test_agent_cap_guard`, and `test_drive_loop` `SessionLaunchTest`, `PassDriverTest`, and `ContextCapTest`. Result: 33 tests, OK, 0 failures. The harness ran.

Commit SHA: none from me. The task checkout was clean and I wrote no tests. The tip is 77db2548778f1e71ff31456f9c8cb40c1fa6e44a.

## Skipped tests

None.

## Mutation checks

None run. I added no tests, rows, or assertions, and changed none, so the checked unit is empty. The implementer's mutation record for the spec file was checked in review-8 (APPROVE). No scratch was created, and the task checkout was not edited.

## Failures

None.

## Criteria not expressible in this harness

Whether Claude Code delivers `tool_input.run_in_background` on stdin, shows a deny reason to the model, and runs both hook commands in one matcher entry. These are the ticket's Unverified assumptions about the Claude Code runtime. The harness pins our script's output and the settings value only.

## Verdict
verdict: PASS
tip: 77db2548778f1e71ff31456f9c8cb40c1fa6e44a

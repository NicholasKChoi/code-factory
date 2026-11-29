# ENG-186 spec-gate report 7

Ticket-lint (graph and spec at origin/main) exits 0 with no errors or warnings. The one gap from spec-gate-5 is closed: Scope (respec 2) says the hook goes only on `run_claude`, `driver_args` keeps its base value, the Pass driver header sentence is fixed, and the driver-args test's session comparison is the one allowed extra edit.

Read at origin/main: scripts/drive-loop.sh (header lines 15-40 and 66-80, `settings_args` and `driver_args` at lines 203-234) and tests/acceptance/test_drive_loop.py. In the test file, the only tests that touch `--settings` or `enabledPlugins` are `test_session_flags_and_env` (line 733), the `PLUGIN_LIST_CASES` comment (line 705), and `test_driver_env_and_claude_args` (lines 1468 and 1474). They are the ones the ticket names. A grep of the other tests, docs, commands, agents, and references found no other `--settings` pin. The docs sentences exist in commands/manage.md ("Context cap checkpoints", line 231) and docs/guide.md (line 457).

## Notes

- ENG-187 depends on this ticket and still needs its own re-spec for the driver args.
- Matching the older `Task` tool name in the hook matcher is cheap but not required.

## Verdict
verdict: READY

# ENG-186 ticket report 6 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md

Summary: "Enforce the drive-pass context cap with a PreToolUse hook on agent launches". It's a Bug in scripts, Risk standard, about 110 LOC, with no dependencies. This re-spec covers the spec-gate-5 gap and the ENG-187 spec-gate-4 gap:
- Scope now says the hook goes only on `run_claude`'s command line. The script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` (`driver_args`) keeps its base value: a `--settings` flag only when another plugin is enabled, holding only the `enabledPlugins` map, and no hook.
- Scope fixes two header sentences in `drive-loop.sh` that stop being true. One is the "Every session starts in run_claude" flags sentence. The other is the Pass driver sentence calling the driver args "the plugin, MCP, and settings flags run_claude gives a session".
- ENG-186 owns one test edit outside the tests that pin `--settings`. In `test_driver_env_and_claude_args` (tests/acceptance/test_drive_loop.py, the test over `PLUGIN_LIST_CASES`), `want` stays as it is. Its `assertEqual(args, argv)` session comparison changes to compare against the session's flags with the hook registration removed from `--settings`. ENG-187 inherits this edit.
- Scope also covers the `PLUGIN_LIST_CASES` comment ("None: no --settings"), which becomes untrue for the session.
- Criteria changed, both tagged (respec 2):
  - A new criterion on the driver args: they carry no hook, keep their base value, and the session comparison holds once the hook is removed.
  - The existing-tests criterion is reworded so the session comparison is the only other allowed edit.
- Re-spec 2 history section added.

Searches done at origin/main: `--settings`, `CLAUDE_ARGS`, `settings_args` over tests, docs, agents, commands, pipelines, references, README.md, scripts.
- The only test sites are in `tests/acceptance/test_drive_loop.py`: `test_session_flags_and_env`, the `PLUGIN_LIST_CASES` comment, and `test_driver_env_and_claude_args`.
- `tests/acceptance/test_run_pass.py` and the `scripts/run-pass.py` docstring read the driver args. Both are unaffected because the driver args don't change.
- The doc sites already in Scope are still at the base: `docs/guide.md` context cap paragraph and `commands/manage.md` Context cap checkpoints.

Diagrams: the existing flowchart, unchanged.

Open questions: none.

Overlap: ENG-187 (depends on ENG-186). Its Scope and criterion 5 still say "the driver-args test keeps its assertion". It needs its own re-spec to say it inherits ENG-186's session-comparison edit, and that the comparison removes both hooks.

Self-check: skipped (Risk standard; spec-gate runs it). ticket-lint with `--graph` and `--spec` against origin/main: no errors, no warnings.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-186-enforce-context-cap-with-agent-hook.md
risk: standard
questions: 0

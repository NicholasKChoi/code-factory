# ENG-187 implementer report

- Ticket ENG-187, branch eng-187-deny-background-agent-launches, tip 77db2548778f1e71ff31456f9c8cb40c1fa6e44a
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-187-deny-background-agent-launches (base origin/main 587b5b3; ENG-186's agent-cap-guard.sh is in base)

## Files touched
- scripts/agent-foreground-guard.sh: new PreToolUse hook for `Agent`; denies unless `tool_input.run_in_background` is exactly false; fails open; any subagent_type.
- scripts/drive-loop.sh: `--settings` hooks block registers both guards under one `Agent` matcher; header comment updated.
- tests/acceptance/test_agent_foreground_guard.py: new (decision rows, subagent_type independence, fail open).
- tests/acceptance/test_drive_loop.py: `session_hooks()` expects both hook commands.
- commands/manage.md, docs/guide.md: state that a loop session denies a non-foreground launch.

## Tests
- test_agent_foreground_guard: 4 pass. test_agent_foreground_guard + test_drive_loop + test_agent_cap_guard: 74 pass.
- Invariants encoded: true, absent, null, and non-boolean flag deny; only false allows; every subagent_type is treated the same; bad input exits 0 with no output.
- Acceptance spec file added: tests/acceptance/test_agent_foreground_guard.py, run as `cd tests/acceptance && python3 -m unittest test_agent_foreground_guard` (no acceptanceSetup is set), OK.
- Pre-existing tests edited: `test_drive_loop.py:session_hooks` (helper used by `SessionLaunchTest.test_session_flags_and_env`), now expects both hooks, which the ticket allows. `without_hook` and `test_driver_env_and_claude_args` are unedited: `without_hook` already deletes the whole `hooks` key, so the driver-args comparison holds.

## Doc claims
- manage.md: "A `drive-loop.sh` session denies an `Agent` launch whose `run_in_background` is not false, so set it false on every launch." Made true by scripts/agent-foreground-guard.sh and the drive-loop.sh `session_settings`.
- guide.md: "its session denies an agent launch that is not explicitly foreground". Same code.
- drive-loop.sh header: "agent-cap-guard.sh and agent-foreground-guard.sh PreToolUse hooks registered for the Agent tool, all through one --settings value". True per `session_settings`.

## Pinned outputs
None.

## Bug regression
Regress scratch regress-187 at base 587b5b3 with the new test copied in: 4 tests ran, FAILED (failures=29 subtests). The script does not exist at base, so bash exits 127 with empty stdout; deny rows fail at assert_denied (:30 via json.loads of empty stdout) and allow rows fail at :25 on the non-zero exit. Command: `cd tests/acceptance && python3 -m unittest test_agent_foreground_guard`.

## Mutation checks
`mutation-items.sh` line: `at 77db2548778f1e71ff31456f9c8cb40c1fa6e44a 600fb437179656b5` (re-run at the final tip, same hash).
Runs in scratch `mutate-187`, with no dependencies to provision (only python3 and bash). `tree-record.sh` on the task checkout before and after: hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times, empty status listing, match.

| Item (test file line) | Break (agent-foreground-guard.sh) | Failing line |
|---|---|---|
| :25 assert_allowed | `exit 0` to `exit 1` (final) | :25 |
| :28 assert_denied returncode | same exit-1 break | :28 |
| :30 event/decision | hookEventName "PreToolUse" to "Pre" | :30 |
| :35, :44, :47 rows true/absent/null/"false" | deny only when flag is True (`is not True`) | :47 (absent, null, "false" rows) |
| :44 row null, absent | allow when `not flag` (rejected alternative: truthiness) | :47 (null, absent, "false" rows) |
| :49 false row | always deny (`False` in the allow condition) | :49 |
| :51, :54, :55 type independence | deny only when subagent_type is implementer (rejected alternative: fixed agent set) | :55 |
| :56, :57 false for each type | always deny | :57 |
| :59, :61 no subagent_type | fixed-set break | :61 |
| :65, :74, :75 bad input rows | non-dict tool_input falls through to the deny branch | :75 (tool_input not an object row) |
| :47 reason text | reason text without "run_in_background false" | :47 |

Added break: the except branch sets `tool_input = {}` instead of exiting (fail-open dropped); rows empty stdin, not json, json array, no tool_input each fail at :75.

## Codegen, build, lint
codegen and build are not set. lint (`bash -n`, `py_compile`, shellcheck -S warning) exit 0.

## Invariant check
Rules agree across agents: manage.md and guide.md updated. Merging stays gated: untouched. Plugin paths stay portable: the hook path derives from `plugin_root`.

## Unverified assumptions added
None beyond the ticket's list; the fake is the JSON payload in `payload()`.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 77db2548778f1e71ff31456f9c8cb40c1fa6e44a

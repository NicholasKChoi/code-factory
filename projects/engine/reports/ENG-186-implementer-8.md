# ENG-186 implementer report 8

- Ticket: ENG-186. Branch: `eng-186-enforce-context-cap-with-agent-hook`. Tip: `e5ac205e615f2d29036261ec6d518a7cd0c2b5a1`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-186-enforce-context-cap-with-agent-hook`.
- Resumed pass: the branch already held two unpushed commits (`cb7afea` fix, `e5ac205` test) with no `origin/<branch>` ref, so the own-commit check was skipped. `checkout.sh task ... origin/main` reused the checkout and left the tip unchanged. This pass reviewed the commits against the ticket and found nothing to change. It then ran the verification (mutation checks, the Bug regression at base, lint, tests). No new commit.

## Files touched (diff against origin/main)

- `scripts/agent-cap-guard.sh`: new PreToolUse hook. Reads `tool_input.subagent_type`, strips an optional `code-factory:` prefix, and for the nine start-of-unit agents runs `pass-context.sh check gate`. On exit 3 it prints a deny decision. Every other case exits 0 with no output.
- `scripts/drive-loop.sh`: `run_claude` always passes `--settings "$session_settings"` (the `enabledPlugins` map plus the Agent hook). `driver_args` still comes from `settings_args`, so it has no hook. The session-flags header sentence and the Pass driver paragraph are updated.
- `commands/manage.md`: Context cap checkpoints paragraph on the launch hook.
- `docs/guide.md`: context cap paragraph states the launch hook backs the checkpoints.
- `tests/acceptance/test_agent_cap_guard.py`: new, ScratchCase, script run as a subprocess.
- `tests/acceptance/test_drive_loop.py`: pre-existing tests edited (listed below).

## Tests

- `python3 -m unittest test_agent_cap_guard test_drive_loop` (from `tests/acceptance`): 62 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests OK, 36 skipped (discord.py absent locally).
- `commands.acceptance` was not run (acceptance-test's). The spec file `test_agent_cap_guard.py` was run alone with `python3 -m unittest test_agent_cap_guard` from `tests/acceptance`: 8 tests OK.
- Invariants encoded:
  - Deny only the nine start-of-unit agents, with or without prefix. Allow suite, tech-lead, babysitter, rebase, research, discovery, retro, `general-purpose`, `code-factory-x:implementer`, `implementers`, and `Implementer`.
  - A context exactly at the cap is denied, and below it is allowed.
  - The cap off (0, unset, or stream unset) allows everything and leaves the marker untouched.
  - Fail open on empty or non-JSON stdin, a JSON array, a missing `tool_input`, a non-object `tool_input`, a missing `subagent_type`, an unreadable stream, and an invalid cap (`abc`, `-1`, `1.5`).
  - Sub-agent events do not count toward the context the hook compares.
  - The `.cap` marker is written on deny only.
  - A session's `--settings` holds `enabledPlugins` (when other plugins are enabled) plus the hook with the plugin's script path. The driver's args hold no hook.

## Pre-existing tests edited (ticket rule: Scope Tests bullet, respec 2)

- `tests/acceptance/test_drive_loop.py:SessionLaunchTest.test_session_flags_and_env`: the `--settings` assertion now expects `settings.get("enabledPlugins") == disabled` and `settings["hooks"] == session_hooks()`. It was `json.loads(settings)["enabledPlugins"] if settings else None`.
- `tests/acceptance/test_drive_loop.py:PLUGIN_LIST_CASES` comment: corrected for the session.
- `tests/acceptance/test_drive_loop.py:PassDriverTest.test_driver_env_and_claude_args`: only the session comparison changed, to `assertEqual(args, without_hook(argv))`. `want` is unchanged. Helpers `session_hooks` and `without_hook` were added.

## Doc claims

- `scripts/agent-cap-guard.sh` header: "denies the launch of an agent that starts a new unit of work once the drive-loop pass's context is over its cap." True via the `case $agent` list, then `pass-context.sh check gate` with exit 3 and the deny print.
- `scripts/agent-cap-guard.sh` header: "Exit: always 0". Every path ends in `exit 0`.
- `scripts/drive-loop.sh` header: "the agent-cap-guard.sh PreToolUse hook registered for the Agent tool, both through one --settings value". True for `session_settings` in `run_claude`.
- `scripts/drive-loop.sh` header, Pass driver paragraph: "plus its --settings flag when another plugin is enabled, holding only the map that disables it, never the hook". True, because `driver_args` is built from `settings_args`. The `hookleak` mutation break fails the driver test.
- `commands/manage.md` and `docs/guide.md`: the hook denies a start-of-unit launch while the context is over the cap. Same code as above.

## Bug regression at base

- Regression test: `tests/acceptance/test_agent_cap_guard.py`, `DecisionTest.test_start_of_unit_agents_are_denied_over_the_cap`.
- Base: `origin/main` = `87de9799b1eeeaa090aaa81178a2f12a1eb858a8`, in scratch `regress-ENG-186` (removed afterwards).
- Command, from `tests/acceptance`: `python3 -m unittest test_agent_cap_guard.DecisionTest.test_start_of_unit_agents_are_denied_over_the_cap`.
- Result: 18 subtests FAIL at `test_agent_cap_guard.py:61` with `AssertionError: 127 != 0 : bash: .../scripts/agent-cap-guard.sh: No such file or directory`.

## Mutation checks

Run in scratch `mutate-ENG-186` (branch tip, nothing to copy in; the task checkout was clean). No provisioning commands were needed (stdlib-only Python and bash). Driver: `/tmp/implementer-ENG-186/mutate.py`, which breaks one site, runs the test, and restores the file. `tree-record.sh` on the task checkout before the scratch and after its removal gave the same output: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The scratch had no changes left when it was removed.

| Item (test file) | Break (file) | Failing assertion |
|---|---|---|
| :46 assert_allowed returncode | guard `*) exit 0 ;;` becomes `exit 3` | :70, :103 |
| :49 assert_denied returncode | guard final `exit 0` becomes `exit 2` | :61, :74 |
| :51 decision fields | `permissionDecision` deny becomes ask | :61, :74 |
| :56-:61 every row of the denied table, both prefixes | case list cut to `implementer` only | :61 for each of the other 8 agents and their prefixed forms |
| :61 prefix choice | `removeprefix` dropped | :61 for the 9 prefixed rows |
| :62 | terminal-condition wording changed to "stop" | :62 |
| :63 | `cap: context` changed to `cap: ctx` | :63 |
| :64 marker written on deny | guard removes the marker after the over result | :64 |
| :70 and :71 other-agent rows. Rejected alternative: "deny any launch over the cap". | `case` removed, so all agents are checked | :70 for all 13 rows, :71 |
| :70 `implementers` row | glob `implementer*` | :70 |
| :70 `Implementer` row | `[Ii]mplementer` added | :70 |
| :70 `code-factory-x:implementer` row | prefix strip changed to `split(":")[-1]` | :70 |
| :71 marker unchanged on allow | guard writes the marker before the case | :71 |
| :74 at the cap | allow on over | :74 |
| :75 below the cap | `ok` result treated as over | :75 |
| :82 `cap 0` row | cap defaulted to 120000 when unset or 0 (the `capdefault` break) | :82 |
| :82 `cap unset` row | `export` cap default 120000 (the `capexport` break) | :82 |
| :82 `stream unset` row | stream unset forced to an over result | :82 |
| :83 marker untouched with cap off | guard writes the marker at the top | :83 |
| :87 sub-agent | `pass-context.sh` parent skip removed | :87 |
| :103 six bad-stdin rows | parse failure defaults the name to `implementer` | :103 for all six rows |
| :106 unreadable stream | deny on any non-over `pass-context.sh` result (the `[[ $out == over ]]` line removed) | :106 |
| :112 `abc`, `-1`, `1.5` rows | same break | :112 for each of the 3 rows |
| test_drive_loop:751 | `session_settings` drops `enabledPlugins` | :751 |
| test_drive_loop:752 | hooks line removed from `session_settings` | :752 (KeyError on `settings["hooks"]`) |
| test_drive_loop:1493 | same drop, run against the driver test | :1493 |

The row for test_drive_loop:1493 is the only one whose break reaches the driver test's own line. The driver-leak break (`driver_args` taking `session_settings`) fails the unchanged `want` assertion at :1488, as the ticket intends.

## Codegen, build, lint

- `codegen` and `build` are empty in `REPO.md`.
- `lint`: `bash -n`, `py_compile`, and `shellcheck -S warning` (shellcheck present) all pass with zero findings.
- `git status` in the task checkout is clean.

## Invariant check

- Rules agree across agents: the manage.md and guide.md statements match the hook's behavior and the existing checkpoint rules, which are unchanged.
- Merging stays gated: no `gh pr` call added.
- Plugin paths stay portable: manage.md uses `${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh`. `drive-loop.sh` builds the hook command from `$plugin_root` at runtime.

## Unverified assumptions

The ticket's `Unverified assumptions` field already lists them: the `PreToolUse` hook via `--settings` for the `Agent` tool, `permissionDecision: "deny"` with the reason shown, `tool_input.subagent_type` in stdin, `--settings` hooks adding to the plugin's own hooks, and the env inherited by the hook. The tests fake them with a stdin payload and env passed to a subprocess. None added.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: e5ac205e615f2d29036261ec6d518a7cd0c2b5a1

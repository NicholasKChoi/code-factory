# ENG-187: Deny background agent launches in a drive pass with a PreToolUse hook

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the `Agent` tool's `PreToolUse` stdin JSON carries `tool_input.run_in_background` as a boolean when the model sets it and omits it (or null) when unset; a denied `Agent` call shows the hook's reason to the model, which relaunches with `run_in_background` false; an `Agent` call with the flag unset can run in the background today (issue #240 saw 2 of 6 such calls start in the background); a second command in the same `PreToolUse` matcher entry runs alongside the cap hook from ENG-186
- **LOC estimate**: 70 (new `scripts/agent-foreground-guard.sh` about 45 including its header; `scripts/drive-loop.sh` settings hooks block and header about 15; docs and manage.md prose about 10)
- **Depends on**: ENG-186
- **On merge**: none
- **Source**: GitHub issue #240

## Context

A drive pass launched agents in the background (4 explicit `run_in_background: true`, 2 unset), so `claude -p` stayed alive about 10 minutes after the pass ended and the loop could not start the queued next pass. `commands/manage.md` Files already says a drive pass launches every agent in the foreground, but only as prompt text, and `drive-loop.sh` only reports the overshoot afterwards (`unfinished_agents`, an `issue:` line), which does not shorten the linger.

### Cause

The foreground rule has no code counterpart: no hook or script in `scripts/drive-loop.sh` rejects an `Agent` call that sets `run_in_background` true or leaves it unset, so the model's own choice (and the tool's default when unset) decides. The existing tests of `unfinished_agents` in `tests/acceptance/test_drive_loop.py` feed a stream after the fact and never exercise a launch, so nothing caught a session that ignores the prose. The same pattern (a rule the loop needs, stated only in manage.md) is what ENG-186 fixes for the context cap; this ticket reuses its `--settings` hook plumbing. Other places with the same defect: the CI wait is the other background use in a pass, and manage.md already makes it a foreground command there (it is a Bash call, not an `Agent` launch, so out of this hook's reach).

Docs: `commands/manage.md` Files (the drive-pass foreground paragraph), `docs/guide.md` (the drive loop paragraph on a pass running its agents in the foreground)

## Scope

- Add `scripts/agent-foreground-guard.sh`: a `PreToolUse` hook command for the `Agent` tool. It reads the hook JSON on stdin and denies the launch unless `tool_input.run_in_background` is explicitly false, printing a `PreToolUse` deny decision whose reason tells the model to relaunch the same agent with `run_in_background` false (and, for agents that may run in parallel, together in one message). A launch with the flag false is allowed. Fail open like ENG-186's hook: empty or non-JSON stdin, or a payload without `tool_input`, allows the launch. The header states the contract (stdin, stdout, exit codes, and that the hook applies to every `subagent_type`, unlike the cap hook, because a background agent of any type outlives the pass). The script is a separate file, not a branch inside ENG-186's `scripts/agent-cap-guard.sh`, so the cap hook keeps its single purpose.
- In `scripts/drive-loop.sh`, add this command to the `PreToolUse` `Agent` hooks that ENG-186 registers in the `--settings` value of `run_claude` (command `bash` on `$plugin_root/scripts/agent-foreground-guard.sh`), so both hooks run on every launch of a pass session. The script driver is not touched (see Out of scope). Update the header comment of `drive-loop.sh` that lists the session flags.
- Docs made untrue: `commands/manage.md` Files says only that no agent is launched in the background and does not say a hook enforces it; `docs/guide.md` drive loop paragraph likewise. Add that a loop session denies a background launch. Leave the `drive-loop.sh` `issue:` line for an unfinished background agent as is (it still covers an agent started some other way).
- Tests: new `tests/acceptance/test_agent_foreground_guard.py` in the shape of ENG-186's `tests/acceptance/test_agent_cap_guard.py` (script as a subprocess). Existing tests that pin the `run_claude` `--settings` value (example: `SessionLaunchTest.test_session_flags_and_env` in `tests/acceptance/test_drive_loop.py`) get the new expected value. (respec 2) The driver-args test (`test_driver_env_and_claude_args` in `tests/acceptance/test_drive_loop.py`, over `PLUGIN_LIST_CASES`) keeps its expected driver args (`want`, the `enabledPlugins` map only, no hook) unchanged. Its comparison of the driver args with the session argv (`assertEqual(args, argv)`) cannot stay as at the base once the session's `--settings` carries hooks the driver's does not; ENG-186 (respec 2) owns that edit, adjusting the comparison to remove the hook registration from the session's `--settings` first, and this ticket inherits it. The rule that must hold after this ticket: the comparison removes every hook registration from the session's `--settings`, both the cap hook and this script, so the session flags without hooks equal the driver args. If ENG-186's edit removes only its own cap-hook command, this ticket extends it to remove this hook too; if it removes the whole hooks registration, it holds unedited. Any other test keeps its assertion. The implementer lists every test it edits.

**Out of scope:** killing or detaching the `claude -p` process when the result event arrives (issue #240 option 2); changing the `unfinished_agents` accounting or its `issue:` line; changing the cap hook's rules or `scripts/agent-cap-guard.sh`; denying background shell commands (the CI wait); an interactive-session hook; the script driver (`run_driver`, `scripts/run-pass.py`, `CODE_FACTORY_DRIVE_CLAUDE_ARGS`), which ENG-186 deliberately leaves unenforced: each agent there is its own top-level `claude -p` session with no `Agent` tool call to intercept, so driver enforcement is a separate design filed as its own backlog item.

## Diagrams

```mermaid
flowchart LR
  Loop[drive-loop.sh] -- "--settings: two PreToolUse Agent hooks" --> Session[claude -p pass]
  Session -- "Agent launch: stdin JSON" --> FG[agent-foreground-guard.sh]
  Session -- "Agent launch: stdin JSON" --> Cap[agent-cap-guard.sh, ENG-186]
  FG -- "allow, or deny: relaunch with run_in_background false" --> Session
```

## Acceptance criteria

- [ ] Regression test (fails at the base, where `scripts/agent-foreground-guard.sh` does not exist and a background launch goes through): a hook payload with `run_in_background` true, and one with the flag absent, each print a deny decision whose reason says to relaunch in the foreground; a payload with the flag false prints no deny.
- [ ] The decision does not depend on `subagent_type`: a test over several types (a code-factory agent with and without the `code-factory:` prefix, and a non-code-factory type) denies a background launch of each. A test fails if the hook denies only a fixed agent set.
- [ ] Fail open: empty stdin, non-JSON stdin, and a payload without `tool_input` each exit 0 with no deny decision.
- [ ] (respec 1) `scripts/drive-loop.sh` passes every `run_claude` session a `--settings` value whose `Agent` `PreToolUse` hooks include this script's path alongside ENG-186's cap hook, also when no other plugin is enabled. A drive-loop test fails if the value carries only one of the two.
- [ ] (respec 2) The script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` carries neither hook: the driver-args test's expected driver args stay at their base value for every plugin-list case and fail if this hook leaks into them, and its session comparison passes only when the session's flags, with every hook registration (cap hook and this one) removed from `--settings`, equal the driver args.
- [ ] (respec 2) Existing tests that pin the `run_claude` `--settings` value get the new expected value; the only other assertion edited is the driver-args test's session comparison, and only when ENG-186's version of it does not already remove this hook. `commands.lint` and `commands.acceptance` pass.
- [ ] The docs named in Scope state that a loop session denies a background agent launch; no doc claims the foreground rule is kept by the manager's own care alone.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: Scope, a criterion, and the Tests bullet put this hook into the script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS`, but owner answer Q181 (option B) leaves the driver unenforced in ENG-186.
- Changed: hook registration, criteria, and Tests now cover `run_claude` only (respec 1); the driver is listed in Out of scope with the same reason.
- Existing branch work: none (no branch yet).

## Re-spec 2 - 2026-11-29

- Underspecified: the Tests bullet and a criterion declared the driver-args test unchanged, but its session-argv equality breaks once only the session's `--settings` carries the hooks; I had not read that test's second assertion or ENG-186's respec 2 edit of it.
- Changed: Scope states ENG-186 owns the session-comparison edit and this ticket inherits it, with the rule that the comparison removes both hooks (extending ENG-186's edit only if it removes just the cap hook); new driver-args criterion and the existing-tests criterion reworded (respec 2).
- Existing branch work: none (no branch yet).

# ENG-186: Enforce the drive-pass context cap with a PreToolUse hook on agent launches

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: Claude Code runs a `PreToolUse` hook given through `claude -p --settings` for the `Agent` tool and honors `hookSpecificOutput.permissionDecision: "deny"` with its reason shown to the model; the hook's stdin JSON carries `tool_input.subagent_type`; a `--settings` hooks block adds to the plugin's own hooks instead of replacing them; the hook process inherits the session's `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` env
- **LOC estimate**: 110 (new `scripts/agent-cap-guard.sh` about 70 including its header; `scripts/drive-loop.sh` settings assembly about 25; docs and manage.md prose about 15)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #241, `reports/ENG-186-rca.md`, `reports/ENG-186-debugger-1.md`

## Context

A drive pass ran to 166397 tokens against a 120000 cap with no `cap:` line because the manager never called `pass-context.sh`: the checkpoints in `commands/manage.md` "Context cap checkpoints" are prompt text only, and nothing in code stops a launch over the cap. The fix makes the cap a code-enforced gate on the agent launches that start a new unit of work.

### Cause (from the RCA)

`commands/manage.md` "Context cap checkpoints" has no code counterpart: no hook or script in `scripts/drive-loop.sh` runs or enforces the check, and its trigger is an env var (`CODE_FACTORY_DRIVE_PASS=1`) the model never reads unless it runs a command. Session 0da8c53c made no `pass-context.sh` call, so nine checkpoint launches at 120152 to 156176 tokens went ahead.

### Evidence

- The session transcript holds zero `pass-context.sh` tool calls; the name appears only in the injected manage.md text.
- Seven of the nine skipped checkpoints were `gate` launch groups outside any Batch gate; `scripts/pass-context.sh` run on a synthetic stream at 120152 printed `over 120152 120000`, exited 3, and wrote the marker, so a check at the first skipped checkpoint would have stopped the pass.
- `drive-loop.sh` only detects the overshoot afterwards, as an `issue:` line.

### Ruled out

- `pass-context.sh` mismeasuring or reading a stale stream: it was never called, and its formula matches `drive-loop.sh`'s logged peak.
- The by-design no-checkpoint span inside one Batch gate: both Batch gates' first launches were themselves checkpoints, already over the cap.

Docs: `docs/guide.md` (the paragraph on the pass context cap, `CODE_FACTORY_DRIVE_CONTEXT_CAP`), `commands/manage.md` Context cap checkpoints

## Scope

- Add `scripts/agent-cap-guard.sh`: a Claude Code `PreToolUse` hook command for the `Agent` tool. It reads the hook JSON on stdin and, from `tool_input.subagent_type`, decides whether the launch is at a checkpoint. It denies a launch over the cap only for the agents that start a new unit of work: implementer, review, acceptance-test, spec-gate, designer, planner, ticket, docs, debugger (with or without the `code-factory:` prefix). Every other `subagent_type` (suite, tech-lead, babysitter, rebase, research, discovery, retro, and anything not a code-factory agent, such as the agents a skill launches) is always allowed, so a Batch gate that began under the cap finishes and no ending-unsafe point is cut. The header states the contract (stdin, stdout, exit codes, the agent set, and what is deliberately not enforced: the `batch-gate` and `babysit` first launches by suite, tech-lead, and babysitter).
- The over-cap measurement reuses `scripts/pass-context.sh check <unit>` (any unit) rather than recomputing tokens, so the stream path, the token sum, the off rule, and the `.cap` marker write stay in one place. On exit 3 the hook prints a `PreToolUse` deny decision whose reason tells the manager to launch nothing more, log `cap: context <tokens> of <cap>`, and end through the Final summary with terminal condition **context cap**. Any other outcome (exit 0, `off`, exit 1 or 2, unparseable stdin, a missing field) allows the launch, so a broken hook never blocks a pass.
- In `scripts/drive-loop.sh`, give every pass session (`run_claude`) a `--settings` value that registers the hook (matcher covering the `Agent` tool, command `bash` on `$plugin_root/scripts/agent-cap-guard.sh`) in addition to the existing `enabledPlugins` map, as one JSON value. The hook is active only in loop passes by construction, since only the loop passes it. Today `--settings` is passed only when another plugin is enabled; it is now always passed. Update the header comment of `drive-loop.sh` that lists the session flags (the "Every session starts in run_claude" sentence, which says `--settings` only disables other plugins).
- (respec 2) The hook goes only on `run_claude`'s command line. The script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` (`driver_args`, built today from the same `settings_args` array) keeps exactly today's value: a `--settings` flag only when another plugin is enabled, carrying the `enabledPlugins` map alone, and no hook. The `drive-loop.sh` header's Pass driver paragraph says `CODE_FACTORY_DRIVE_CLAUDE_ARGS` is "the plugin, MCP, and settings flags run_claude gives a session"; that stops being true once the session's `--settings` carries the hook, so Scope fixes that sentence to describe what the driver gets.
- Docs made untrue: `commands/manage.md` "Context cap checkpoints" says nothing enforces the check (it reads as the only mechanism); add that a loop session also has a launch hook that denies a start-of-unit launch over the cap, without changing the checkpoint rules. `docs/guide.md` paragraph on the context cap (the "before each new unit of work it checks its context" sentence) gets the same statement.
- Tests: new `tests/acceptance/test_agent_cap_guard.py` (ScratchCase, script run as a subprocess, per the `tests/acceptance/test_pass_context.py` shape). Existing tests that pin the `run_claude` `--settings` value (example: `SessionLaunchTest.test_session_flags_and_env` in `tests/acceptance/test_drive_loop.py`) get the new expected value, and the `PLUGIN_LIST_CASES` comment in that file that reads the column as "None: no --settings" is corrected for the session. (respec 2) One allowed edit outside those: the driver-args test (`test_driver_env_and_claude_args` in `tests/acceptance/test_drive_loop.py`, over `PLUGIN_LIST_CASES`) keeps its expected driver args (`want`) unchanged, and its comparison of the driver args with the session argv (`assertEqual(args, argv)`) is adjusted to compare against the session's flags with the hook registration removed from `--settings` (so a session whose `--settings` holds only the hook matches a driver with no `--settings`). ENG-187 depends on this ticket and inherits that edit. Any other test keeps its assertion. The implementer lists every test it edits.

**Out of scope:** making a drive pass visible in the prompt (changing the `drive once` prompt, or having the manager read `CODE_FACTORY_DRIVE_PASS`), and the background-agent launches of issue #240; a checkpoint after one Batch gate's merge and Rebases (issue #241 ask 4, a design change); the script driver (`run_driver`, `scripts/run-pass.py`, `CODE_FACTORY_DRIVE_CLAUDE_ARGS`), which this ticket deliberately leaves unenforced: each agent there is its own top-level `claude -p` session with no `Agent` tool call to intercept and no cap env exported, so driver enforcement is a separate design filed as its own backlog item; enforcing the cap at `babysit` and at a Batch gate's first launch; an `Agent`-launch hook for interactive sessions; changes to `pass-context.sh` units or output.

## Diagrams

```mermaid
flowchart LR
  Loop[drive-loop.sh] -- "--settings: PreToolUse hook, env stream and cap" --> Session[claude -p pass]
  Session -- "Agent launch: stdin JSON" --> Guard[agent-cap-guard.sh]
  Guard -- "check" --> PC[pass-context.sh]
  PC -- "ok / over, writes stream.cap marker" --> Guard
  Guard -- "allow, or deny with reason" --> Session
  PC -. ".cap marker read after the pass" .-> Loop
```

## Acceptance criteria

- [ ] Regression test (fails at the base, where `scripts/agent-cap-guard.sh` does not exist): with a synthetic stream whose last top-level context is over the cap, the hook denies a launch of each start-of-unit agent (a table over the agent set, also with the `code-factory:` prefix), and prints a deny decision whose reason names the **context cap** ending; the `.cap` marker exists afterwards.
- [ ] With the same over-cap stream, launches of suite, tech-lead, babysitter, rebase, research, and a non-code-factory `subagent_type` are allowed (no deny output). A test fails if the hook denies by "any launch over the cap" instead of by agent.
- [ ] Below the cap, and with the cap off (`CODE_FACTORY_DRIVE_CONTEXT_CAP` 0 or unset, or `CODE_FACTORY_DRIVE_STREAM` unset), every agent is allowed; a context exactly at the cap is denied for a start-of-unit agent, matching `pass-context.sh`.
- [ ] Fail open: an unreadable stream, empty or non-JSON stdin, a payload without `tool_input.subagent_type`, and an invalid cap value each allow the launch and never print a deny decision.
- [ ] Sub-agent events in the stream do not count toward the context the hook compares (a stream whose sub-agent event is over the cap but whose last top-level event is under it allows the launch).
- [ ] (respec 1) `scripts/drive-loop.sh` passes every session a `--settings` JSON that registers the hook for the `Agent` tool with the plugin's script path, also when no other plugin is enabled, and still carries the `enabledPlugins` map when other plugins are enabled in `run_claude`. A drive-loop test fails if it is missing.
- [ ] (respec 2) The script driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` carries no hook and keeps its base value for every plugin-list case (a `--settings` flag only when another plugin is enabled, holding only the `enabledPlugins` map); the driver-args test's expected value is unchanged and fails if the hook leaks into the driver args, and its session comparison passes only when the session's flags, with the hook registration removed, equal the driver args.
- [ ] (respec 2) Existing tests that pin the `run_claude` `--settings` value get the new expected value; the only other assertion edited is the driver-args test's session comparison named in Scope. `commands.lint` and `commands.acceptance` pass.
- [ ] The docs named in Scope state that the launch hook backs the checkpoints; no doc claims the cap is enforced only by the manager's own check.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: owner answered Q181 (option B) that the script driver is a separate design; Scope and criterion 6 still required driver args, and Docs and Tests bullets ran together.
- Changed: dropped `CODE_FACTORY_DRIVE_CLAUDE_ARGS` from Scope and criteria (respec 1), added the driver to Out of scope with the reason, split the bullets.
- Existing branch work: none (no branch yet).

## Re-spec 2 - 2026-11-29

- Underspecified: Scope never said whether the driver's `CODE_FACTORY_DRIVE_CLAUDE_ARGS` (built from the same `settings_args` as `run_claude`) picks up the hook, and the driver-args test's session-argv equality breaks once only the session carries it; the "no other test edited" criterion could not hold.
- Changed: Scope states the hook is on `run_claude` only and `driver_args` keeps its base value, fixes the header's Pass driver sentence, and names the driver-args test's session comparison as the one allowed extra edit (owned here, inherited by ENG-187); new driver-args criterion and the existing-tests criterion reworded (respec 2).
- Existing branch work: none (no branch yet).

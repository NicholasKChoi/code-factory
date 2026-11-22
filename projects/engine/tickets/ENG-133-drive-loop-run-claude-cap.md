# ENG-133: Launch drive-loop sessions through run_claude with plugin-only flags and a context cap

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/drive-loop.sh`; the change adds no PR open, un-draft, or merge step); Rules agree across agents (`commands/manage.md` Fresh-session loop gains the plugin-only and cap statements, which must agree with the checkpoint rule and the `context cap` terminal condition ENG-131 adds to the same file); Plugin paths stay portable (`commands/manage.md` names no plugin file by absolute path)
- **Unverified assumptions**: `claude plugin list --json` prints a JSON array of objects with `id` and `enabled`, and a code-factory install has an `id` starting `code-factory@` (the parse from base `9920532` relies on it; the test stub fakes it); `--settings '{"enabledPlugins":{"<id>":false}}'` disables a user-scope or synced plugin for that session; `--strict-mcp-config` with `--mcp-config '{"mcpServers":{}}'`, or `ENABLE_CLAUDEAI_MCP_SERVERS=false`, keeps claude.ai connectors out of the session; the stream-json `init` event carries `plugins[*].name` and `plugins[*].source` (builtins as `cc-plugin-*@builtin`, which `plugin list --json` does not report and `--settings` cannot disable) and `mcp_servers[*].name` (seen in `~/.local/state/code-factory/drive-81c9f98dadbd36f9.out`); top-level assistant events carry `parent_tool_use_id` JSON `null` and `message.usage` with `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, sub-agent events a tool-use id string; the stream file is written per event while the session runs, so a `pass-context.sh check <unit>` from inside the session sees the current turn; the Bash tool in a `claude -p` session inherits the session env (already relied on for `CODE_FACTORY_DRIVE_PASS`)
- **LOC estimate**: 135 (`scripts/drive-loop.sh` about 120: header comment, cap validation, `run_claude`, `settings_args` from the existing parse, `summarize` extras and peak, marker remove and read, the `capped` counter and its stop, the `cap:` and `issue:` lines; `commands/manage.md` Fresh-session loop about 7; `docs/guide.md` drive-loop paragraph about 7; tests and CHANGELOG excluded)
- **Depends on**: ENG-131
- **On merge**: none
- **Source**: MILESTONES.md M3.1 (plugin-only passes; ends a capped pass and logs the hit); design/M3.md C1, C2, Behavior rules "session launch" and "cap" rows, Decisions (default cap 120000); plan M3 outline B, design questions 3, 4, 5 (proposed answers adopted); GitHub issue #153

## Context

Every drive-loop pass re-reads whatever MCP servers and plugins the user has loaded, and its context grows without bound (GitHub issue #153). Base `9920532` already disables other enabled plugins with `--settings` and adds `--strict-mcp-config`; this ticket moves every session launch into one `run_claude` function that also passes an empty MCP config and `ENABLE_CLAUDEAI_MCP_SERVERS=false`, checks the `init` event for anything that still loaded, exports the context cap and stream path that ENG-131's `pass-context.sh check` reads, and turns the cap marker that check writes into a logged, counted cap hit that the next pass resumes from.

## Scope

1. **`scripts/drive-loop.sh`**, edited in place (design C1, C2, Behavior rules "session launch" and "cap"):
   - **Cap validation**, after option parsing and before the loop flock, so a bad value takes no lock and writes no log: `CODE_FACTORY_DRIVE_CONTEXT_CAP` unset or empty gives the default `120000` (empty is treated as unset, like the script's other `CODE_FACTORY_DRIVE_*` knobs); `0` turns the cap off; a decimal integer of at least `100000` is that cap; any other value (`1` to `99999`, negative, non-integer) prints `drive-loop.sh: CODE_FACTORY_DRIVE_CONTEXT_CAP must be 0 or at least 100000: <v>` on stderr and exits 2. The validated value is the one variable later code reads (design Extension points).
   - **Header line**: `# drive loop: <slug> (model <m>, plugin <path|installed>, context cap <n|off>)`, `off` for `0`.
   - **Plugin parse** (design question 4): keep the base's single `"$claude" plugin list --json` parse (no second call) and its "omit `--settings` when the disable map is empty" rule. Build `settings_args` (`--settings` and the map JSON, or empty) from it, and take `--strict-mcp-config` out of `plugin_args`, so `plugin_args` holds only `--plugin-dir <root>` or nothing and the header's `plugin` field is computed from it alone. When the call fails or prints non-JSON, `settings_args` is empty and `plugin_args` is `--plugin-dir <root>`, as today.
   - **`run_claude <prompt>`** (design C1): the one function that starts a claude session. It runs `"$claude" -p "<prompt>" --model "$model" "${plugin_args[@]}" --strict-mcp-config --mcp-config '{"mcpServers":{}}' "${settings_args[@]}" --output-format stream-json --verbose`, stdout and stderr to `$stream`, with `CODE_FACTORY_DRIVE_PASS=1`, `CODE_FACTORY_DRIVE_STREAM="$stream"`, `CODE_FACTORY_DRIVE_CONTEXT_CAP=<validated cap, 0 when off>`, and `ENABLE_CLAUDEAI_MCP_SERVERS=false` set for that command only, and sets `rc`. The pass loop's launch calls it with `/code-factory:manage <slug> drive once[ lean]`. The loop-start discovery session (a later M3 ticket) will call it too, so the per-session steps below (marker removal included) are written so a second caller gets them by calling `run_claude`.
   - **Cap marker** `<stream>.cap` (`$stream` is `drive-<key>.out` under the per-user state dir):
     - Before each session: when the path exists and is not a regular file (a directory, a FIFO, or a symlink, which is never followed), log `issue: cap marker <path> is not a regular file; cap not read`, leave the path in place, and treat the cap as not hit for that session. Otherwise `rm -f` it, so a marker from an earlier session or run never counts.
     - After the session: a marker that is a regular file and not a symlink is a cap hit, unless the check before the session found the path not a regular file (then the cap is not hit for that session). The `cap:` line takes `<tokens>` and `<cap>` from its content (`<tokens> <cap>`, written by the new `scripts/pass-context.sh` from ENG-131); a marker whose content is not two integers still counts as a hit, and the line then shows the pass's `context=` peak and the loop's cap.
   - **`summarize`** gains, in the existing one-pass read of the stream:
     - `context=<peak|->` on the pass line, after `turns=` and before `error=`, so the line reads `pass <n>: <status> changed=<yes|no> total=<shown> session=<id> cost=<c> turns=<t> context=<peak|->[ error=<why>] | <headline>`. Context of an event is `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` of `message.usage` on a `type` `assistant` event whose `parent_tool_use_id` is null, an absent field 0 (the same definition the new `scripts/pass-context.sh` uses); the peak is the largest over the session; `-` when no such event carries a usage object. Sub-agent events never count. Malformed lines and fields are skipped as `summarize` already skips them.
     - From the `init` event: `extra_plugins`, the `plugins[*].name` values other than `code-factory`, skipping every entry whose `source` ends in `@builtin` (design question 3; a synced or marketplace plugin still counts); `mcp`, the `mcp_servers[*].name` values. An absent or non-list field is an empty list; a non-object entry or non-string name is skipped. No `init` event: both empty.
     - How `summarize` hands these to the shell is the implementer's choice; the pass line keeps every existing field and its order.
   - **After each session**, logged after the `pass <n>:` line:
     - Either extras list non-empty: one `issue: pass <n> loaded more than code-factory: plugins <names|none>; mcp <names|none>` line, naming every extra. The pass status and control flow do not change.
     - Cap hit after an ok pass: log `cap: pass <n> ended at context <tokens> (cap <cap>)` and set `changed=yes` before the pass line is printed and before the forced-pick skip branch, as the unfinished-agent rule does. A new counter `capped`: incremented when the fingerprint did not move during that pass, reset to 0 when it did. Whether the fingerprint moved is computed from the fingerprint comparison alone and kept in its own variable, before either override of `changed` (the unfinished-agent rule and the cap rule both force `changed=yes`), so `capped` never reads `changed`; at `capped >= 2` log `stopped: two passes in a row hit the context cap without changing state`, status 1, and leave the loop through its normal end (total, `ended`, log path on stdout). Any ok pass without a cap hit resets `capped` to 0.
     - Cap hit after a failed pass (error, no result, noplugin, usage limit): log the `cap:` line only; the failure, retry, and usage-limit handling run unchanged, and `capped` is not changed by that pass.
     - No cap hit, cap on, and peak at or above the cap: log `issue: pass <n> passed the context cap (<peak> >= <cap>) without stopping at a checkpoint`. No line when the cap is off or the peak is `-`. Control flow unchanged.
     - Cap passes count toward `CODE_FACTORY_DRIVE_MAX` like any pass.
   - **Header comment**: states the cap env (default, `0` off, floor, exit 2 on a bad value), the session flags and env `run_claude` sets, the marker and what the loop does with it (cap line, counts as changed, two unchanged cap passes in a row stop with exit 1), the `context=` field, and the two `issue:` lines. Replace the base's sentence about `--strict-mcp-config` and `--settings` rather than adding a second one.
2. **`tests/acceptance/test_drive_loop.py`** (exemplar shape: the file's existing tables and `DriveLoopTest.drive` helper):
   - The `STUB` claude gains, per step or per case: recording its argv and the four `run_claude` env values to a file; a configurable `plugin list --json` output (for example one enabled foreign plugin, one disabled foreign plugin, and an enabled `code-factory@x`); `init` `plugins` and `mcp_servers` lists; top-level and sub-agent assistant usage events; and an option that, after printing the usage events with `flush=True`, runs `bash <PLUGIN_ROOT>/scripts/pass-context.sh check gate` (any valid unit; the script exits 2 with usage when the unit is missing) as a subprocess with its inherited env (design question 5), so the env path from the loop to the check is tested end to end. The stub also needs an option to write arbitrary content to the marker path itself (not through the check), for the malformed-marker case. These are examples of what the cases below need; the implementer shapes the stub. The order of the `cap:` and `issue:` lines after one pass is not specified; tests assert their presence, not their order.
   - Existing tests: the search for the pass line, the header line, the stub's `plugin list` output, and `--strict-mcp-config` found only regexes on single fields (`total=`, `changed=`, ` pass 1: ok `) and no test that pins the whole pass line, the header, or the argv. Every existing test keeps its assertions; one whose stub output the change makes it depend on (for example the default `plugin list` output `[]`) keeps that setting in its setup.
3. **`commands/manage.md` Fresh-session loop**: statements made incomplete: that the loop logs each pass's session, cost, running total, and headline (it now also logs the context peak); that it stops after a pass that changes nothing (a pass that ended at the cap counts as changed, and two such passes in a row with no state change stop the loop with exit 1); and the paragraph has no statement that a pass loads only code-factory (no MCP servers, every other plugin disabled, an `issue:` line when the `init` event shows more) or that the loop exports the cap, default `120000`, `0` off, set by `CODE_FACTORY_DRIVE_CONTEXT_CAP`. The checkpoint rule and the `context cap` terminal condition are ENG-131's; this paragraph points at them rather than restating them.
4. **`docs/guide.md`**, the drive-loop paragraph (the one starting "To keep a project moving without a terminal"; owned here, ENG-131 left it): statements made incomplete: that the loop runs passes "until one changes nothing" (a cap pass counts as changed; two unchanged cap passes in a row stop it), that the log records each pass's cost and the loop total (also its context peak and `cap:` lines), and it has no statement of the plugin-only launch or of the context cap, its default, `0` to turn it off, and that a pass at the cap ends cleanly at a checkpoint and the next pass resumes from files. Docs describe the rule, not measured token counts.
5. **`CHANGELOG.md`** `## Unreleased`: the base already has the entry for `9920532`'s `--strict-mcp-config` and `--settings` change; extend or replace it so the section states what the branch does (empty MCP config, connectors off, the `init` check, the cap and its default, the `context=` field) and no clause the branch does not.

**Out of scope:** `scripts/pass-context.sh`, the manager's checkpoints, the `context cap` terminal condition, the allow rules, and `tests/acceptance/fixture.py` `REMOVED_VARS` (all ENG-131); the loop-start discovery session, its `discovery:` line, its `cap:` and `issue:` lines with `discovery` in place of `pass <n>`, and `stopped: discovery session failed (noplugin)` (the later M3 ticket for outline C, which calls `run_claude`); `next.sh`; killing a session at the cap; a `REPO.md` field for the cap and any migration (no `REPO.md` field, state file format, or state dir layout changes); `bot/run.py` (its `load_env` already set-defaults any `discord.env` key, so an owner can set the cap there with no code change); `scripts/control.py` (it counts only `HH:MM pass <n>: ` lines, and the new lines are not of that form).

Overlap with tickets in flight (rebase onto whichever merges first; none changes what this ticket's lines decide):
- ENG-131 (dependency, `integrated`): `commands/manage.md` (Files drive-pass paragraph, Mode `drive` Terminal conditions, Run log), `docs/guide.md` flow table `LOOP` row, `CHANGELOG.md`. This ticket edits other sections of both files.
- ENG-123 (`in_progress`): `commands/manage.md` Rebases, `docs/guide.md` flow table and agents table, `CHANGELOG.md`.
- ENG-128 (`in_progress`): `commands/manage.md` Mode `drive` Handoffs and Question board, `docs/guide.md` "Answering questions from Discord" (the section holding the drive-loop paragraph; a different paragraph), `CHANGELOG.md`.
- ENG-129 (`in_progress`) and ENG-130 (`needs_spec`): `CHANGELOG.md` only.
- No in-flight ticket touches `scripts/drive-loop.sh` or `tests/acceptance/test_drive_loop.py`; the later M3 tickets for outlines C and D build on this one.

## Diagrams

The change alters the drive loop's control flow (a core control loop) and crosses `drive-loop.sh`, the claude session, and `pass-context.sh`.

```mermaid
flowchart TD
  subgraph read
    V["validate CODE_FACTORY_DRIVE_CONTEXT_CAP (exit 2 before any lock)"] --> PL["plugin list --json, parsed once: plugin_args, settings_args"]
    PL --> N["next.sh pick"]
  end
  subgraph act
    N --> RM{"stream.cap exists?"}
    RM -->|"regular file"| DEL["rm -f marker"]
    RM -->|"not a regular file"| NI["issue: cap marker ... not a regular file; cap not hit"]
    DEL --> RC["run_claude: strict MCP, empty mcp-config, settings_args, env STREAM / CAP / DRIVE_PASS / no claude.ai MCP"]
    NI --> RC
    RC -->|"stream, written live"| S[("drive-key.out")]
    RC --> M["manager pass"]
    M -->|"pass-context.sh check"| PC["pass-context.sh (ENG-131)"]
    PC -->|"over: tokens cap"| K[("drive-key.out.cap")]
  end
  subgraph record
    S --> SU["summarize: status, cost, context peak, extra_plugins, mcp"]
    K --> H{"cap hit?"}
    SU --> H
    H -->|"ok pass, hit"| C1["changed=yes; cap: line; capped += 1 if fingerprint unchanged else 0"]
    H -->|"failed pass, hit"| C2["cap: line; failure handling unchanged"]
    H -->|"no hit, peak >= cap"| C3["issue: passed the context cap"]
    H -->|"no hit"| C4["capped = 0 on an ok pass"]
    C1 -->|"capped >= 2"| STOP["stopped: two passes in a row hit the context cap; exit 1"]
    SU -->|"extras"| EX["issue: loaded more than code-factory"]
    C1 --> N
    C4 --> N
  end
```

## Acceptance criteria

- [ ] A pass's recorded argv holds `--strict-mcp-config`, `--mcp-config` whose value parses to an object with an empty `mcpServers`, and a `--settings` whose `enabledPlugins` maps the one enabled foreign plugin from the stub's `plugin list --json` to `false` and names neither the disabled foreign plugin nor the `code-factory@x` entry; the recorded env has `ENABLE_CLAUDEAI_MCP_SERVERS=false`, `CODE_FACTORY_DRIVE_PASS=1`, and `CODE_FACTORY_DRIVE_STREAM` equal to the loop's stream path. A test fails if any flag or env value is missing or the map lists `code-factory@`.
- [ ] When `plugin list --json` lists no enabled foreign plugin, the argv has no `--settings`; when it fails or prints non-JSON, the argv has `--plugin-dir <plugin root>` and no `--settings`, and the pass still runs. With `code-factory@x` enabled the argv has no `--plugin-dir` and the header says `plugin installed`; `--strict-mcp-config` is present in every case.
- [ ] Cap validation: unset and empty give header `context cap 120000` and session env cap `120000`; `0` gives header `context cap off` and session env `0`; `100000` is accepted. `99999`, a negative value, and a non-integer each exit 2 with no stub call, no `reports/drive-*.md` written, and the project's manager lock free afterwards. A test fails if the floor is checked as strictly greater, or if validation runs after a lock is taken.
- [ ] End to end through the real `pass-context.sh`: a pass whose stub prints a top-level usage event at or above the cap and runs the check logs `cap: pass 1 ended at context <tokens> (cap <cap>)` with the event's tokens and the cap, shows `changed=yes` on its pass line though the fingerprint did not move, and the loop runs pass 2. A test fails if the loop ignores the marker, or if the session env lacks the stream path or the cap (the check then prints `off` and writes no marker).
- [ ] Two ok cap passes in a row with no state change stop the loop with `stopped: two passes in a row hit the context cap without changing state` and exit 1; a cap pass that changes state between them, or an ok pass with no cap hit between them, resets the count so the loop does not stop there. Two ok cap passes in a row with no fingerprint move, each of which also leaves an unfinished background agent (so the unfinished-agent rule forces `changed=yes` too), still stop the loop with that line. A test fails if `capped` counts cap passes regardless of the fingerprint, is not reset by a non-cap pass, or is computed from `changed` after either override. (respec 1)
- [ ] A cap pass under a `forced: yes` pick logs no `skipped next.sh pick` line (changed is set before the skip branch); a test fails if the cap's `changed=yes` is applied after that branch.
- [ ] A failed pass that leaves a marker logs the `cap:` line and then the same retry-and-stop outcome (exit code, passes run, `stopped:` line) as the same steps without the marker.
- [ ] A marker left before the session (by an earlier run, with the stub not running the check) produces no `cap:` line; a test fails if the loop does not remove it before the session. A marker path that is a directory, a symlink to a regular file whose content is `<tokens> <cap>`, or a FIFO (the loop run under a timeout) each produces the `issue: cap marker <path> is not a regular file; cap not read` line, no `cap:` line, and the path still present after the loop; for the symlink the target file and its content are unchanged. A test fails if the loop follows the symlink (reads it as a hit or deletes through it) or blocks reading the FIFO. (respec 1)
- [ ] A pass that ends with a regular-file marker whose content is not two integers (written by the stub directly, not by the check) logs `cap: pass <n> ended at context <peak> (cap <cap>)` with the pass's `context=` peak and the loop's cap, and its pass line shows `changed=yes`. A test fails if a malformed marker is ignored, aborts the loop, or prints its raw content in the `cap:` line. (respec 1)
- [ ] With the cap on, a pass whose top-level peak is at or above the cap but which leaves no marker logs `issue: pass <n> passed the context cap (<peak> >= <cap>) without stopping at a checkpoint`, and its `changed=` follows the fingerprint; with the cap `0` the same stream logs no such line, and `pass-context.sh` writes no marker.
- [ ] `context=` on the pass line is the largest top-level context in the stream, not the last event's and not a larger sub-agent event's, summing the three input fields with an absent field as 0 and without output tokens; a pass with no usage event shows `context=-`. A test fails if the peak takes the last event, includes a sub-agent event, or adds output tokens.
- [ ] An `init` event listing `code-factory`, a `@builtin` plugin, a foreign marketplace plugin, and an MCP server gives exactly one `issue: pass <n> loaded more than code-factory: ...` line naming the foreign plugin and the MCP server and not `code-factory` or the builtin; the pass status and the loop's outcome match the same steps without extras. An `init` with only `code-factory` and builtins, or no `init` event, gives no such line. A test fails if builtins count as extras, or if extras change the control flow.
- [ ] Every existing test in `tests/acceptance/test_drive_loop.py` keeps its assertions, and the implementer lists any test whose setup it edited.
- [ ] `commands/manage.md` Fresh-session loop and the `docs/guide.md` drive-loop paragraph state the plugin-only launch, the cap env with its default and `0` off, that a cap pass counts as changed, and the stop after two unchanged cap passes; review checks every statement in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md` of what a drive-loop pass loads and when the loop stops agrees with the script.
- [ ] `CHANGELOG.md` `## Unreleased` describes the branch's change and no clause it does not do.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the stub's check command lacked the unit `pass-context.sh` requires; the symlink, FIFO, and malformed-marker rules had no criterion; `capped` did not say it reads the fingerprint result rather than `changed`.
- Changed: Scope names `pass-context.sh check gate` and a stub option to write a raw marker, a symlink marker is never a hit, `capped` reads its own fingerprint variable; criteria for the `capped` count, non-regular markers, and a new malformed-marker criterion are tagged `(respec 1)`; ENG-131 marked integrated.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-22 (review, text)

Review ENG-133 (report `reports/ENG-133-review-6.md`) bounced tip bac6a33. Every other criterion passed.

Findings:
- `commands/manage.md:1139-1141` says the init lists nothing but code-factory, but builtin plugins always load (`drive-loop.sh:241-242` skips `@builtin`); contract (text).
- `docs/guide.md:415-416` says every other plugin is disabled, false for builtins; contract (text).

Required fixes:
- [x] (text) In `commands/manage.md` replace "A pass loads only code-factory: no MCP servers (claude.ai connectors included) and every other enabled plugin disabled; the loop logs an `issue:` line when the session's `init` event still lists more." with "A pass loads only code-factory and Claude Code's builtin plugins: no MCP servers (claude.ai connectors included) and every other enabled plugin disabled; the loop logs an `issue:` line when the session's `init` event still lists another plugin (builtins aside) or an MCP server." Re-wrap the paragraph at its usual width.
- [x] (text) In `docs/guide.md` replace "Each pass loads only code-factory: no MCP servers or claude.ai connectors, and every other plugin disabled for that session." with "Each pass loads only code-factory and Claude Code's builtin plugins: no MCP servers or claude.ai connectors, and every other plugin disabled for that session."

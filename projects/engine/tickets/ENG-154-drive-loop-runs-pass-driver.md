# ENG-154: Run the pass driver from drive-loop.sh for `run` picks under `passDriver: script`

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: State upgrades are never skipped (new REPO.md field, `templates/REPO.md`, `migrations/011-pass-driver.md`); Merging stays gated (`scripts/**`: the loop now starts a process that launches tech-lead; it opens nothing itself); Rules agree across agents (`commands/upgrade.md`, `commands/init.md` permission lists); Plugin paths stay portable (`commands/**` edits)
- **Unverified assumptions**: none
- **LOC estimate**: 110 (`scripts/drive-loop.sh`: field read at start, driver branch and its result handling in the pass loop, header ~80; `scripts/allow.sh` rule and header ~3; `migrations/011-pass-driver.md` ~15 prose; `templates/REPO.md` field ~3; `commands/upgrade.md` and `commands/init.md` list entries ~8)
- **Depends on**: ENG-150, ENG-152, ENG-153
- **On merge**: none
- **Source**: M4.4, M4.1 (`agent:` log lines), M4.3 (exit 10 falls back to a session); design/M4.md "REPO.md field", "Log lines", "run-pass.py CLI"; plans/M4.md outline E and Design questions 2, 3, 5, 7

## Context

M4 replaces the manager session of a `run` pass with `scripts/run-pass.py`, but nothing starts it yet: `drive-loop.sh` runs every pass as a `/code-factory:manage <slug> drive once` session through `run_claude`. This ticket adds the opt-in REPO.md field `passDriver: session | script` (default `session`), and under `script` makes the loop run the driver for `pick: run` passes, log its per-agent sessions, and fall back to the usual session in the same pass on exit 10. Merging is inert: with the default, every pass runs exactly as today.

## Scope

All behavior lands in `scripts/drive-loop.sh`'s pass loop (the `for ((n = 1; ...))` loop, beside the `run_claude "/code-factory:manage $slug drive once..."` call). The driver's CLI, stdout and exits are ENG-152's end state (design "run-pass.py CLI" plus plan Design questions 2, 3, 5): `run-pass.py <PROJECT_DIR>`; stdout zero or more `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines, then `result: ok|needs-manager|error`, `changed: yes|no`, `cost: <usd>`, `headline: <text>`, `reason: <text>` (needs-manager and error), and `limit: <epoch|unknown>` on a usage-limit stop; exits 0 ok, 10 needs-manager, 2 usage, 1 error.

1. **Field.** `drive-loop.sh` reads `passDriver` once, at loop start, from the factory's `REPO.md` frontmatter (`$factory/REPO.md`; a trailing `# comment` and surrounding whitespace stripped, as `scripts/state-version.sh` reads `stateVersion`). Only the value `script` turns the driver on; a missing file, a missing field, `session`, or any other value means sessions. A change to REPO.md while the loop runs does not switch it mid-loop. The loop header states the field, the driver branch, and the rules below.
2. **When the driver runs.** A pass runs the driver instead of a session when the field is `script`, the loop is not `--lean`, and `next.sh`'s `pick:` line is `run`. Every other pick, every `--lean` pass, and the loop-start discovery session (`discover_at_start`) run sessions as today. The `wait`/`drained` no-session branch is unchanged and comes first.
3. **Driver call.** `python3 "$plugin_root/scripts/run-pass.py" "$project"`, from the code repo like a session (the loop already `cd`s there), with:
   - `CODE_FACTORY_DRIVE_PASS=1` and the loop's exported `CODE_FACTORY_LOCK_OWNER`, so the driver runs under the loop's manager lock (design "Environment");
   - `ENABLE_CLAUDEAI_MCP_SERVERS=false`;
   - `CODE_FACTORY_DRIVE_CLAUDE_ARGS`: a JSON array of exactly the plugin, MCP and settings flags `run_claude` gives a session in the same loop (`plugin_args`, `--strict-mcp-config --mcp-config '{"mcpServers":{}}'`, `settings_args`), not `-p`, `--model`, `--output-format` or `--verbose`. Set for the driver call only; sessions do not get it. No `--model` and no `--max-parallel` are passed (the driver picks models per agent and defaults the cap).
   - The loop's lock descriptor closed for the call (`9>&-`, as `run_claude` does), so neither the driver nor any session it starts holds the loop's flock.
   - Its stdout and stderr go to the loop's per-pass output file (`$stream`, under the per-user state dir), which the loop parses line by line for the prefixes above. The output stays there for inspection after a failed pass, as a session's does.
4. **Logging an ok or error driver pass.**
   - Each `agent:` line, in the driver's order, is written to the drive log as `HH:MM agent: ...` (the line verbatim after the time) before that pass's pass line.
   - The pass line keeps the session pass line's form and fields, with `session=driver`, `cost=` the driver's `cost:` (`-` when missing or not a finite number, as `summarize` treats a session cost), `-` for the fields a driver has no value for (`turns`, `context`), `error=` with the driver's `reason:` on an error, and the driver's `headline:` after ` | `. The cost is added to the running total through `add_cost`.
   - `changed=` comes from the loop's `fingerprint` before and after the pass, as for a session; the driver's `changed:` value does not decide it (Design question 7).
   - The stream checks that read a session's JSON do not run for a driver pass: context peak and its cap `issue:`, the cap marker (`cap_hit`), extra plugins or MCP servers, and unfinished background agents. A cap marker left by an earlier session pass does not make a driver pass capped.
5. **Result handling.** The driver's exit code decides:
   - 0: an ok pass; the existing ok-pass rules (forced-pick skip and rerun, cap counter reset, `changed=no` ends the loop unless a rerun is queued) apply unchanged.
   - 10: the loop writes the driver's `agent:` lines (work done before a handoff), then one line that is not a `pass <n>:`, `discovery:` or `agent:` line, naming the driver's `reason:` and cost, adds that cost to the total, and runs the usual `drive once` session through `run_claude` as the same pass number. That session's pass line, `changed=` (against the fingerprint taken before the driver ran), and every existing session rule then decide the pass.
   - 1 with `reason: usage-limit`: the existing usage-limit wait (at most 3 in a row, capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`, not counted toward the pass cap, `touch "$rerun"`, pass redone), with the reset taken from `limit:`: an epoch in the future is the reset time; `unknown`, a missing line, or an epoch not in the future waits as an unparseable reset does in `limit_reset` (an hour from now).
   - Any other exit (1, 2, a crash, a signal): a failed pass under the existing rule (retried once after `CODE_FACTORY_DRIVE_RETRY_WAIT`, the loop stops with exit 1 on a second failure in a row).
6. **Template and migration.** `templates/REPO.md` gains the top-level field `passDriver: session` with a comment stating both values, the default, and that `script` runs `run-pass.py` for `run` passes of a non-lean drive loop; its `stateVersion` goes to 11. New `migrations/011-pass-driver.md` (`required: no`, `unattended: yes` within its first five lines, as `migrations/009-max-open-questions.md`) inserts the field with its comment lines copied from the template into `$FACTORY_DIR/REPO.md` when absent, at the template's position, keeps an existing `passDriver` line as it is, and changes no other line. `commands/init.md` copies the template and needs no field guidance (the default is right for a new repo).
7. **Permissions.** `scripts/allow.sh` adds `Bash(python3 $scripts/run-pass.py *)` to the always-allowed rules (no flag), and its header names it, so an interactive or session call of the driver does not stop for approval; the drive loop calls it directly and needs no rule. Every statement of the no-flag rule set is updated to match: `commands/upgrade.md` Permissions check (the always-looked-up list, the "none for ..." no-flag list, and what a missing rule costs: an interactive call of the driver stops for approval) and `commands/init.md` Permissions (the base group list). The same three statements also gain `verdict.py`, whose always-allowed rule `Bash(python3 $scripts/verdict.py *)` the plan assigns to ENG-151; when this ticket's base has no such rule in `allow.sh`, add it here too (always allowed, named in the header).
8. **Tests.** `tests/acceptance/test_drive_loop.py` adds a new driver stub: a `run-pass.py` that records its argv, the env keys of Scope 3, and its open descriptors, then prints canned stdout and exits with a canned code (for example through a plugin-root fixture that copies `scripts/` to a temp root and replaces `run-pass.py`, since the loop takes `plugin_root` from its own path). The scratch `REPO.md` gets `passDriver: script` for the driver cases. Existing tests: the fixture writes `templates/REPO.md`, so with the default `session` every existing test keeps its expected values and assertions; none is edited except to share helpers. `tests/acceptance/test_task_clones_migration.py` (template `stateVersion` equals the highest migration) passes with 011 and 11 unchanged.
9. **Docs and changelog.** `CHANGELOG.md` `## Unreleased` entry. The search for docs this makes untrue found `scripts/drive-loop.sh`'s header (every pass is a session; fixed here) and `docs/guide.md` (its drive-loop paragraph and Flow table `LOOP` row say each pass is a `claude -p` session). With the default `session` the guide stays true; the opt-in's guide text is ENG-155's (it depends on this ticket). No README section describes drive passes.

**Out of scope:** `run-pass.py` itself (ENG-152, ENG-153); `drive-cost.py` parsing of `agent:` lines and `session=driver` (ENG-156); manage.md Driver handoff and the guide (ENG-155); a driver for `--lean` loops or for picks other than `run` (design Extension points); the bot, which starts `drive-loop.sh` unchanged; switching this repo's REPO.md to `script` (an owner step after M4 merges).

## Diagrams

The pass loop of `drive-loop.sh` (core control loop), grouped into read, act, record:

```mermaid
flowchart TD
  subgraph read
    S[loop start: read passDriver once] --> P[next.sh pick]
    P -->|wait / drained| E0[log 'not run', end loop]
  end
  subgraph act
    P -->|run, passDriver script, not --lean| D[run-pass.py with CLAUDE_ARGS env, fd 9 closed]
    P -->|any other pick, session, or --lean| C[run_claude drive once]
    D -->|exit 10| L10[log agent: lines + driver needs-manager line] --> C
  end
  subgraph record
    D -->|exit 0| R0[log agent: lines, pass line session=driver]
    D -->|exit 1 reason usage-limit| RL[existing limit wait, redo pass]
    D -->|other exit| RF[failed pass: retry once, then stop]
    C --> RC[session pass line and existing rules]
    R0 --> F[changed= from fingerprint; existing ok-pass rules]
  end
```

## Acceptance criteria

- [ ] With `passDriver: script` and `pick: run` in a loop without `--lean`, the pass calls the driver with the project dir and starts no claude session; the drive log has the driver's `agent:` lines, each `HH:MM `-prefixed and in the driver's order, before a pass line with `session=driver`, the driver's cost and headline; and the running and final totals include the driver's cost. A test fails if a session runs for that pass or the `agent:` lines come after the pass line.
- [ ] `changed=` on a driver pass follows the fingerprint, not the driver's `changed:`: a driver that prints `changed: yes` and leaves the state alone logs `changed=no` and the loop ends, and one that prints `changed: no` but changes the graph logs `changed=yes` and the loop runs another pass. Each case fails if the driver's line is used.
- [ ] Driver exit 10 runs a `drive once` session as the same pass number: the drive log has the driver's `agent:` lines and a non-pass line naming its reason and cost, then exactly one pass line for that number (the session's), and the total includes both costs. A test fails if the session runs as the next pass number, or not at all.
- [ ] Driver exit 1 with `reason: usage-limit` goes through the usage-limit wait and redoes the pass without counting it toward the pass cap, for a future epoch and for `limit: unknown`; at most 3 such waits in a row. A test fails if it is treated as a failed pass (retry wait, then stop after two).
- [ ] Any other non-zero driver exit (exit 1 with another reason, exit 2) is a failed pass: retried once, and two in a row stop the loop with exit 1 and the queued-rerun marker set, as a failed session does.
- [ ] The driver call's env has `CODE_FACTORY_DRIVE_PASS=1`, the loop's `CODE_FACTORY_LOCK_OWNER`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, and `CODE_FACTORY_DRIVE_CLAUDE_ARGS` parsing to exactly the plugin, MCP and settings flags the loop gives a session, for each plugin-list case the session flag test covers (installed or not, foreign plugins or not, plugin list failing); a session started by the same loop has no `CODE_FACTORY_DRIVE_CLAUDE_ARGS`. A test fails if a flag is missing, extra, or the array is not valid JSON.
- [ ] A process the driver leaves running does not hold the loop's flock after the loop ends (the driver inherits no descriptor on the loop lock file). A test fails if the loop's lock descriptor reaches the driver.
- [ ] A cap marker left by an earlier session pass does not mark a following driver pass as capped: no `cap:` line for the driver pass and the capped-pass count is not raised. A test fails if `cap_hit` is read for a driver pass.
- [ ] The driver is never called with `passDriver: session`, with no `passDriver` field, with an unrecognized value, in a `--lean` loop, for the discovery session, or for a pick other than `run`; each case runs the usual session (or none, for `wait`/`drained`). A test fails for each case if the driver stub is called.
- [ ] `passDriver` is read once per loop: a driver run that sets the field to `session` during pass 1 does not stop pass 2 from running the driver. A test fails if the loop rereads the field per pass.
- [ ] `state-version.sh` on a REPO.md at `stateVersion` 10 lists migration 011 as `optional`, the migration file says `required: no` and `unattended: yes` in its first five lines, and `templates/REPO.md` has `stateVersion: 11` and a `passDriver: session` line; a test asserts the listing and the headers.
- [ ] `allow.sh` run with no flags adds a `python3 .../scripts/run-pass.py *` rule and a `python3 .../scripts/verdict.py *` rule; a test fails if either needs a flag or is missing.
- [ ] `commands/upgrade.md`'s always-looked-up list and no-flag list, and `commands/init.md`'s base permission group, name `run-pass.py` and `verdict.py`.
- [ ] Existing tests keep their assertions; the default `session` runs every pass as a session.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the field, the migration, and the driver branch.
- [ ] No INVARIANTS.md regressions

## Open questions

none

# ENG-154: Run the pass driver from drive-loop.sh for `run` picks under `passDriver: script`

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: State upgrades are never skipped (new REPO.md field, `templates/REPO.md`, `migrations/012-pass-driver.sh`); Merging stays gated (`scripts/**`: the loop now starts a process that launches tech-lead; it opens nothing itself); Rules agree across agents (`commands/upgrade.md`, `commands/init.md` permission lists); Plugin paths stay portable (`commands/**` edits)
- **Unverified assumptions**: none
- **LOC estimate**: 150 (`scripts/drive-loop.sh`: field read at start, driver branch and its result handling in the pass loop, header ~80; `migrations/012-pass-driver.sh` ~50; `scripts/allow.sh` rule and header ~2; `templates/REPO.md` field ~3; `commands/upgrade.md` and `commands/init.md` list entries ~6)
- **Depends on**: ENG-150, ENG-152, ENG-153
- **On merge**: none
- **Source**: M4.4, M4.1 (`agent:` log lines), M4.3 (exit 10 falls back to a session); design/M4.md "REPO.md field", "Log lines", "run-pass.py CLI", Owner decisions (g), (j); plans/M4.md outline E and Design questions 2, 3, 5, 7

## Context

M4 replaces the manager session of a `run` pass with `scripts/run-pass.py`, but nothing starts it yet: `drive-loop.sh` runs every pass as a `/code-factory:manage <slug> drive once` session through `run_claude`. This ticket adds the opt-in REPO.md field `passDriver: session | script` (default `session`), and under `script` makes the loop run the driver for `pick: run` passes, log its per-agent sessions, and fall back to the usual session in the same pass on exit 10. Merging is inert: with the default, every pass runs exactly as today.

## Scope

All loop behavior lands in `scripts/drive-loop.sh`'s pass loop (the `for ((n = 1; ...))` loop, beside the `run_claude "/code-factory:manage $slug drive once..."` call). The driver's CLI, stdout and exits are ENG-152's end state (design "run-pass.py CLI" plus plan Design questions 2, 3, 5): `run-pass.py <PROJECT_DIR>`; stdout zero or more `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines, then `result: ok|needs-manager|error`, `changed: yes|no`, `cost: <usd>`, `headline: <text>`, `reason: <text>` (needs-manager and error), and `limit: <epoch|unknown>` on a usage-limit stop; exits 0 ok, 10 needs-manager, 2 usage, 1 error (an uncaught exception also prints `result: error` and exits 1). A driver killed by a signal or one that never starts prints none of it.

1. **Field.** `drive-loop.sh` reads `passDriver` once, at loop start, from the factory's `REPO.md` front matter (`$factory/REPO.md`), with a trailing `# comment` and surrounding whitespace stripped. Only the value `script` turns the driver on; a missing file, a missing field, `session`, or any other value means sessions. A change to REPO.md while the loop runs does not switch it mid-loop. The loop header states the field, the driver branch, and the rules below, and no longer says every pass is a session.
2. **When the driver runs.** A pass runs the driver instead of a session when the field is `script`, the loop is not `--lean`, and `next.sh`'s `pick:` line is `run`. Every other pick, every `--lean` pass, and the loop-start discovery session (`discover_at_start`) run sessions as today. The `wait`/`drained` no-session branch is unchanged and comes first.
3. **Driver call.** `python3 "$plugin_root/scripts/run-pass.py" "$project"`, from the code repo like a session (the loop already `cd`s there), with:
   - `CODE_FACTORY_DRIVE_PASS=1` and the loop's exported `CODE_FACTORY_LOCK_OWNER`, so the driver runs under the loop's manager lock (design "Environment");
   - `ENABLE_CLAUDEAI_MCP_SERVERS=false`;
   - `CODE_FACTORY_DRIVE_CLAUDE_ARGS`: a JSON array of exactly the plugin, MCP and settings flags `run_claude` gives a session in the same loop (`plugin_args`, `--strict-mcp-config --mcp-config '{"mcpServers":{}}'`, `settings_args`), not `-p`, `--model`, `--output-format` or `--verbose`. Set for the driver call only; sessions do not get it. No `--model` and no `--max-parallel` are passed (the driver picks models per agent and defaults the cap).
   - The loop's lock descriptor closed for the call (as `run_claude` closes it), so neither the driver nor any session it starts holds the loop's flock.
   - Its stdout and stderr go to the loop's per-pass output file (`$stream`, under the per-user state dir), which the loop parses line by line for the prefixes above. After a failed driver pass the output stays there for inspection, as a session's does; on an exit-10 fallback the session overwrites it, after the `agent:` lines are logged.
4. **Logging a driver pass.** Every driver exit (0, 10, usage-limit, any other) logs before any wait, retry, stop, or fallback session:
   - each `agent:` line, in the driver's order, written to the drive log as `HH:MM agent: ...` (the line verbatim after the time);
   - the driver's cost added to the running total through `add_cost` (`-` when `cost:` is missing or not a finite number, as `summarize` treats a session cost), so money spent before a limit, a failure, or a handoff reaches `total=`.
   - On exit 0, 1 or any other non-10 exit, a pass line follows the `agent:` lines. It keeps the session pass line's form and fields, with `session=driver`, `cost=` the driver's cost, `-` for the fields a driver has no value for (`turns`, `context`), result `ok` on exit 0 and `error` otherwise, `error=` on an error naming the driver's `reason:` or, when there is none, the exit code or signal, and the driver's `headline:` (empty when missing) after ` | `.
   - `changed=` comes from the loop's `fingerprint` before and after the pass, as for a session; the driver's `changed:` value does not decide it (Design question 7).
   - The stream checks that read a session's JSON do not run for a driver pass: context peak and its cap `issue:`, the cap marker, extra plugins or MCP servers, and unfinished background agents. A cap marker left by an earlier session pass does not make a driver pass capped.
5. **Result handling.** The driver's exit code decides:
   - 0: an ok pass; the existing ok-pass rules (forced-pick skip and rerun, cap counter reset, `changed=no` ends the loop unless a rerun is queued) apply unchanged.
   - 10: after the `agent:` lines, one line that is not a `pass <n>:`, `discovery:` or `agent:` line, naming the driver's `reason:` and cost; then the usual `drive once` session through `run_claude` as the same pass number. That session's pass line, `changed=` judged against the fingerprint taken before the driver ran (not retaken after it), and every existing session rule then decide the pass. A driver that moved rows and handed off to a session that changed nothing is a changed pass.
   - 1 with `reason: usage-limit`: after the pass line, the existing usage-limit wait (at most 3 in a row, capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`, not counted toward the pass cap, `touch "$rerun"`, pass redone), with the reset taken from `limit:`: an epoch in the future is the reset time; `unknown`, a missing line, or an epoch not in the future waits as an unparseable reset does in `limit_reset` (an hour from now), never zero seconds and never `limit_reset`'s add-a-day rule for a past time.
   - Any other exit (1, 2, a crash, a signal): a failed pass under the existing rule (retried once after `CODE_FACTORY_DRIVE_RETRY_WAIT`, the loop stops with exit 1 on a second failure in a row). The failure counter is shared with session passes.
6. **Template and migration.** `templates/REPO.md` gains the top-level field `passDriver: session`, right after the `upgrade:` block, with a comment stating both values, the default, and that `script` runs `run-pass.py` for `run` passes of a non-lean drive loop; its `stateVersion` goes to 12. New `migrations/012-pass-driver.sh`, shaped like `migrations/010-question-bot-mode.sh` (stdlib only, decision (j)):
   - `# required: no` and `# unattended: yes` within its first five lines, a header stating the contract below, one `<state-dir>` argument, exit 2 with a usage line on any other argument count;
   - edits `<state-dir>/REPO.md` only. When the front matter has no top-level `passDriver` key, it inserts the field with its comment lines copied from the template, at the first anchor that exists: after the `upgrade:` block (its indented lines and continuation comments), else after `worktreeRoot`, else before the front matter's closing `---`. It prints which anchor it used.
   - an existing top-level `passDriver` line (any value, any comment) leaves the file byte-identical; a second run changes nothing; no other line or byte of the file changes; a REPO.md that is missing or has no front matter is left as it is with a line saying so, exit 0.
   - `commands/init.md` copies the template and needs no field guidance (the default is right for a new repo).
7. **Permissions.** `scripts/allow.sh` adds `Bash(python3 $scripts/run-pass.py *)` to the always-allowed rules (no flag), and its header's `Always allowed:` list names it, so an interactive or session call of the driver does not stop for approval; the drive loop calls it directly and needs no rule. Every statement of the no-flag rule set names it: `commands/upgrade.md` Permissions check (the always-looked-up list, the "none for ..." no-flag list, and what a missing rule costs: an interactive call of the driver stops for approval) and `commands/init.md` Permissions (the base group list). The `verdict.py` rule is ENG-151's (owner decision (g)), not this ticket's.
8. **Tests.**
   - `tests/acceptance/test_drive_loop.py` adds a driver stub: a `run-pass.py` that records its argv, the env keys of Scope 3, and its open descriptors, optionally changes the state files, then prints canned stdout and exits with a canned code (for example through a plugin-root fixture that copies `scripts/` to a temp root and replaces `run-pass.py`, since the loop takes `plugin_root` from its own path). The scratch `REPO.md` gets `passDriver: script` for the driver cases. The drive-loop tests cover no usage-limit wait today; the driver's limit cases add the first, and the implementer chooses how a test observes the wait without sleeping it out.
   - A new migration test (for example `tests/acceptance/test_pass_driver_migration.py`, in the shape of `test_question_bot_mode_migration.py`) runs the `.sh` on a scratch state dir.
   - Existing tests: the drive-loop fixture writes `templates/REPO.md`, so with the default `session` every existing drive-loop test keeps its expected values and assertions; none is edited except to share helpers. `tests/acceptance/test_task_clones_migration.py` (template `stateVersion` equals the highest migration number) passes with 012 and 12 together. The allow-header tests split the header at `Always allowed:` and check single names, so they keep their assertions. `tests/acceptance/test_allow_coverage.py` scans prompt calls and needs no edit.
9. **Docs.** The search for docs the opt-in makes untrue found: `scripts/drive-loop.sh`'s header (every pass is a session; fixed here); `docs/guide.md` (the Flow intro's "fresh `claude -p` passes", the Flow table `LOOP` row, and the `driveOnAnswer` drive-loop paragraph); `commands/manage.md` Mode `drive` ("`drive-loop.sh` runs each pass that way") and its Fresh-session loop ("runs each pass as a new headless `drive once` session ... logs each pass's session"). With the default `session` those stay true; the opt-in's text in the guide and manage.md is ENG-155's (it depends on this ticket, Scope 6 and 8 there). No README section describes drive passes.

**Out of scope:** `run-pass.py` itself (ENG-152, ENG-153); the `verdict.py` allow rule (ENG-151); `drive-cost.py` parsing of `agent:` lines and `session=driver` (ENG-156); manage.md Driver handoff, manage.md's loop text, and the guide (ENG-155); a driver for `--lean` loops or for picks other than `run` (design Extension points); the bot, which starts `drive-loop.sh` unchanged; switching this repo's REPO.md to `script` (an owner step after M4 merges).

## Diagrams

The pass loop of `drive-loop.sh` (core control loop), grouped into read, act, record:

```mermaid
flowchart TD
  subgraph read
    S[loop start: read passDriver once] --> P[next.sh pick]
    P -->|wait / drained| E0[log 'not run', end loop]
  end
  subgraph act
    P -->|run, passDriver script, not --lean| D[run-pass.py with CLAUDE_ARGS env, lock fd closed]
    P -->|any other pick, session, or --lean| C[run_claude drive once]
    D --> A[log agent: lines, add driver cost]
    A -->|exit 10| L10[log needs-manager line] --> C
  end
  subgraph record
    A -->|exit 0| R0[pass line session=driver]
    A -->|exit 1 reason usage-limit| RL[pass line error=, limit wait from limit:, redo pass]
    A -->|other exit| RF[pass line error=, failed pass: retry once, then stop]
    C --> RC[session pass line, changed= vs fingerprint before the driver]
    R0 --> F[changed= from fingerprint; existing ok-pass rules]
  end
```

## Acceptance criteria

- [ ] With `passDriver: script` and `pick: run` in a loop without `--lean`, the pass calls the driver with the project dir and starts no claude session; the drive log has the driver's `agent:` lines, each `HH:MM `-prefixed and in the driver's order, before a pass line with `session=driver`, the driver's cost and headline; and the running and final totals include the driver's cost. A test fails if a session runs for that pass or the `agent:` lines come after the pass line.
- [ ] `changed=` on a driver pass follows the fingerprint, not the driver's `changed:`: a driver that prints `changed: yes` and leaves the state alone logs `changed=no` and the loop ends, and one that prints `changed: no` but changes the graph logs `changed=yes` and the loop runs another pass. Each case fails if the driver's line is used.
- [ ] Driver exit 10 runs a `drive once` session as the same pass number: the drive log has the driver's `agent:` lines and a non-pass line naming its reason and cost, then exactly one pass line for that number (the session's), and the total includes both costs. A test fails if the session runs as the next pass number, or not at all.
- [ ] (respec 1) On driver exit 10, `changed=` is judged against the fingerprint taken before the driver ran: a driver that changes the graph or a ticket and exits 10, followed by a session that changes nothing, logs `changed=yes` and the loop runs another pass; when neither changes anything the pass logs `changed=no`. A test fails if the fingerprint is retaken after the driver.
- [ ] (respec 1) Driver exit 1 with `reason: usage-limit` logs its `agent:` lines and then a `session=driver` pass line with `error=` before the usage-limit wait, adds the driver's cost to the total, and redoes the pass without counting it toward the pass cap; at most 3 such waits in a row. A future `limit:` epoch waits until that reset (capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`); `limit: unknown`, a past epoch, and a missing `limit:` line each wait as an unparseable reset does (about an hour), never zero seconds and never a day. A test fails if a limit pass is treated as a failed pass (retry wait, then stop after two), if its cost is missing from the total, or if a past epoch waits zero or a day.
- [ ] (respec 1) Any other non-zero driver exit (exit 1 with another reason, exit 2, an exit with no stdout) logs its `agent:` lines and a `session=driver` pass line whose `error=` names the reason, or the exit code when the driver printed none, adds its cost to the total, and is a failed pass: retried once, and two in a row stop the loop with exit 1 and the queued-rerun marker set, as a failed session does. A test fails if the `agent:` lines or the cost of a failed pass are dropped.
- [ ] The driver call's env has `CODE_FACTORY_DRIVE_PASS=1`, the loop's `CODE_FACTORY_LOCK_OWNER`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`, and `CODE_FACTORY_DRIVE_CLAUDE_ARGS` parsing to exactly the plugin, MCP and settings flags the loop gives a session, for each plugin-list case the session flag test covers (installed or not, foreign plugins or not, plugin list failing); a session started by the same loop has no `CODE_FACTORY_DRIVE_CLAUDE_ARGS`. A test fails if a flag is missing, extra, or the array is not valid JSON.
- [ ] A process the driver leaves running does not hold the loop's flock after the loop ends (the driver inherits no descriptor on the loop lock file). A test fails if the loop's lock descriptor reaches the driver.
- [ ] (respec 1) A cap marker left by an earlier session pass does not mark a following driver pass as capped: no `cap:` line for the driver pass and the capped-pass count is not raised.
- [ ] The driver is never called with `passDriver: session`, with no `passDriver` field, with an unrecognized value, in a `--lean` loop, for the discovery session, or for a pick other than `run`; each case runs the usual session (or none, for `wait`/`drained`). A test fails for each case if the driver stub is called.
- [ ] `passDriver` is read once per loop: a driver run that sets the field to `session` during pass 1 does not stop pass 2 from running the driver. A test fails if the loop rereads the field per pass.
- [ ] (respec 2) `migrations/012-pass-driver.sh` on a scratch state dir: a REPO.md without `passDriver` gets the template's field and comment lines at each anchor of Scope 6 (one case per anchor: after the `upgrade:` block including its continuation lines, after `worktreeRoot` when there is no `upgrade:` block, before the closing `---` when neither exists), with every other line unchanged (whole-file comparison); a REPO.md with `passDriver: script` and a comment is byte-identical after the run; a second run changes nothing; a REPO.md without front matter is left as it is and the run exits 0. A test fails if the field lands inside the `upgrade:` block, is added twice, or an existing value is replaced.
- [ ] (respec 2) `state-version.sh` on a REPO.md at `stateVersion` 11 lists migration 012 as `optional`; the migration has `required: no` and `unattended: yes` in its first five lines; `templates/REPO.md` has `stateVersion: 12` and a `passDriver: session` line; a test asserts the listing and the headers.
- [ ] (respec 1) `allow.sh` run with no flags adds a `python3 .../scripts/run-pass.py *` rule; a test fails if it needs a flag or is missing.
- [ ] (respec 1) `commands/upgrade.md`'s always-looked-up list and no-flag list, and `commands/init.md`'s base permission group, name `run-pass.py`.
- [ ] Existing tests keep their assertions; the default `session` runs every pass as a session.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-23

- Underspecified: what a usage-limit or failed driver pass logs and costs, the exit-10 `changed=` baseline (untested), the past-epoch and missing `limit:` cases, the prose-only migration with no insert anchor, a `verdict.py` allow rule resting on a false premise, an incomplete docs search, and a criterion naming an internal function.
- Changed: Scope 4 now logs `agent:` lines, cost, and the pass line for every driver exit before any wait or fallback; migration 011 is a tested `.sh` with an anchor chain; the `verdict.py` rule moved to ENG-151 (owner decision (g)); Scope 9 lists the manage.md statements as ENG-155's; criteria tagged `(respec 1)`.
- No branch work exists yet.

## Re-spec 2 - 2026-11-28

- Underspecified: the migration number and `stateVersion` were written against a base where 010 and 10 were the latest; origin/main already has `migrations/011-design-questions.sh` and `stateVersion: 11`.
- Changed: Scope 6 and 8 and the migration and listing criteria now name `migrations/012-pass-driver.sh`, `stateVersion: 12`, and a listing at `stateVersion` 11; criteria tagged `(respec 2)`; M4.md and ENG-155 carry the same numbers.
- Branch work stands: the implementation already delivers 012 and 12.

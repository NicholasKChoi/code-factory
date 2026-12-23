# ENG-290: Port agent-phase.sh to agent-phase.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the script only records a lock phase and opens or merges no PR); Rules agree across agents, Plugin paths stay portable (their Paths cover the prompt directories the search covers; no prompt names the script, so none is edited); State upgrades are never skipped (Paths include templates/**; searched, nothing changes there); No owner answer is lost (Paths bot/**; searched, no bot code names the script)
- **Unverified assumptions**: Claude Code runs a PreToolUse hook command given as `<python> <path>.py` the same as the `.sh` form, feeds the hook JSON on stdin, and treats a failing hook command as non-blocking (no test can exercise it); `json.load(sys.stdin)` in the `.py` accepts and rejects the same stdin bytes as the `python3 -c` heredoc in the `.sh`, because both read `sys.stdin` with the process locale (the model pins a non-JSON, an empty, and a non-UTF-8 stdin on the `.sh` first)
- **LOC estimate**: 40 (`scripts/agent-phase.py`: payload parse, phase text, the `lock phase` subprocess; header and comment edits about 5; model, tests, and the `.sh` deletion excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-289
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules ("port of `<name>`", "hooks at a port merge") and Contracts ("Ported script", "Script names in other scripts' output"); `plans/M7.md` row Z

## Context

`scripts/agent-phase.sh` is a PreToolUse hook command for the `Agent` tool: it records the agent a drive-loop pass is launching as the manager lock's phase and always exits 0 so a launch is never blocked. This ticket ports it to `scripts/agent-phase.py` under the M7 port recipe (model first, `.py`, callers, delete the `.sh`). Its only runtime caller is the hook command that `drive-loop.sh` rebuilds for every claude session through the resolver (ENG-266), so no shell call line needs editing; its one call out is `lock phase`, which after ENG-289 is `lock.py`.

## Scope

Names are the design's: model file `tests/acceptance/models/agent-phase.json`, test `tests/acceptance/test_agent_phase_model.py` (a `ModelCase` subclass, ENG-264), `script_cmd` (ENG-265). `scripts/plugin.py` already exists at the base (ENG-265) and is used unchanged. The new `agent-phase.py` and the model files are added files, absent at the base (respec 1). Do the steps in this order, in one PR.

**1. Model.** Add `tests/acceptance/models/agent-phase.json` (`kind: stateful`, `exits: [0]`, `origin.path: scripts/agent-phase.sh`, `origin.commit` the PR base tip) and `test_agent_phase_model.py`, passing on the live `agent-phase.sh` before the `.py` exists. State and input ids are the implementer's. The model records the `.sh` behavior as it is, and must cover:
- States over the manager lock the phase is written to: held by the hook's owner id; held by another owner; no lock.
- Inputs over the environment: project and phase prefix both set; either empty (the script does nothing); `CODE_FACTORY_LOCK_OWNER` unset or not the holder.
- Inputs over the stdin payload (each a distinct phase result the header states): a `subagent_type` with and without the `code-factory:` prefix; a missing or non-string `subagent_type` (the agent word is `agent`); a description present, blank, absent, or not a string; runs of whitespace collapsed to one space; the text after the prefix cut to 120 characters; empty stdin, non-JSON, a payload with no `tool_input`, a `tool_input` that is not an object.
- Every transition prints nothing and exits 0. The state a transition leaves is observed by the lock's recorded phase.

**2. `scripts/agent-phase.py` (new).** `#!/usr/bin/env python3`, run as `python3 <path>`, stdlib only. The module docstring is the `agent-phase.sh` header, with each `agent-phase.sh` changed to the `.py` name (the header already says `lock.py`, a file ENG-289 adds, once it lands; any `.sh` name of another script that is still unported stays). Keep arguments, stdin and environment handling, stdout (nothing), and exit code (always 0) unchanged, including these `.sh` behaviors:
- It does nothing when the project or the phase prefix variable is empty. A value of only whitespace counts as set (the `.sh` tests `-n`).
- The payload parse, the phase text, and the 120-character cut are those of the `.sh` heredoc moved into the module. Any failure while reading or interpreting the payload (including input that makes the JSON parser fail for a reason other than a malformed document, such as nesting past the recursion limit) ends the script with exit 0 and no output, as the `.sh` does when its `python3 -c` step fails for any reason.
- It calls the lock as a subprocess through `plugin.script_cmd("lock", "phase", <project>, "<prefix>: <what>")`, never by import, with stdout and stderr discarded, and ignores the call's exit status. When `script_cmd` cannot resolve `lock` (neither form exists) the script still exits 0 with no output. The subprocess inherits the environment, so `CODE_FACTORY_LOCK_OWNER` reaches the lock.

**3. Callers and text naming `agent-phase.sh`.** Searched `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, the README, CLAUDE.md, and `tests/` (excluding frozen `migrations/*`) for `agent-phase`. Sites found at the base:
- `scripts/drive-loop.sh`: header and comment text that names `agent-phase.sh` (the paragraph on the PreToolUse hooks and the comment on `pass_phase`) names the new `agent-phase.py` (added by this ticket). No call line, no literal-path check-list entry, and no hook-command code changes: the loop already resolves `agent-phase` per session through the resolver (ENG-266), so the pass after this merges registers `<sys.executable> <root>/scripts/agent-phase.py`. The one pass already running keeps its old hook command and the hook failing is non-blocking (design, "hooks at a port merge").
- Tests, as a rule: every test that runs, copies, stubs, or asserts text naming `agent-phase.sh` switches to the `.py`. Examples found: `tests/acceptance/test_agent_phase.py` (`SCRIPT` and its `bash` subprocess call: run the `.py` under `sys.executable`; its `LOCK` helper already runs the `lock.py` that ENG-289 adds), and `tests/acceptance/test_drive_loop.py` `session_hooks` (the expected guard hook commands follow what the resolver returns once `agent-phase` has a `.py`: the `agent-phase` command is the `.py` form, and the commands for the guards that still have only a `.sh` keep their form). A test that does not name the script keeps its assertions. (respec 2) Also the `PluginUpdateTest` helpers in `tests/acceptance/test_drive_loop.py` that build a file name from `GUARDS`/`RESOLVED` and `script(name)` (always `<name>.sh`) without naming `agent-phase.sh`: `script` and `make_missing`, and the tests `test_a_script_missing_at_start_stops_the_loop_loudly`, `test_a_script_removed_during_the_debounce_runs_no_session`, `test_lock_and_guards_serve_in_either_form`, and `test_guard_hooks_are_built_per_session` (its `hooks()` expectation). Rule: a row for a resolved name whose live form is only `.py` writes its own `.sh` stub in the copy (as `py_form` writes a `.py` stub) wherever it needs the `sh` form, and the expected `agent-phase` hook command is the `.py` form. Other sibling port tickets hit the same helpers; each applies the same rule.
- Messages: searched for an output line that names `agent-phase` with an extension, and for a parser of one. None found (the script prints nothing), so no message or parser change is needed.
- Prompts, `docs/`, README, CLAUDE.md, `templates/`, `bot/`, and `hooks/`: no statement names `agent-phase`; nothing to edit. `commands/upgrade.md`'s allow-rule check list holds no `agent-phase` line, because it is a hook command and no prompt calls it, so none is added.

**4. Delete `scripts/agent-phase.sh`.** The model's `origin.commit` is the PR base tip, which the reviewer checks. The `allow` table is not edited (it already emits both forms and `test_allow_coverage.py` keys its exemptions by what exists).

**Out of scope:** `migrations/*.sh` and `.md` (frozen); the `allow` table; `scripts/agent-cap-guard.sh`, `agent-foreground-guard`, and the other guards' own ports; `drive-loop`'s port; fixing any behavior the model exposes (a bug found goes to BACKLOG.md as a follow-up and the port keeps it).

## Diagrams

```mermaid
flowchart LR
  D["drive-loop.sh (per session)"] -->|"hook command from script_cmd, in --settings"| H["Claude Code PreToolUse hook (Agent)"]
  H -->|"hook JSON on stdin"| A["scripts/agent-phase.py"]
  A -->|"script_cmd lock phase project text"| L["scripts/lock.py"]
  L -->|"atomic replace"| F[("manager lock file: phase")]
```

## Acceptance criteria

- [ ] `tests/acceptance/models/agent-phase.json` loads without `ModelError`, and `test_agent_phase_model.py` passes on both impls (the archived `agent-phase.sh` at `origin.commit` and the live `agent-phase.py`) for every transition. A mutation of `agent-phase.py` that changes the 120-character cut, the `code-factory:` prefix strip, the blank-description rule, the whitespace collapse, or the "does nothing when either variable is empty" rule fails a model test.
- [ ] A hook run always exits 0 with empty stdout and stderr, for every payload the model covers and also when `lock` fails (a lock held by another owner) and when neither `lock.py` nor `lock.sh` exists in the plugin root; a test fails if the `lock` failure or a payload error changes the exit code or prints.
- [ ] A phase is recorded only for the owner that holds the lock: with `CODE_FACTORY_LOCK_OWNER` set to another owner the lock's phase is unchanged, and with the holder's id the phase becomes `<prefix>: <agent>` plus ` - <description>` as the header states. A test fails if the `lock` call drops the inherited owner variable.
- [ ] A payload that makes the JSON parser fail for a non-`ValueError` reason (nesting past the recursion limit) ends with exit 0, no output, and no phase change. The case is at the base's behavior (the `.sh` swallows the failed `python3 -c`); a test fails if the `.py` lets the exception out as a non-zero exit or a traceback on stderr.
- [ ] The existing `test_agent_phase.py` cases (agent and description, no description, blank description, no agent, whitespace collapsed, long text cut, nothing recorded for the no-project, no-prefix, not-JSON, no-`tool_input`, non-object `tool_input`, and another-owner cases) pass against `agent-phase.py` with their expected values unchanged apart from the script path and interpreter.
- [ ] With the plugin root holding `agent-phase.py`, `lock.py`, and `plugin.py` and no `agent-phase.sh`, the test of `drive-loop.sh` that pins the per-session hook commands shows the `agent-phase` command naming the `.py` and the other guards' commands unchanged, and the loop does not end with `plugin-updated` (ENG-266's check resolves the `.py` form). A test fails if the loop still names `agent-phase.sh`.
- [ ] (respec 2) With only `agent-phase.py` (no `agent-phase.sh`) in the plugin copy, the `PluginUpdateTest` tests named in Scope item 3 pass: a missing or removed `agent-phase` is seen by the loop, the `sh` and `neither` forms of the lock/guards test run, and the per-session hook commands name the `.py` for `agent-phase`.
- [ ] `python3 -m py_compile scripts/agent-phase.py` passes, and the module docstring is the old header with `agent-phase.sh` changed to `agent-phase.py` (review reads it). `test_allow_coverage.py` and `test_load_budget.py` pass, and so does the full acceptance suite (`scripts/test-parallel.sh`) and the model tests.
- [ ] No prompt, doc, or comment outside `migrations/` names `agent-phase.sh` as a file to run (review reads the sites in Scope item 3; the wording is not runnable).
- [ ] The implementer's report lists every test it edits.
- [ ] A `subagent_type` or `description` holding U+0000 records the phase with each NUL removed after the 120-character cut, as the `.sh` did (bash drops NUL bytes from a command substitution), with exit 0 and empty stdout and stderr; a test fails if the `.py` records nothing for it. (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the Scope intro listed `plugin.py` among files absent at the base, though ENG-265 already added it.
- Changed: the intro says `plugin.py` exists and is used unchanged; only `agent-phase.py` and the model files are added.
- No branch work exists yet (no branch).

## Re-spec 2 - 2026-12-22

- Underspecified: Scope item 3 missed the `test_drive_loop.py` `PluginUpdateTest` helpers and tests that build `<name>.sh` for a resolved name and break once `agent-phase.sh` is deleted.
- Changed: Scope item 3 names them with the stub rule; a new criterion requires them to pass with only the `.py`.
- No branch work exists yet (no branch).

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-290-review-8.md; passed tips: none; bounced tip: 5461df46df2bd3bbea1967bb63555f2f79ec1617

### Required fixes
- [x] scripts/agent-phase.py:46 - After the 120-character cut, drop NUL characters (`text = text.replace("\0", "")`) so a `subagent_type` or `description` holding U+0000 records the phase as the `.sh` did, with nothing printed. Add the `test_phases` row `("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab")`. It fails when that `replace` is removed: the phase stays `before` instead of `drive-loop pass 3 of 20: review - ab`.
  criterion: new: A `subagent_type` or `description` holding U+0000 records the phase with each NUL removed after the 120-character cut, as the `.sh` did (bash drops NUL bytes from a command substitution), with exit 0 and empty stdout and stderr; a test fails if the `.py` records nothing for it.

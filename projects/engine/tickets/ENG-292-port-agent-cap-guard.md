# ENG-292: Port agent-cap-guard to Python

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the prompt mention in `commands/manage.md` changes); Plugin paths stay portable (the changed prompt text keeps `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; the guard only denies launches, it opens and merges no PR)
- **Unverified assumptions**: Claude Code runs a PreToolUse hook command given as `<python> <path>.py` the same as the `.sh` form, reads its stdout JSON, and treats a non-zero exit or a failing command as non-blocking (no test can exercise it; the drive loop builds the command per pass through the resolver); `usage-cap.py` and the ported `pass-context` keep the exit codes and output lines the guard reads (tests run both for real, the model's states use stream files and the `.cap` marker)
- **LOC estimate**: 70 (`scripts/agent-cap-guard.py`: payload parse, the agent set, two checks, the deny JSON; models, tests, and prompt or comment edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-271, ENG-291
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; the milestone design's "Ported script" contract and Behavior rules (port ordering, name in messages, "hooks at a port merge"); `plans/M7.md` row AB

## Context

M7 ports every `scripts/*.sh` to a stdlib-only `.py` that a total state-machine model proves equivalent. `agent-cap-guard` is the PreToolUse hook that denies a start-of-unit `Agent` launch once a drive pass is at its usage cap or over its context cap; the drive loop builds its hook command per pass through the resolver (ENG-266), so the port edits no loop code. Its one script callee, `pass-context`, is already `.py` (ENG-291), which edited this script's call line to `python3 "$here/pass-context.py"`; the port keeps every exit code, output line, and quirk of the `.sh`.

## Scope

The port recipe and names come from the milestone design (Behavior rules, "port of `<name>`"; Ported script). Do the steps in this order, in one PR. Read `scripts/agent-cap-guard.sh` at the PR base: its call to `pass-context` is ENG-291's end state, and the docstring of `scripts/agent-foreground-guard.py` (added by ENG-271, not at origin/main) is ENG-271's end state.

1. **Model.** Add `tests/acceptance/models/agent-cap-guard.json` and `tests/acceptance/test_agent_cap_guard_model.py` (`ModelCase`, from ENG-264), passing on the live `.sh` before the `.py` exists. `origin.path` is `scripts/agent-cap-guard.sh`; `origin.commit` is this PR's base tip. `kind` is `one-shot`, `exits` is `[0]` (the header: always 0). State and input ids, and how the argument space is split, are the implementer's; build the states from the existing `GuardCase` helpers in `tests/acceptance/test_agent_cap_guard.py` and `test_pass_context.py` (stream file, `.cap` marker, usage windows). The cases the model must cover, from the header and the existing tests:
   - Each of the eight start-of-unit agents (implementer, review, acceptance-test, spec-gate, designer, planner, docs, debugger), with and without the `code-factory:` prefix, when plan usage is at or over the cap: denied with the one-line PreToolUse deny JSON naming the window, percent, and cap; and when only the context is over its cap: denied with the context text, and the stream's `.cap` marker written.
   - Usage over and context over together: the usage denial wins and the context check does not run (no `.cap` marker written).
   - Under both caps, and usage-cap off (empty `CODE_FACTORY_DRIVE_STREAM`), and context check result `ok`/`off`: allowed with no output.
   - Agents outside the set (examples: `ticket`, `suite`, `tech-lead`, `general-purpose`, a look-alike such as `implementers`, `Implementer`, `code-factory-x:implementer`) are allowed with no output even when over a cap.
   - Fail-open inputs: empty stdin, non-JSON, a JSON value with no `tool_input`, a missing or non-string `subagent_type`, a `usage-cap.py` or `pass-context` that errors (any exit or output other than an `over` result) all allow the launch with no output and exit 0.
2. **Port.** Add `scripts/agent-cap-guard.py`, starting `#!/usr/bin/env python3`, run as `python3 <path>`, stdlib only. The module docstring is the old header with each `agent-cap-guard.sh` changed to `agent-cap-guard.py` and the `pass-context.sh check gate` mention changed to `pass-context.py` (ENG-291 may already have changed the latter in the `.sh`). Arguments (none; the hook JSON on stdin), the deny JSON text and key order, stdout, exit codes, and environment are unchanged. It calls `usage-cap.py` and `pass-context` as subprocesses through `plugin.script_cmd` with the same arguments and environment as the `.sh`, discarding their stderr as the `.sh` does; a `FileNotFoundError` from `script_cmd` or any other failure to run a callee allows the launch (fail open, as the header states). It never reads the callees' output beyond the `over <window> <pct> ...` and `over <tokens> <cap>` lines the `.sh` parses.
3. **Switch every caller, same PR.**
   - `commands/manage.md`: the sentence naming `agent-cap-guard.sh` as the hook whose header lists the denied agents.
   - Comments and docstrings that name the script: `scripts/drive-loop.sh` (the header comments that list the three guard hooks and that say where the usage cap denies launches; the guard command construction itself resolves by base name per ENG-266 and needs no change), `scripts/usage-cap.py` (its docstring's Callers line), and `scripts/agent-foreground-guard.py` (added by ENG-271, not at the base; its docstring's comparison with the cap guard).
   - Tests: `tests/acceptance/test_agent_cap_guard.py` runs the `.py` through `python3` instead of `bash` (the `SCRIPT` path and the `subprocess.run` interpreter); `tests/acceptance/test_drive_loop.py`'s `session_hooks` helper expects the cap guard's hook command as the resolver now returns it (the `.py` form), while a guard that still has only a `.sh` keeps `bash <.sh>`. Any other test that names `agent-cap-guard.sh` changes to the `.py` name; a test not naming it keeps its assertions.
   - `commands/upgrade.md`'s allow-rule check list: edit a line that names this script if the base holds one (none expected; the guard is a hook command, not a prompt call). The `allow` table is not edited (it already emits both forms).
   - Messages naming this script: searched the scripts, the bot, the hook, `docs/`, the README, the templates, and the tests for an output line that names `agent-cap-guard` with an extension, and for a parser of one. None found (only the comments above). The deny reasons name no script. No message or parser change.
4. **Delete** `scripts/agent-cap-guard.sh`. The applied shell migrations stay as they are. Set the model's `origin.commit` to the PR base (see step 1).

**Out of scope:** `scripts/pass-context` (ENG-291), `scripts/usage-cap.py` logic, `scripts/agent-foreground-guard` and `scripts/agent-phase` ports, the drive loop's guard-resolution code (ENG-266), the `allow` table and `test_allow*.py`, fixing any behavior the model exposes (a bug found goes to BACKLOG.md as a follow-up; the port keeps it), the applied shell migrations.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model loads without `ModelError`, passes against the live `.sh` before the `.py` exists and the deletion, and passes for both impls (`py` from the `.py`, `sh` from the archive at `origin.commit`) once the `.sh` is gone; `origin.commit` is this PR's base tip
- [ ] For each of the eight start-of-unit agents, with and without the `code-factory:` prefix: over the usage cap the output is the single deny line whose reason names the window, percent, and cap, and the context check does not run; with only the context over its cap the output is the single deny line naming the token count and cap and the stream's `.cap` marker is written; a test fails if any one agent of the eight is allowed, or if a name outside the set (`implementers`, `Implementer`, `code-factory-x:implementer`) is denied
- [ ] A test compares the deny line's bytes, for one usage denial and one context denial, against the archived `.sh`'s output for the same state, and they are equal
- [ ] Fail open: empty stdin, non-JSON stdin, a payload with no `tool_input`, a non-string `subagent_type`, a `usage-cap.py` that exits with an error, and a `pass-context` that exits with an error each give exit 0 and empty stdout; a test fails if the guard denies on a callee error or crashes with a non-zero exit
- [ ] The usage check runs before the context check: with both over, only the usage denial is printed and no `.cap` marker is written; with an empty stream env var the usage check is skipped and the context check still runs (a test fails if the order is swapped or the empty env still calls `usage-cap.py`)
- [ ] With a plugin dir where `pass-context` exists only as `.py`, the guard's context check still denies an over-cap launch (a test fails if the guard calls a literal `pass-context.sh`)
- [ ] `test_drive_loop.py` still passes with the cap guard's `--settings` hook command naming the `.py` while a guard that has only a `.sh` keeps its `bash <.sh>` form; every other pre-existing test keeps its assertions (the implementer lists each test it edits)
- [ ] After the change, `commands/manage.md`, `scripts/drive-loop.sh`, `scripts/usage-cap.py`, and `scripts/agent-foreground-guard.py` name no `agent-cap-guard.sh` (review-checked comment and prompt text)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `python3 -m py_compile` passes on the new script and `bash -n`/`shellcheck -S warning` pass on the edited `drive-loop.sh`
- [ ] No INVARIANTS.md regressions

## Open questions

none

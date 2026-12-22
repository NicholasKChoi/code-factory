# ENG-291: Port pass-context to Python

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the prompt call lines in `commands/manage.md` and the check list in `commands/upgrade.md` change); Plugin paths stay portable (the changed calls keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; `pass-context` only reads a stream file and writes a marker, and opens or merges no PR)
- **Unverified assumptions**: Claude Code runs a PreToolUse hook command that reaches `pass-context` through `agent-cap-guard` the same whichever interpreter the guard shells to (no test can exercise the real hook); the stream-json events a real `claude` session writes carry `message.usage` with the three token fields the script sums (tests write their own events, as `test_pass_context.py` does today)
- **LOC estimate**: 90 (`scripts/pass-context.py` about 70: argument and cap checks, stream scan, marker write; the one-line call edit in `agent-cap-guard.sh` and prompt edits; models and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; the milestone design's "Ported script" contract and Behavior rules (port ordering, port with a not-yet-ported shell caller, name in messages); `plans/M7.md` row AA

## Context

M7 ports every `scripts/*.sh` to a stdlib-only `.py` that a total state-machine model proves equivalent. `pass-context` reads a drive pass's stream-json file against the context cap and writes the `.cap` marker the loop reads; its only shell caller is `scripts/agent-cap-guard.sh` (a guard not ported until a later ticket), and the manager calls it from prompts at each checkpoint. The port keeps every exit code, stdout line, and quirk of the `.sh`.

## Scope

The port recipe and names come from the milestone design (Behavior rules, "port of `<name>`"; Ported script). Do the steps in this order, in one PR.

1. **Model.** Add `tests/acceptance/models/pass-context.json` and `tests/acceptance/test_pass_context_model.py` (`ModelCase`, from ENG-264), passing on the live `.sh` before any `.py` exists. `origin.path` is `scripts/pass-context.sh`; `origin.commit` is this PR's base tip. State and input ids, `kind`, and how the argument space is split into inputs are the implementer's; the model records the `.sh` behavior as it is. The cases the model must cover, from the header and `test_pass_context.py`:
   - `off` (exit 0, stdout one `off` line): the stream env unset, the stream env empty, the cap env unset, the cap env empty, and a cap of `0` or `00`; the stream file is not read in these cases (a missing stream file still gives `off`).
   - `ok` (exit 0): context below the cap; the `.cap` marker is left untouched.
   - `over` (exit 3): context at the cap exactly and above it; the marker is overwritten with the `<tokens> <cap>` line.
   - Marker not writable (a directory at the marker path): stdout still the `over` line, stderr names the marker path, exit 3.
   - Stream file missing or unreadable: exit 1, stderr names the stream, stdout empty (`nothing`).
   - Usage, exit 2 with a usage line naming the script and stdout empty: no argument, a first argument other than `check`, no unit, an unknown unit, an extra argument, and a cap that is not a non-negative integer (a negative number, text, a decimal such as `1.5`). The argument error is raised before the env or the stream is read, and a non-integer cap is a usage error even when the stream env is empty.
   - Context is read from the last top-level assistant event only (null `parent_tool_use_id`); sub-agent events, non-assistant events, and lines that are not a JSON object are skipped; an absent usage field counts as 0; no qualifying event gives context 0.
2. **Port.** Add `scripts/pass-context.py` (`#!/usr/bin/env python3`, run as `python3 <path>`, stdlib only). The module docstring is the old header with `pass-context.sh` changed to `pass-context.py`. The heredoc's scanning becomes the module body; the shell around it (argument checks, cap validation, the `off` shortcut) becomes Python with every exit code kept. Two quirks to keep, which a Python rewrite breaks by default: a cap is valid only when the whole string is ASCII digits (bash's regex does not accept a trailing newline or non-ASCII digits, and Python's `$` and `\d` do), and token counts that are booleans count as 0. The usage line and the stream-error stderr line name `pass-context.py`. The `.cap` marker write, its failure message, and the exit 3 on over stay as the header states.
3. **Switch every caller, same PR.**
   - `scripts/agent-cap-guard.sh` (a not-yet-ported shell caller): its call line becomes `python3 "$here/pass-context.py" check gate` with the same stderr discard and exit handling, and its header comment mentions of `pass-context.sh` (the context step and the Exit line) change to `.py`. The file is not otherwise edited.
   - Prompt call lines and mentions: the six `check <unit>` call lines in `commands/manage.md` (units `gate`, `batch-gate`, `milestone-stage`, `ticket-stage`, `debug`, `babysit`) take the form `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check <unit>`, keeping the Plugin script calls shape, and the mention of `pass-context.sh`'s header in that file's Context cap text changes to `.py`. Search `commands/`, `agents/`, `pipelines/`, and `references/` for any other call line or mention (the search at the base found only `manage.md` and `upgrade.md`; a file another ticket adds before this lands follows the same rule).
   - `commands/upgrade.md`'s allow-rule check list: the `pass-context.sh` line becomes the new name `pass-context.py`, its denial statement unchanged. If ENG-268 or another port reshaped that list, edit whatever line names this script.
   - Comments naming the script: the `pass-context.sh` mentions in the `scripts/drive-loop.sh` header (the cap-marker paragraph) and at the `marker=` variable's comment change to `.py`. `drive-loop.sh` is not otherwise edited: it reaches the script only through the claude session.
   - Tests: `tests/acceptance/test_pass_context.py` (`SCRIPT`, its `bash` subprocess call so it runs the `.py` under `sys.executable`, the `PromptCallTest` filter that matches the call's name, and `AllowRuleTest`'s expected rule, which becomes the `python3 <scripts>/pass-context.py *` form once `allow` emits it; the module's exported helpers `CAP`, `OLD_MARKER`, `top`, `sub_agent`, which `test_agent_cap_guard.py` imports, keep their names); `tests/acceptance/test_drive_loop.py` (the stub claude's `subprocess.run(["bash", ... "pass-context.sh", ...])` becomes the `.py` under `sys.executable`, and the `over` helper's docstring); `test_agent_cap_guard.py` needs no edit unless a test names the file. Any other test or text assertion that names `pass-context.sh` changes to `.py`; a test that does not name it keeps its assertions.
   - Messages naming this script: searched the scripts, the bot, the hook, the docs, the README, the templates, and the tests for an output line that names `pass-context` with an extension, and for a parser of one. None found beyond the script's own usage and stderr lines (handled in step 2; `agent-cap-guard.sh` discards the script's stderr), so no other message or parser change is needed. The docs and the README do not name the script.
4. **Delete** `scripts/pass-context.sh`. The applied shell migrations stay as they are. The `allow` table is not edited (it already emits both forms).

**Out of scope:** `scripts/agent-cap-guard.sh`'s own port (the next ticket); fixing any behavior the model exposes (a bug found goes to BACKLOG.md as a follow-up, the port keeps it); the `allow` table and `test_allow*.py` beyond the `AllowRuleTest` expectation above; the applied shell migrations.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model loads without `ModelError`, passes against the live `.sh` at the commit before the `.py` and the deletion, and passes for both impls (`py` from the `.py`, `sh` from the archive at `origin.commit`) once the `.sh` is gone; `origin.commit` is this PR's base tip
- [ ] `pass-context.py` prints `off` and exits 0 for each of: stream env unset, stream env empty, cap env unset, cap env empty, cap `0`, cap `00`; with a stream path that does not exist it still prints `off` (a test fails if the stream is read before the off check)
- [ ] For a stream whose last top-level assistant event sums to a context one below the cap, it prints `ok <tokens> <cap>`, exits 0, and leaves an existing marker's text unchanged; at exactly the cap and above it prints `over <tokens> <cap>`, exits 3, and the marker holds `<tokens> <cap>` and a newline (a test fails if the comparison is `<=` instead of `<`)
- [ ] Context comes from the last top-level assistant event only: a stream with a later sub-agent event (non-null `parent_tool_use_id`) of a different size, a later non-assistant event, and a later non-JSON line gives the earlier top-level event's total; an earlier larger top-level event does not win over a later smaller one; an absent usage field counts as 0 and a stream with no qualifying event gives context 0 (a test fails if the maximum or the sum over events is used)
- [ ] With a directory at the marker path, an over stream still prints the `over` line on stdout and exits 3, and stderr names the marker path; with a missing stream file and a valid cap it exits 1, stdout is empty, and stderr names the stream
- [ ] Usage errors exit 2 with empty stdout and a usage line naming `pass-context.py`, for no argument, a first argument other than `check`, no unit, an unknown unit, an extra argument, and each of these caps: `-1`, `abc`, `1.5`, a cap with a trailing newline, and a cap of non-ASCII digits; the argument error and the cap error happen before the stream is read, and a bad cap is a usage error also when the stream env is empty (a test fails if `\d` or a `$`-anchored match accepts the trailing-newline or non-ASCII cap)
- [ ] For every case above, the `.py`'s exit code and stdout equal the archived `.sh`'s on the same inputs (the model's `sh` impl, which also covers the stderr patterns with the script name expanded)
- [ ] With `scripts/pass-context.sh` deleted, `agent-cap-guard.sh` still denies a launch when the stream is over the context cap and writes the `.cap` marker, and allows it when under (the existing guard tests keep their assertions; they fail if the guard's call line still names the deleted `.sh`)
- [ ] `test_drive_loop.py`'s cap test (the step that runs the real check) still passes with the stub calling the `.py`, and every other pre-existing test keeps its assertions (the implementer lists each test it edits)
- [ ] After the change, `commands/manage.md` and `commands/upgrade.md` name no `pass-context.sh`, and every call line in `commands/manage.md` runs `pass-context.py` through `python3` (review-checked prompt text; `test_allow_coverage.py` also fails if a call has no allow rule, and `test_pass_context.py`'s prompt-call test runs every call line the prompts hold)
- [ ] No comment or docstring under `scripts/` or `tests/acceptance/` outside `migrations/` names `pass-context.sh` (review-checked)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `python3 -m py_compile` passes on the new script and `bash -n`/`shellcheck -S warning` pass on the two edited shell files
- [ ] No INVARIANTS.md regressions

## Open questions

none

# ENG-271: Port agent-foreground-guard, tree-record, and pr-comments to Python

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the prompt call lines change in `agents/`, `references/`); Plugin paths stay portable (the changed calls keep `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; `pr-comments` only reads PR data through `gh api`, and none of the three opens or merges a PR)
- **Unverified assumptions**: `gh api --hostname <host> --paginate <endpoint> --jq <filter>` prints one filtered JSON value per line across pages, and a non-zero `gh` exit stops the script with that exit code (tests fake `gh`; the port passes `gh` the same argv the `.sh` does, so real `gh` sees no change); Claude Code runs a PreToolUse hook command given as `<python> <path>.py` the same as the `.sh` form, and reads its stdout JSON (no test can exercise it)
- **LOC estimate**: 70 (`scripts/agent-foreground-guard.py` about 20, `scripts/tree-record.py` about 30, `scripts/pr-comments.py` about 20; models, tests, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; the milestone design's "Ported script" contract and Behavior rules (port ordering, name in messages); `plans/M7.md` row H

## Context

M7 ports every `scripts/*.sh` to a stdlib-only `.py` that a total state-machine model proves equivalent. These three scripts are each under 50 lines and have no shell caller: `agent-foreground-guard` is a PreToolUse hook command that the drive loop builds per pass through the resolver, `tree-record` is called by prompts, and `pr-comments` is called by `retro-gather` through the resolver. The ports keep every exit code, output line, and quirk of the `.sh`.

## Scope

The port recipe and names come from the milestone design (Behavior rules, "port of `<name>`"; Ported script). Do the steps in this order, in one PR.

1. **Models.** For each script, add `tests/acceptance/models/<name>.json` and `tests/acceptance/test_<name>_model.py` (`ModelCase`, from ENG-264), passing on the live `.sh` before any `.py` exists. `origin.path` is `scripts/<name>.sh`; `origin.commit` is this PR's base tip. State and input ids, and how the argument space is split into inputs, are the implementer's. The cases each model must cover, from each script's header and existing tests:
   - `agent-foreground-guard` (`kind` one-shot, `exits` `[0]`): a launch whose `run_in_background` is the boolean false is allowed (no output); `true`, absent, null, and the string `"false"` are denied with the one-line PreToolUse deny JSON; empty stdin, non-JSON, a JSON array, a payload with no `tool_input`, and a `tool_input` that is not an object allow the launch with no output.
   - `tree-record` (`kind` one-shot, `exits` `[0, 1, 2]`): a clean tree prints only the `hash` line; a tracked edit and an untracked file print their porcelain lines then the `hash` line; a missing directory, a directory that is not a git work tree, and a repo whose `git diff HEAD` fails (no commits) exit 1 with no `hash` line; no argument and an empty argument exit 2 with a usage line naming the script.
   - `pr-comments` (`kind` one-shot, exit codes from the header and `set -euo pipefail`): zero PRs print nothing and call `gh` never; one and two PRs make three `gh api` calls per PR in the order comments, reviews, conversation comments, with the argv the `.sh` builds; a `gh` failure ends the script with `gh`'s exit code after the output already printed, and no later `gh` call is made; no arguments exit 1 (bash's unbound-variable exit). The model records the `.sh` behavior as it is. A fake `gh` on `PATH` (as `test_retro_gather.py`'s `FAKE_GH` does) records its argv for the state predicates.
2. **Ports.** Add `scripts/agent-foreground-guard.py`, `scripts/tree-record.py`, and `scripts/pr-comments.py`, each starting `#!/usr/bin/env python3`, run as `python3 <path>`, stdlib only. Each module docstring is the old header with the script's own `<name>.sh` changed to `<name>.py` (the guard's header also names `agent-cap-guard.sh`; that is another script, not yet ported, so it stays `.sh` and `agent-cap-guard`'s port edits it). Arguments, stdout and stderr lines, exit codes, and environment are unchanged, including the guard's identical deny text and key order, and `tree-record`'s use of `git` so git's own stderr still reaches the caller. Calls to `gh` and `git` are subprocesses with the same argv as the `.sh`. Any failure of a `git` command decides the exit, with no `hash` line printed (fail closed).
3. **Switch every caller, same PR.**
   - Prompt call lines and mentions: `references/common.md` (the `tree-record.sh` call line and the later `tree-record.sh` mention in the mutation-check steps), `agents/implementer.md`, `agents/acceptance-test.md` (`tree-record.sh` mentions), `agents/retro.md` (`pr-comments.sh` output). The call line takes the form `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.py" ...`, keeping the Plugin script calls shape.
   - `commands/upgrade.md`'s allow-rule check list, if it holds a line naming one of the three scripts at the base; none does today, so this is a rule for whatever ENG-268 adds before this lands.
   - Comments naming a script: the `pr-comments.sh` mention in the `scripts/retro-gather.sh` header comment (its source table's `pr-comments` row) changes to `.py`; `retro-gather.sh` is otherwise not edited, since it calls `pr-comments` through the resolver (`plugin.script_cmd`). `scripts/drive-loop.sh` is not edited: its header names the foreground guard with no extension, and it builds every guard hook command through the resolver per session. (respec 1)
   - Tests: `tests/acceptance/test_agent_foreground_guard.py` (`SCRIPT` and its `bash` subprocess call: run the `.py` under `sys.executable`), `test_tree_record.py` (`SCRIPT`), and `test_drive_loop.py`'s `session_hooks` helper (its expected guard commands follow what the resolver returns once the foreground guard has a `.py`; a guard with only a `.sh` keeps `bash <.sh>`). Any other test or text assertion that names one of the three `.sh` files changes to the `.py` name; a test not naming them keeps its assertions.
   - `test_retro_gather.py` (respec 1): `RetroCase.setUp`'s copy loop copies `scripts/pr-comments.py` in place of the `.sh`. `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` drops its `os.remove` of `pr-comments.sh` (the file no longer exists in the fake plugin dir) and keeps the rest: it writes its stub over the copied real `pr-comments.py` and keeps its argv and stub-output assertions, so it still proves the source runs whatever `pr-comments.py` holds, with the PR numbers `retro-gather` passes. (`pr-comments.py` is the new file item 2 adds, absent at the base.)
   - `test_drive_loop.py`'s `PluginUpdateTest` helpers (respec 1). These tests treat every name in `RESOLVED` (`lock` and the three guards) as present in the copied plugin, and at the base `script(name)` maps a resolved name to its `.sh`. Once the foreground guard is `.py` only, that path does not exist, so the rule is: `script(name)` returns, for a resolved name, the path of the form the copy holds (the `.py` when `<name>.py` exists there, else the `.sh`), so the removal tests (missing at start, removed during the debounce) remove the real file for every resolved name whatever its form. `test_lock_and_guards_serve_in_either_form` still serves every resolved name in each form: for a name the copy holds as `.py`, the `sh` row removes the `.py` and writes a `.sh` stand-in, as the `py` row does today with `py_form` for a `.sh` name. `test_guard_hooks_are_built_per_session` swaps a guard whose copy holds only the `.sh` (at this ticket's base `agent-cap-guard` and `agent-phase` qualify; pick one whose port is not this ticket), from `.sh` to `.py` between the sessions, and expects every other guard's command in its current form in both sessions, so the foreground guard's command is `python3 <copy>/scripts/agent-foreground-guard.py` in both. The same rule keeps working when a sibling port (lock, agent-phase) lands first.
   - Messages naming these scripts: searched the scripts, the bot, the hook, the docs, the README, the templates, and the tests for an output line that names `agent-foreground-guard`, `tree-record`, or `pr-comments` with an extension, and for a parser of one. None found (only the header comments above), so no message or parser change is needed here. `retro-gather`'s manifest name `pr-comments` and file `pr-comments.jsonl` are source names, not script names, and stay.
   - The docs and the README: no statement names the three scripts; nothing to edit.
4. **Delete** the three `.sh` files. The applied shell migrations stay as they are. The `allow` table is not edited (it already emits both forms).

**Out of scope:** `scripts/agent-cap-guard.sh`, `scripts/agent-phase.sh`, and `scripts/retro-gather.sh`'s own port; the `allow` table and `test_allow*.py`; fixing any behavior the models expose (a bug found goes to BACKLOG.md as a follow-up, the port keeps it); the applied shell migrations.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Each of the three models loads without `ModelError`, passes against the live `.sh` at the commit before the `.py` and the deletion, and passes for both impls (`py` from the `.py`, `sh` from the archive at `origin.commit`) once the `.sh` is gone; each `origin.commit` is this PR's base tip
- [ ] `agent-foreground-guard.py`: for every payload class in Scope item 1 the exit code is 0 and stdout is empty or the single deny line as listed; a test compares the deny line's bytes for a denied payload against the archived `.sh`'s output and they are equal; a test fails if the `"false"` string, an absent flag, or a null flag is allowed, and if any malformed stdin is denied
- [ ] `tree-record.py`: the hash it prints for each of a clean tree, a tracked edit, a binary tracked edit, an untracked file, and an untracked file whose name holds a space equals the hash the archived `.sh` prints for the same tree; editing an untracked file, a second edit of a tracked file, renaming an untracked file, and adding an untracked file each change the hash, and an ignored file never does
- [ ] `tree-record.py` exits 1 with no `hash` line for a missing directory, a plain directory, and a repo with no commits (a failed `git diff` is not hashed as empty input; a test fails if the diff's failure is ignored), exits 2 for no argument and for an empty argument (it never records the current directory), and the usage line names `tree-record.py`
- [ ] `pr-comments.py`: with a fake `gh` and two PR numbers, `gh` is called six times with the argv the archived `.sh` passes, in the `.sh`'s order (per PR: review comments, reviews, conversation comments) and a test fails if the calls are reordered or the PR number is dropped from a `--jq` filter; stdout is the concatenation of what `gh` prints
- [ ] `pr-comments.py` with a failing `gh` exits with `gh`'s exit code, makes no later `gh` call, and keeps the output already printed; with no arguments it exits 1; with a repo but no PR numbers it prints nothing and never calls `gh`
- [ ] With the three `.sh` files deleted, the existing guard, tree-record, and retro-gather suites pass against the `.py` files, and `test_retro_gather.py` still gets its `pr-comments.jsonl` content through the resolver with only the new `scripts/pr-comments.py` in its fake plugin dir (at the base the resolver finds no `.sh` there and the source fails)
- [ ] `test_drive_loop.py` still passes with the foreground guard's `--settings` hook command naming the `.py` while a guard that has only a `.sh` keeps its `bash <.sh>` form; every other pre-existing test keeps its assertions (the implementer lists each test it edits)
- [ ] (respec 1) With the foreground guard present only as `.py`, the `PluginUpdateTest` resolved-name tests still cover every resolved name: removing it at start or during the debounce stops or ends the loop naming it, the loop runs both passes with the copy holding only its `.sh`, only its `.py`, and ends `plugin-updated` with neither, and the per-session hook test sees the swapped guard's command change between the two sessions while the foreground guard's `.py` command is the same in both (at the base-plus-ports with the base helpers, these tests fail on the missing `agent-foreground-guard.sh`)
- [ ] After the change, `references/common.md`, `agents/implementer.md`, `agents/acceptance-test.md`, and `agents/retro.md` name no `tree-record.sh` or `pr-comments.sh`, and the call line in `references/common.md` runs `tree-record.py` through `python3` (review-checked prompt text; `test_allow_coverage.py` also fails if the call has no allow rule)
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `python3 -m py_compile` passes on the three new scripts and `bash -n`/`shellcheck -S warning` pass on the edited `scripts/retro-gather.sh` (respec 1)
- [ ] `tree-record.py` prints the same bytes and exit code as the archived `.sh` for a repo with `core.quotePath false` and an untracked file whose name is not valid UTF-8 (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope named a `drive-loop.sh` header edit that does not exist at the base, left out `PluginUpdateTest`'s `script()`/`py_form` helpers and the per-session swap test (all assume each resolved name is a `.sh`), and left out the retro-gather test that removes `pr-comments.sh`.
- Changed: dropped the `drive-loop.sh` edit and the second shell file from the lint criterion; added the helper rule (follow the form the copy holds, swap a guard still in `.sh`) with a criterion, and the retro-gather test's change.
- No branch work exists yet.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-271-review-6.md; passed tips: none; bounced tip: 2b0aa969c1970a29089e739e7a7725b873e3fdba

### Required fixes
- [x] scripts/tree-record.py:35 - Keep the `git status` listing as bytes (no `.decode()`), strip only trailing `\n`, and write it through `sys.stdout.buffer` before the `hash` line, so a raw non-UTF-8 path printed under `core.quotePath=false` matches the `.sh` output. Add a row to `test_hash_equals_the_shell_original_for_each_kind_of_tree` (`tests/acceptance/test_tree_record.py:59`) that sets `core.quotePath false` in the scratch repo and writes an untracked file named `b'\xff.txt'`, and compares stdout as bytes. It fails today (port rc 1, empty stdout; `.sh` prints `?? \377.txt` and the hash) and passes after the fix.
  criterion: new: `tree-record.py` prints the same bytes and exit code as the archived `.sh` for a repo with `core.quotePath false` and an untracked file whose name is not valid UTF-8
- [x] tests/acceptance/test_drive_loop.py:2074 - (text) Replace the docstring with: `"""Makes the copy hold a resolved name in \`form\` (\`sh\` or \`py\`): a copy already in that form is kept, else its file is replaced by a stand-in."""`

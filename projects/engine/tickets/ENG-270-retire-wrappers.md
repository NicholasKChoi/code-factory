# ENG-270: Retire the next.sh and design-ahead.sh wrappers

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (the prompt call lines of both scripts change in agents, commands, pipelines, and references together); Merging stays gated (Paths include scripts/** and agents/**; both scripts only read state and open no PR); Plugin paths stay portable (every edited call line keeps `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: `bash <old>/scripts/next.sh` and `bash <old>/scripts/design-ahead.sh`, run from the archive `Scratch.old_scripts` extracts at the pinned commit, `exec` the sibling `.py` in that same archive directory (the wrapper finds it by its own location, `dirname "${BASH_SOURCE[0]}"`) so the `sh` impl runs the era's `.py` and its era's helper modules; the `sh` impl needs the full history the model checker's CI change provides
- **LOC estimate**: 40 (about 14 message prefixes and `USAGE` in `next.py`, 5 in `design-ahead.py`, 6 call and message lines in `drive-loop.sh`, `merge-message.sh`, `pr.sh`, `stale-body.sh`, and 2 strings in `run-pass.py`; docs, prompts, models, and tests excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules ("port", "wrappers `next.sh`, `design-ahead.sh`"), "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row G

## Context

`scripts/next.sh` and `scripts/design-ahead.sh` are 4-line wrappers that `exec python3` the existing `next.py` and `design-ahead.py`. M7 retires every `.sh`, so this port adds no new `.py`: it models both scripts, points every caller at the `.py`, and deletes the wrappers, with the usage and error prefixes and every other message that names either script moving to the `.py` name.

## Scope

Follow the design's port order (Behavior rules, "port of `<name>`"): models first, then the `.py` text, then callers, then the deletion. `origin` of both models is the wrapper (`scripts/next.sh`, `scripts/design-ahead.sh`) at the PR base commit, per the design's wrapper rule. The `py` tests of a model whose `.py` already exists run from the start, so they fail until the prefix edit below lands in the same PR; only the PR's end state is checked.

1. **Models and model tests** (ENG-264's format and `ModelCase`): `tests/acceptance/models/next.json` and `tests/acceptance/test_next_model.py` (both new); `tests/acceptance/models/design-ahead.json` and `tests/acceptance/test_design_ahead_model.py` (both new). Each is total (ENG-264's rules) and holds every exit code the script's docstring documents: `next` 0, 1, 2; `design-ahead` 0, 1, 2, 3. Splitting the argument space into states and inputs is the implementer's, with these cases required:
   - `next`: every subcommand form (pick, `lean`, `candidates`, `report`, `gaps`); each documented exit 1 cause (missing or empty project argument, an unreadable state file) and exit 2 cause (project not a directory, unknown subcommand, wrong argument count, bad id or agent, an agent not of the counter's form, a count that is not a positive integer); a pick transition per distinct stdout shape (three lines, four lines with `then:`).
   - `design-ahead`: `start`, `record`, `adopt`, `commit`; the refusals (exit 3) and the bad-step, bad-argument, bad-project exits (2); the unreadable-state exit (1).
   - Every stderr line that names the script uses `{script}`, so one pattern holds for `next.sh` under the `sh` impl and `next.py` under the `py` impl.
2. **`.py` text**: in `scripts/next.py` and `scripts/design-ahead.py`, the module docstring (the old header with each `next.sh` or `design-ahead.sh` changed to `.py`, including the "Callers run it through scripts/<name>.sh" sentence, which becomes a statement that callers run the `.py`), the `USAGE` constant, and every stderr message prefix (`next.sh:` and `design-ahead.sh:`). Arguments, stdout lines, and exit codes do not change.
3. **Callers** (every site found by searching the whole repo for `next.sh` and `design-ahead.sh`, the frozen migrations excluded; the search found no match in the docs, the README, the templates, the bot, or the hook):
   - Prompt call lines (`bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" ...`, `design-ahead.sh adopt|start|record|commit`) become `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py" ...`, and every prose mention changes to the `.py` name. Sites found (examples; the rule is every site): `commands/manage.md` (the `report` calls, the step 2 call, the `pick:` log-line template, the design-ahead adopt line), `commands/upgrade.md` (the allow-rule check list entry `next.sh`; its call-denied text), `pipelines/milestone.md` (Design ahead: `start`, `record`, `commit`, `adopt`), `references/manage/drive.md`, `lean.md`, `merge.md`, `prs.md`, `questions.md`, and `agents/tech-lead.md` (the `next.sh` exit text in the body-report lines). `commands/manage.md` and `references/manage/*.md` are held to byte caps by `test_load_budget.py`; `bash "` to `python3 "` lengthens each call line, so the implementer runs that test and does not raise a cap.
   - Shell callers: `scripts/drive-loop.sh` (the pick call line; the literal-path existence list the plugin-updated check keeps next to its call lines, whose `next` entry now names `next.py`; its header and comments), `scripts/merge-message.sh` (the counter call line), `scripts/pr.sh` (the stale-body path call line), each changed to `python3 "<dir>/next.py"`, with the file's header text that names it. `stale-body.sh` has no call, only message text (item 4).
   - Python callers go through `script_cmd` and need no change; docstrings and comments in `scripts/open-pr.py`, `scripts/run-pass.py`, `scripts/verdict.py` name `next.sh` and change to `next.py`.
   - `tests/acceptance/`: every test that runs, copies, or stubs either wrapper (examples: `test_next.py`, `test_next_chat.py`, `test_next_state_reads.py`, `test_design_ahead.py`, `test_drive_loop.py`, `test_merge.py`, `test_merge_message.py` (its fake plugin dir stub), `test_allow_coverage.py` (a prompt-line fixture)) names the `.py`; assertions keep their expected values except the message text item 4 changes. A fixture line that stands for a log written by the old script (examples: `test_control.py`, `test_automerge.py`, `test_run_pass.py`, `test_drive_end*.py`) may keep the `.sh` form where its reader accepts both.
4. **Messages that name `next.sh`** (owner rule: change to `next.py` in this port; every parser accepts both forms):
   - `drive-loop.sh` log lines `pass <n> not run: next.sh pick ...`, `pass <n> skipped next.sh pick ...`, and `stopped: two passes in a row changed nothing despite next.sh pick ...`.
   - `scripts/drive-end.py` `NOT_RUN` (the parser of the first line) already matches both `next.sh` and `next.py` at the base, and `test_drive_end.py` already has `.py` rows; no edit there (respec 1). The implementer greps the scripts, the bot, and the hook for any other reader of these three lines (none was found at the base) and makes each accept both forms.
   - `merge-message.sh` failure texts `next.sh exited <code>` and `next.sh printed no path`; `pr.sh` `unsaved (next.sh exit <c>)` on its stdout; `stale-body.sh` header text and the `needs-you: PR #<n> body rewrite unsaved (next.sh exit <code>)` line `unsaved` logs; `run-pass.py` `next.sh report <id> <agent>: no path`. Their readers (`stale-body.sh` scanning for `body rewrite unsaved`, `automerge.py`, `gate.py`, `verdict.py`, the `tech-lead.md` report line `unsaved <next.sh exit>`) match on the `unsaved` text or the exit number, not the script name; the implementer confirms and edits any that match the name.
5. **Delete** `scripts/next.sh` and `scripts/design-ahead.sh`. `origin.commit` in both models is the PR base. `allow`'s table needs no edit (it already emits the `.py` rule always and the `.sh` rule only while the file exists).

**Out of scope:** any new `.py` file; `scripts/allow.*` and `test_allow*.py` beyond the fixture line above; `migrations/*.sh` and `migrations/*.md` (frozen); the other scripts' own names in messages (`discovery.sh due exited`, `lock.sh`, `merge.sh`), which change in their ports; the exec bit and shebang of `next.py` and `design-ahead.py`; fixing behavior the models expose (it goes to BACKLOG.md).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `test_next_model.py` and `test_design_ahead_model.py` pass for the `py` impl and the `sh` impl (the wrapper at `origin.commit`, run from the history archive since the live wrapper is deleted); each model loads and is total, and covers every exit code in its script's docstring. The usage and error cases (unknown subcommand, missing project, bad id or agent, bad count, unknown step) assert a stderr pattern built from `{script}`, so a `next.sh:` or `design-ahead.sh:` prefix left in the `.py` fails the `py` tests.
- [ ] `scripts/next.sh` and `scripts/design-ahead.sh` do not exist; ENG-264's missing-model check reports neither name; `script_cmd("next")` and `script_cmd("design-ahead")` return the `.py` commands; `allow --print` lists the `.py` rules for both and no `.sh` rule for either.
- [ ] A `drive-loop.sh` run in a fake plugin root that holds `next.py` and no `next.sh` takes its picks from `next.py` and runs its passes: a `pick: wait` or `drained` stub ends the loop with the log line naming `next.py`, and a stub that prints `forced: yes` with a pass that changes nothing logs `pass 1 skipped next.py pick ...` then the `stopped:` line naming `next.py`. A loop whose root has `next.py` removed ends with `plugin-updated`; a root with `next.py` and no `next.sh` does not (a test fails if the existence list still names `next.sh`).
- [ ] (respec 1) `drive-end.py` is unchanged and its existing `.py`-form rows keep passing; fixture lines in the drive-end tests that stand for old logs keep the `next.sh` form, which still classifies. Any other reader of the three drive-loop log lines that Scope finds accepts both forms. No new drive-end test is required, since the base already accepts both.
- [ ] `merge-message.sh` and `pr.sh` run `next.py` for the counter and stale-body path calls (a copied plugin dir holding a recording `next.py` stub and no `next.sh` sees the call with the `report pr-<n> merge-body` / `stale-body` arguments); their failure texts name `next.py` (`next.py exited <code>`, `next.py printed no path`, `unsaved (next.py exit <c>)`); `stale-body.sh unsaved` logs a line whose parenthesis names `next.py` and a later `check` still counts that line as an open unsaved body.
- [ ] `run-pass.py`'s no-path error names `next.py report <id> <agent>`, and its report-path and gaps launches run the `.py` (a copied plugin dir with only `next.py`).
- [ ] No file under `agents/`, `commands/`, `pipelines/`, `references/`, or `docs/` names `next.sh` or `design-ahead.sh`, and each prompt call line of either script uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/<name>.py"`; `commands/upgrade.md`'s allow-rule check list entry names `next.py`. (review-checked text)
- [ ] Every pre-existing test of `next`, `design-ahead`, `drive-loop`, `drive-end`, `merge-message`, `pr`, `stale-body`, and `run-pass` keeps its expected values; the implementer lists each edited test, and an edit changes only a path, a stub name, or a message text item 4 renames.
- [ ] The full acceptance suite (`scripts/test-parallel.sh`), `test_allow_coverage.py`, and `test_load_budget.py` pass; `bash -n` and `shellcheck -S warning` pass on `drive-loop.sh`, `merge-message.sh`, `pr.sh`, and `stale-body.sh`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope item 4 and criterion 4 asked for a `drive-end.py` `NOT_RUN` edit and a test that fails at the base, but the base already accepts `next.sh|py` and has `.py` rows.
- Changed: dropped the `NOT_RUN` edit and its LOC; criterion 4 now only keeps existing rows passing and requires other readers to accept both forms.
- No branch work exists; nothing else changes.

# ENG-290 review 8

Branch `eng-290-port-agent-phase`, tip `5461df46df2bd3bbea1967bb63555f2f79ec1617`, base `origin/main` 979b61a (merge base, not stacked). Full review (first review of this ticket).

## Blocking findings

- `scripts/agent-phase.py:46` - correctness - The port changes the phase recorded for a payload whose `subagent_type` or `description` holds U+0000. The `.sh` printed the text into `$(...)`, where bash drops NUL bytes, so it recorded the phase with each NUL removed. The `.py` passes the NUL in the `subprocess.run` argv, which raises `ValueError: embedded null byte`. The bare `except Exception` swallows that, so no phase is recorded. Reproduced by running the base `.sh` (from 979b61a, beside the branch's `lock.py`) and the branch `.py` against the same `PhaseCase` lock (phase `before`):
  - `payload(subagent_type="review", description="a\u0000b")`: sh records `drive-loop pass 3 of 20: review - ab`; py leaves `before`.
  - `payload(subagent_type="rev\u0000iew")`: sh records `drive-loop pass 3 of 20: review`; py leaves `before`.
  - In both cases the sh run also printed bash's `warning: command substitution: ignored null byte in input` on stderr. That is bash's own diagnostic, not a line the header documents, and criterion 2 requires empty stderr, so the port should not reproduce it.
  The input can occur in production. Claude Code serializes the model's `tool_input` as JSON, and a model-written description containing `\u0000` reaches the hook as a NUL character. The ticket says the phase text is "those of the `.sh` heredoc moved into the module", and the design says "A port never fixes behavior", so a dropped phase update is a regression against the contract.
  - Direction: after the 120-character cut (bash dropped NULs after Python's cut), drop them with `text = text.replace("\0", "")`, and keep the output empty.
  - Add a `test_phases` row `("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab")`. Its precondition is phase `before` (setUp). It fails on removing that `replace` at `scripts/agent-phase.py`: the phase stays `before` instead of becoming `drive-loop pass 3 of 20: review - ab`.
  - criterion: new: A `subagent_type` or `description` holding U+0000 records the phase with each NUL removed after the 120-character cut, as the `.sh` did (bash drops NUL bytes from a command substitution), with exit 0 and empty stdout and stderr; a test fails if the `.py` records nothing for it.

## Acceptance criteria

1. pass - `models/agent-phase.json` sets `origin.path` to `scripts/agent-phase.sh` and `origin.commit` to 979b61a, which is the PR base tip. Every state is reachable through the transitions or initial set, and every (state, input) pair is covered once: 3 starting states x 20 inputs, plus 6 target-only states covered by `impossible` entries. The implementer's record has the 120-character cut, prefix strip, blank-description, whitespace-collapse, and empty-variable breaks each failing a model test (modelcheck.py:381). Per the record, it passed on the live `.sh` before the `.py` existed and on both impls now. I did not run it (review runs no acceptance tests).
2. pass (by reading and the record) - `hook()` (test_agent_phase.py:35) asserts `(0, b"", b"")` on every run. The no-lock-script test (:80), the lock-fails rows ("another owner's lock", "no lock owner at all"), and the payload-error rows cover the cases. The record has breaks failing :35: `stdout=DEVNULL` removed, `stderr=DEVNULL` removed, and the narrowed except.
3. pass - `test_the_owner_reaches_the_lock` (:117) and the `test_phases` rows show the holder's id moves the phase from `before`. The "another owner's lock" row shows another owner's id leaves it. The fake-lock rows (:98) check that `CODE_FACTORY_LOCK_OWNER` reaches the call. Owner-dropped break failing :119 is recorded.
4. pass - the row "nesting past the recursion limit" (`"[" * 100000`) in `test_nothing_recorded` and the model's `deep-nesting` input. The narrowed-except break is recorded failing.
5. pass - the original `test_phases` / `test_nothing_recorded` rows keep their expected values. Only `SCRIPT` and the interpreter changed. The `hook` helper now also asserts empty stderr, which criterion 2 requires.
6. pass (by reading) - `session_hooks()` (test_drive_loop.py:1061) builds the commands through `guard_command`, which picks the `.py` when it exists. Not edited, which is correct: it already resolves `agent-phase.py` once the `.sh` is gone. The implementer reports all 82 drive-loop tests pass.
7. pass (by reading) - `PluginUpdateTest.script` (:2071) prefers `.py`, `as_form` (:2078) writes its own `.sh` stub, and `hooks()` (:2295) uses `guard_command` for every guard except the swapped one. Earlier ports already applied the Scope rule, so no edit was needed.
8. pass - I read the module docstring against the base header with `agent-phase.sh` changed to `agent-phase.py`: the text is identical. `py_compile`, `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.py` pass in my scratch (commands.lint). The full suite, per the implementer's record, passed at an earlier commit, and the later commits change only `test_agent_phase.py`, which was rerun alone.
9. pass - `grep -rn agent-phase` outside `migrations/` finds only `drive-loop.sh:35` and `:249`, both now naming `agent-phase.py`, the guard name lists, and the model's `origin.path`.
10. pass - the implementer's report lists the tests it edited (`test_agent_phase.py`) and states that `test_drive_loop.py` was not edited.
11. pass - see Invariants.

## Invariants

- Merging stays gated: holds. The script runs only `lock phase` and makes no `gh` call.
- Rules agree across agents / Plugin paths stay portable: no prompt is touched, so both hold.
- State upgrades are never skipped: no template, state format, or layout change, so it holds.
- No owner answer is lost: no `bot/` change, so it holds.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-290-implementer-7.md` exited 0 with no item lines. It skipped `models/agent-phase.json` as an unrecognized kind, which is expected; the model rows are in the record's last table. Reading the record:

- Every name claim of `test_a_plugin_root_without_a_lock_script_exits_quietly`, `test_the_lock_is_called_only_with_a_project_and_a_prefix` (with a project, with a prefix, whitespace counts as set), and `test_the_owner_reaches_the_lock` has a claim row.
- Each claim row's failing line is that test's own assertion.
- Each added row's break is a realistic wrong implementation: `.strip()`, a narrowed except, or a dropped encode check.
- No break was run against code that changed after it was recorded (hash at the tip).

## Bot reconciliation

No `reviewBot` block in REPO.md, so this section does not apply.

## Non-blocking notes

- `scripts/agent-phase.py:28` drops the `.sh`'s explicit `isinstance(tool_input, dict)` check and relies on `.get` raising `AttributeError` for the other JSON types, which the bare except catches. The behavior is the same, since no other JSON type has `.get`. The sibling port `scripts/agent-foreground-guard.py:31` keeps the explicit check.
- `scripts/agent-phase.py` encodes the argv with the filesystem encoding; the `.sh` encoded it with stdout's encoding. They differ only when `PYTHONIOENCODING` names a non-UTF-8 codec, which nothing in the factory sets. Probe with `PYTHONIOENCODING=latin-1`, description `café`: sh records `caf\udce9`, py records `café`.
- `tests/acceptance/test_agent_phase.py:117` `test_the_owner_reaches_the_lock` runs the same input and expected phase as the `test_phases` row "no description". It is redundant but can fail.
- `tests/acceptance/test_agent_phase_model.py:188-190` has three blank lines before `if __name__`. Siblings have two (`test_agent_foreground_guard_model.py`).
- `scripts/agent-phase.py:50`: the comment line is about 115 characters, longer than the module's other lines (about 100).

## Coverage

- Reviewed: `scripts/agent-phase.py`, the deleted `scripts/agent-phase.sh` (base), `scripts/drive-loop.sh` (comment edits), `tests/acceptance/models/agent-phase.json`, `tests/acceptance/test_agent_phase_model.py`, `tests/acceptance/test_agent_phase.py`, and the `test_drive_loop.py` helpers named in Scope 3 (unchanged).
- Probe: a throwaway unittest in my review scratch compared the base `.sh` and the `.py` on NUL, trailing-space-at-cut, `tool_input` null, a bare `code-factory:` agent, an astral character, and a latin-1 stdout encoding. Only NUL (blocking) and latin-1 (note) differ. The probe was deleted afterwards.
- commands.lint passed in the scratch.
- REPO.md Review checklist:
  - Every diff: no REPO.md or state format change.
  - Scripts: the usage header matches (no arguments, exit 0); no git commands; nothing under systemd; no destructive step.
  - Engine prompts, Bot, Hook: not touched.
- UI inspection: not run; there is no browser UI and `commands.preview` is empty.
- Not run: the acceptance and model tests (by rule). They are judged from the code and the implementer's record.

## Required fixes

- [ ] scripts/agent-phase.py:46 - After the 120-character cut, drop NUL characters (`text = text.replace("\0", "")`) so a `subagent_type` or `description` holding U+0000 records the phase as the `.sh` did, with nothing printed. Add the `test_phases` row `("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab")`. It fails when that `replace` is removed: the phase stays `before` instead of `drive-loop pass 3 of 20: review - ab`.
  criterion: new: A `subagent_type` or `description` holding U+0000 records the phase with each NUL removed after the 120-character cut, as the `.sh` did (bash drops NUL bytes from a command substitution), with exit 0 and empty stdout and stderr; a test fails if the `.py` records nothing for it.

## Verdict
verdict: REQUEST_CHANGES
tip: 5461df46df2bd3bbea1967bb63555f2f79ec1617
text-only: no

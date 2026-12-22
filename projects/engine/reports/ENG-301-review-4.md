# ENG-301 review 4

- Branch `eng-301-port-decided`, tip `dd35144d07fddd3964b0f1d324eddbe3eafe39fb`, base `origin/main` = `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`.
- This was a full review, not a delta: no earlier review of this ticket exists.
- I reviewed in scratch `review-eng-301-port-decided`.
- Diff (7 files):
  - `scripts/decided.sh` renamed to `scripts/decided.py`.
  - New `tests/acceptance/models/decided.json` and `tests/acceptance/test_decided_model.py`.
  - `tests/acceptance/test_decided.py` edited.
  - `agents/research.md`, `commands/upgrade.md`, `templates/QUESTIONS.md` edited.

## Blocking findings

None.

## Acceptance criteria

1. **The model loads, is total, and passes for `py` and `sh`: pass.**
   - `load_model` loads it (52 transitions), and its `origin.commit` is the PR base.
   - The pairs are 6 states x 12 inputs = 72. The 4 usage transitions on `*` cover 24 of them, and 48 single-state transitions cover the rest. There are no gaps and no double covers.
   - The implementer's run records 149 passing tests, both impls included. I ran no acceptance test, per the gate rules.
   - The `sh` impl runs the base `decided.sh` from `git archive`, with `bot/` added by the `_sh_path` override.
2. **Required transitions: pass.** Each one is in the model:
   - all three sources: `task-full`
   - task only in `ARCHIVE.md`: `archived-full`
   - milestone id: `milestone-full`
   - `backlog`: `backlog-full`
   - no design file: `task-no-design` and `milestone-no-design`
   - several ids, each line once: `several-full` (6 lines, while `stream_problem` checks the line count)
   - first token only: `first-token-full` / `gloss-word-full`
   - unreadable or malformed file: `*-bad-encoding` / `*-bad-table` (exit 1)
   - no `PROJECT.md`: `*-no-project-md` (exit 1)
   - usage errors: `usage-none`, `usage-dir-only`, `usage-empty-id`, `usage-empty-dir` (exit 2)
3. **Usage exits 2 and names `decided.py`; a missing `PROJECT.md` exits 1 and names the file: pass.**
   - `test_decided.py:136` checks exit 2 on all four usage argument sets.
   - The model's usage stderr pattern `^usage: {script} ...` expands to `decided.py` for the py impl (`modelcheck.stream_problem`).
   - `test_decided.py:143-144` checks exit 1 and the path, and the model's `^{script}: .*PROJECT\.md not found$` checks the name.
   - Breaks recorded: usage text changed to `decided.sh`, and missing PROJECT.md exiting 2. Both failed.
4. **Same stdout as the base `.sh`: pass.**
   - Line patterns are matched pairwise and in order, with an exact count.
   - Breaks recorded for `sorted(out)`, removing the once-only check, and `strip()` in place of whitespace folding (with `SPACED` holding three spaces and a tab). Each failed.
5. **Works from another working directory: pass.**
   - `test_decided.py:145-150` runs with `cwd=elsewhere`.
   - Breaks recorded: `here = os.getcwd()` fails line 149, and a cwd-relative design read fails line 150.
6. **Existing tests keep their assertions: pass.**
   - Only the script path changed, at `test_decided.py:79` (the `decided` helper) and `:136`. Scope 4 allows this.
   - The implementer's report lists both edits.
7. **No `decided.sh` left in prompts, templates, or docs: pass.**
   - `git grep decided\.sh` finds only the model's `origin.path`.
   - `agents/research.md:60` is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/decided.py" "$PROJECT_DIR" <the item's blocks ids>`.
8. **Lint, load-budget, and allow-coverage pass: pass.** I ran `commands.lint` in the scratch: exit 0. That covers `bash -n`, `py_compile`, allow-coverage (20 OK), load-budget (8 OK), and migration-check. shellcheck was absent locally and skipped, per Tooling gaps.
9. **No INVARIANTS.md regressions: pass** (below).

## Invariants touched

- **Rules agree across agents: holds.**
  - `research.md:60`, `upgrade.md:59`, and `templates/QUESTIONS.md:36` all name `decided.py`.
  - The research agent's non-zero-exit handling is unchanged and agrees with the docstring's last paragraph.
  - `allow.py:60` already lists `decided`.
- **Plugin paths stay portable: holds.** The call keeps `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped: holds.** In `templates/**`, only a comment's script name changed: no field, format, or layout change, so no migration is needed.
- **Merging stays gated: holds.** `decided.py` runs no subprocess and no `gh` call.
- **No owner answer is lost: holds.** Nothing under `bot/` changed, and `board` is imported read-only.

## spec-checklist

- **Key surfaces:** none touched.
- **Out of scope:** respected. No migration, allow-table, research-use, or `.sh` behavior change.
- **Invented constants:** none.
- **Naming:** fine.
- **Engine invariants:** checked above.
- **`${CLAUDE_PLUGIN_ROOT}` form:** kept.
- **Design (M7 Ported script):**
  - The docstring is the old header verbatim except the name. It is a raw string, so `\t` stays literal.
  - It has a `#!/usr/bin/env python3` shebang, no exec or subprocess, and import paths from `__file__`.
  - Messages name the `.py`, and `origin.commit` is the PR base.

## Mutation record

- `mutation-items.sh check` over `origin/main..` with `ENG-301-implementer-3.md` printed no finding, only the stderr skip of `models/decided.json` (a non-test kind).
- The hash `4bce53b286df0e5e` is current at the tip.
- I read the four items (`test_decided.py:136`, `:145`, `:149`, `:150`). Each failing line is the item's own assertion.
- The test at `:145` has claim rows for both of its claims:
  - "imports resolve": the `../bot` insert removed, which fails `:149`.
  - "from another working directory": a cwd-relative design read, which fails `:150`.
- The rejected-alternative breaks are present: the `getcwd` import path, the cwd-relative read, and any-token `blocks`.
- `test_decided_model.py` adds no listed items, since its tests are generated. Its model transitions are covered by the JSON-row breaks listed in the report.
- No acceptance-test report exists, so I used no `--skip-hash` and no `--skip-item`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- **`tests/acceptance/test_decided_model.py:46-59`:** the `_sh_path` override runs its own `git archive <commit> bot` + `tar -x`, with cleanup on failure. That copies `fixture._extract_scripts` (`fixture.py:187-197`), which extracts `scripts` only.
  - The implementer reported this as out of scope. It works and is correct as written.
  - `scripts/retro-gather.sh:33` also imports from `../bot`, so its port will need the same thing.
  - Suggest a BACKLOG item: have `Scratch.old_scripts` extract `bot/` too (the design names `fixture.py` `old_scripts` as the seam), then drop this override.
- **`scripts/decided.py:33`:** `sys.path.insert(0, here)` is now redundant. Python already puts the script's directory first on `sys.path` for `python3 <path>`. The ticket said to move the body in unchanged, so leaving it is fine.
- **`scripts/decided.py` file mode:** the mode went from 100644 to 100755. Other `scripts/*.py` files are mixed (`allow.py` and `link.py` are 755, most are 644). The design says nothing relies on the exec bit, so this is harmless.

## Coverage

- **Files read in full:**
  - `scripts/decided.py`, and the base `decided.sh` through the diff
  - `tests/acceptance/models/decided.json`, `test_decided_model.py`, and the `test_decided.py` diff and its helpers
  - the `research.md`, `upgrade.md`, and `QUESTIONS.md` hunks
- **Read for context:**
  - `modelcheck.ModelCase` (`_sh_path`, `_run_transition`, `stream_problem`)
  - `fixture.Scratch.run`, `old_scripts`, `_extract_scripts`
  - `test_checkout_model.py` and `test_allow_model.py`, as sibling models
  - `allow.py`'s header, as a sibling port
  - `design/M7.md`: Ported script, State machine model, Behavior rules
- **REPO.md review checklist:**
  - Every diff: done. No REPO.md field, no migration needed, plugin paths kept, rules consistent.
  - Scripts: done. The header matches the argument parsing, there is no git command, no systemd/bot environment use, and no destructive step.
  - Engine prompts: done. The call is a bare Bash call, launched by the research agent with `PROJECT_DIR`.
  - Bot and Hook: not touched.
- **LESSONS:** the script-contract lesson holds, since the header states line forms, exits, and the caller's action. The git-version lesson holds too: the model test only uses `git archive` at a pinned commit.
- **UI inspection:** not run. `commands.preview` is empty and the diff has no browser UI.
- **Not run:** acceptance tests, per the gate rules. I relied on the implementer's run record for criteria 1, 4, and 5.
- **LSP:** not available.

## Verdict

verdict: APPROVE
tip: dd35144d07fddd3964b0f1d324eddbe3eafe39fb

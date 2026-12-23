# ENG-295 review 8

Branch `eng-295-port-init-state`, tip `9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa`. Two commits on base
`origin/main` `5351180519d178bd78d64707de780835537982d9` (not stacked; base unchanged after a fetch). Full
review after rework 1. The bounced tip was `5f00606`, not a text-only bounce. Scratch:
`worktrees/review-eng-295-port-init-state`.

## Blocking findings

None.

## Rework 1 Required fixes

1. `scripts/init-state.py:32-42`: landed. `entry` is built with `os.fsencode`, the file is read with `"rb"`
   and `split(b"\n")`, and the entry is appended with `"ab"`. The test is
   `tests/acceptance/test_init_state.py:42`. It writes `b"caf\xe9.txt\n"`, runs `init` twice with
   `check=True`, and asserts the exact bytes `b"caf\xe9.txt\n/.claude/code-factory/\n"`. It skips the
   "entry absent" precondition the direction asked for. The test itself writes the file's literal bytes
   on line 45, so that assertion would only restate a literal (common.md Tests). Not a finding.
   Probe `/tmp/claude/review-ENG-295/probe8.sh` at the tip: exit 0 on both runs, and the bytes are
   `caf\351.txt\n/.claude/code-factory/\n`.
2. `scripts/init-state.py:16-19`: landed. `quiet` and the `DEVNULL` branch are gone, so git's stderr
   always passes through. No caller passed `quiet`.

## Acceptance criteria

1. pass. The model and its test are unchanged since review 6. It loads, covers every Scope item 1 case,
   `exits` is `[0, 1, 128]`, and `origin.commit` `5351180` is the base tip.
2. pass. Unchanged since review 6. Transition `origin` (both sources hold the branch, with different
   markers) fails if the origin check is skipped or the order is swapped.
3. pass. The `.gitignore` bytes are checked exactly. The `again-*` transitions keep one exclude entry.
   `linked-*` fail under `--show-toplevel`. `created-outside` requires no entry. The binary rewrite keeps
   whole-line matching (`split(b"\n")`, like `grep -x`).
4. pass. `sync-config`, `legacy-lists`, and `legacy-again` are unchanged. In `main`, the exclude entry is
   still written before the `.git` check (`init-state.py:89`).
5. pass. `no-arg` and `no-repo` exit 1 and 128. `test_failed_clone_...` (line 71) checks exit 7, no
   `cloned:` line, and no state dir.
6. pass. The shebang is `#!/usr/bin/env python3`. The docstring names only `init-state.py`. The fixture
   runs the file through `sys.executable`. `test_init_state_model.py:335` asserts the `.sh` is gone and
   the `.py` exists.
7. pass. `fixture.py:170` runs `scripts/init-state.py`. The only edit to an existing `test_init_state.py`
   case is the `init` path.
8. pass. `EXEMPT` is keyed `init-state.py` and `allow.py`. `test_allow_coverage` gave 20 OK.
9. pass. A `git grep init-state.sh` over `commands/ references/ agents/ pipelines/ docs/ templates/
   README.md` finds nothing. `commands/init.md:22` uses the `python3 "${CLAUDE_PLUGIN_ROOT}/..."` form.
10. pass. The usage message names `init-state.py`. A grep of `scripts/ bot/ hooks/ tests/` finds no
    reader of an `init-state.sh` message. The remaining hits are the model's `origin.path`, the
    gone-check assertions, and `migrate-state.sh:2`, which is out of scope.
11. pass. The pre-existing test edits are only the Scope item 3 renames. `commands.lint` exited 0, with
    `test_load_budget` 8 OK.
12. pass. Rework 1 criterion: the test at line 42 and the probe above. Under the text-mode break, the
    first `init` exits 1 and `check=True` fails at line 46 (implementer-7 record).
13. pass. See Invariants.

## Invariants

- State upgrades are never skipped: holds. The rework changes only how the exclude file is read and
  written (now as bytes), so the layout, the `.gitignore`, and the config keys are the same.
- Rules agree across agents: holds. `commands/init.md` is the only prompt that names the script.
- Plugin paths stay portable: holds.
- Merging stays gated: holds. The script runs only `git`.
- No owner answer is lost: not touched.

## Spec checklist

The Key surfaces, Out of scope, open-question, naming (the dead `quiet` is now removed), state-layout,
`gh pr`, and plugin-path items all hold.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-295-implementer-5.md ENG-295-implementer-7.md`
exited 0. It printed only the skip note for the model JSON, and the hash is current. No acceptance-test
report exists, so neither `--skip-hash` nor `--skip-item` applies. I read the rows:

- The new item at line 42 has claim rows for "exits 0" (line 46, the `check=True` exit check) and
  "entry once" (line 49, under the break that drops the already-present check).
- The line 71 rows were re-run at the new line numbers.
- The report 5 rows for `test_init_state_model.py:335-354` break file presence, the shebang, and the
  docstring. The rework did not touch that code, so those rows still stand.
- The report 5 model-claim breaks of `exclude_state_dir` (always append, always add) were run on the
  text-mode code. Each is still a valid break of the same predicate on the binary code.

## Lint

`commands.lint` exited 0: `bash -n`, `py_compile`, `test_allow_coverage` (20 OK), `test_load_budget`
(8 OK), and `migration-check.py`. shellcheck is not installed locally, so the command skipped it. The diff
adds no `.sh`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section did not run.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `tests/acceptance/test_init_state.py:46`: the "exits 0" claim fails through `check=True`, which raises
  `CalledProcessError` rather than an assertion. It fails on the claim's own check, and fixture-wide
  `check=True` is the house pattern.
- These review 6 notes still stand and are not blocking: the `os.getcwd()` vs `$PWD` difference on a
  symlinked cwd with a relative argument; the unquoted `{real}` in the stub at
  `test_init_state.py:76`; and signal exit codes (256-N vs 128+N).
- `scripts/init-state.py:18`: `git(..., text=True)` would raise on a repo path that is not valid UTF-8
  in `rev-parse` output, where the `.sh` would not. This is an edge case and is not reproduced as a
  production case.
- Out of scope, already known: `scripts/migrate-state.sh:2` still says "older init-state.sh".

## Coverage

Reviewed the whole diff:
- `scripts/init-state.py`, compared line by line with the base `scripts/init-state.sh`.
- `scripts/code-repo.py`, `commands/init.md`, and `docs/guide.md`.
- `tests/acceptance/fixture.py`, `test_allow_coverage.py`, `test_init_state.py`,
  `test_init_state_model.py`, and `models/init-state.json`.

REPO.md Review checklist: I applied Every diff, Engine prompts (`commands/init.md`), and Scripts. The
script has no destructive step. There is no REVIEW.md. I ran no acceptance tests; the only run was a
direct script probe.

## Verdict
verdict: APPROVE
tip: 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa

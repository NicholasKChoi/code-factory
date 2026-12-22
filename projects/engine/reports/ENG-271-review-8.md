# ENG-271 review 8 (rework 1)

- Branch `eng-271-port-small-three`, tip `ca6d284ce1985ae3c63510986294ee96ee3f6dfb`. Base `origin/main` c4a1099 (merge base; not stacked). The task checkout's HEAD is the same tip and its tree is clean.
- I bounced the previous tip, `2b0aa96`, in review 6. That rework was not text-only. I re-reviewed the delta `2b0aa96..ca6d284` in full and re-ran the branch-wide checks: the mutation-items check over `origin/main`, and lint.
- The delta touches three files: `scripts/tree-record.py`, `tests/acceptance/test_tree_record.py`, and the `as_form` docstring in `tests/acceptance/test_drive_loop.py`. Everything else is byte-identical to the tip review 6 checked.

## Blocking findings

None.

## Required fixes from review 6

1. `scripts/tree-record.py:35`: **landed**.
   - The status listing stays bytes (`.rstrip(b"\n")`, the same trailing-newline strip `$(...)` does).
   - The listing and the `hash` line are both written through `sys.stdout.buffer` (`:55-56`). The order is unchanged, and no text-mode write goes to stdout, so no flush ordering issue arises.
   - My probe (`/tmp/review-ENG-271/probe8.sh`) set up a repo with `core.quotePath false`, a tracked edit, an untracked `b'\xff.txt'`, and an untracked `b'caf\xc3\xa9 \xfe.txt'`. The archived `.sh` and the port both exit 0, and `cmp` reports identical stdout bytes.
   - The new table row (`test_tree_record.py:87`) compares `(returncode, stdout bytes)` for every row (`:94-95`). The implementer's record shows it failing on the strict-decode base behavior at `:95`.
2. `tests/acceptance/test_drive_loop.py:2074`: (text) **landed verbatim**. The facts it keeps are a resolved name, `form` being `sh` or `py`, and replacement by a stand-in otherwise. All three are present, and the early return at `:2076-2077` makes the new sentence true.

## Acceptance criteria

1. Models load, pass on the live `.sh`, pass on both impls, and `origin.commit` is the base tip: **pass**. Unchanged since review 6.
2. `agent-foreground-guard.py`: **pass**. Unchanged.
3. `tree-record.py` hash equals the `.sh` for each tree kind; the edit, rename, add, and ignored cases: **pass**.
   - `:61-95` now compares exit code and full stdout bytes.
   - The edit, rename, add, and ignored cases are at `:30-59`.
4. `tree-record.py` failure exits and usage: **pass**. Unchanged (`:106-130`, plus the model).
5. `pr-comments.py` call argv and order: **pass**. Unchanged.
6. `pr-comments.py` on a `gh` failure, with no arguments, and with no PRs: **pass**. Unchanged.
7. Guard, tree-record, and retro-gather suites on the `.py`: **pass**. Evidence: the implementer's full-suite run at `ca6d284` (105/105 modules).
8. `test_drive_loop.py` guard command forms: **pass**. Only the docstring changed.
9. (respec 1) `PluginUpdateTest` resolved-name coverage: **pass**. Unchanged.
10. Prompt files name no `.sh` and the call runs through `python3`: **pass**. Unchanged; no prompt edits in the delta.
11. Full suite, allow-coverage, load-budget, `py_compile`, and shell lint: **pass**.
    - I ran `commands.lint` in the scratch. `test_allow_coverage` passed (20 OK) and `test_load_budget` passed (8 OK); no other errors were printed.
    - The full-suite result comes from the implementer's record.
12. (rework 1) Same bytes and exit code as the archived `.sh` under `core.quotePath false` with a non-UTF-8 untracked name: **pass**.
    - The row at `test_tree_record.py:87` covers it, its `:95` assertion compares both bytes and exit code, and the implementer's break record covers it.
    - My probe confirms it independently.
13. No INVARIANTS.md regressions: **pass** (below).

Pre-existing test edits in the delta:
- `test_hash_equals_the_shell_original_for_each_kind_of_tree` was added by this ticket and edited under Rework 1, item 1.
- The `as_form` docstring was edited under Rework 1, item 2.

Mutation record:
- `mutation-items.sh check` over `origin/main` with `ENG-271-implementer-5.md` and `ENG-271-implementer-7.md` exits 0. It printed only the known "skipped models/*.json: unrecognized test file kind" lines.
- There are claim rows for `test_tree_record.py:61`, one per tree kind including the new row, and for the rejected alternative (decode with replacement). There are also claim rows for `:122` (the exit code and the script name).
- Each failing line is the claim's own assertion (`:95`, `:124`, `:125`). The breaks ran at `ca6d284`.

## Invariants

- Rules agree across agents: **holds**. No prompt changed in the delta.
- Plugin paths stay portable: **holds**. Unchanged.
- Merging stays gated: **holds**. Unchanged.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the bot was skipped.

## Non-blocking notes

- `test_tree_record.py:74-79`: the local `run_bytes` exists because `Scratch.run` always decodes text. A `text=False` option on `Scratch.run` would serve the next byte-comparing test better. This is not needed now, since there is only one call site.
- Review 6's notes still stand:
  - the `pr-comments.py` usage line replaces bash's unbound-variable message (the exit code is the same);
  - the model pins git's `ambiguous argument` wording;
  - `UnicodeDecodeError` in the guard's `except` is redundant;
  - model JSON transitions carry no per-row mutation items (tooling gap).

## Coverage

- **Files reviewed:** the three delta files in full context, `tests/acceptance/fixture.py` (`run`, `TIMEOUT`, `old_scripts`), and the archived `tree-record.sh` at c4a1099 (through the probe).
- **Not run:** the acceptance tests, which review does not run.
- **Other limits:**
  - UI inspection did not apply (no UI, and `commands.preview` is empty).
  - No LSP tool was available.
  - `REPO.md` Review checklist: I applied Every diff and Scripts. The git calls are unchanged; only the output encoding changed.

## Verdict
verdict: APPROVE
tip: ca6d284ce1985ae3c63510986294ee96ee3f6dfb

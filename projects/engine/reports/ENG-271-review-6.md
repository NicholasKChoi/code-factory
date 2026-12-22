# ENG-271 review 6

- Branch `eng-271-port-small-three`, tip `2b0aa969c1970a29089e739e7a7725b873e3fdba`. Base `origin/main` c4a1099 (not stacked; equals the merge base and every model's `origin.commit`). This is a full review, not delta mode, done in the scratch `review-eng-271-port-small-three`.
- Commit order follows the design's port ordering. `edb6588` holds only the models and model tests, with no `.py`. `9b63cbc` adds the ports, switches the callers, and deletes the `.sh` files. `2b0aa96` is a one-line test cleanup.

## Blocking findings

1. `scripts/tree-record.py:35` (and the `print(status)` at `:55`) - correctness - the port decodes the `git status --porcelain` bytes as strict UTF-8. Git prints a path raw when `core.quotePath` is false. A path that is not valid UTF-8 then makes the port crash with a `UnicodeDecodeError` traceback, exit 1, and print no output. The `.sh` prints the listing and the hash and exits 0.
   - Reproduced in `/tmp/review-ENG-271/r`: a repo with one commit, an untracked file named `b'\xff.txt'`, and `git config core.quotePath false`.
   - Archived `.sh`: `?? \377.txt` then `hash 647d3b3f...`, rc 0. Port: traceback at `tree-record.py:35` in `record`, rc 1, empty stdout. With the default `quotePath` the two agree (the path is quoted to ASCII).
   - Why it matters: the input is reachable in production. `core.quotePath=false` is a common global setting, and a task checkout can hold such a file name. The ticket requires stdout lines and exit codes to stay unchanged, and a port never changes behavior. Every implementer or acceptance-test mutation record on such a checkout would come back blocked.
   - Direction: keep the status listing as bytes. Strip only trailing `\n`, and write it with `sys.stdout.buffer.write(status + b"\n")` (flush before the `hash` line, or write both through the buffer). Add a row to `test_hash_equals_the_shell_original_for_each_kind_of_tree`: set `core.quotePath false` in the scratch repo and write an untracked file whose name is not UTF-8. Compare stdout as bytes, since `text=True` would also fail to decode. The row fails on the current `.decode()` (rc 1, empty stdout against the `.sh`'s two lines) and passes once the status stays bytes.
   - criterion: new: `tree-record.py` prints the same bytes and exit code as the archived `.sh` for a repo with `core.quotePath false` and an untracked file whose name is not valid UTF-8.

2. `tests/acceptance/test_drive_loop.py:2074` - contract (text) - the `as_form` docstring says the copy ends up holding the name "only in `form` ... as a stand-in file". When the copy already holds that form, the code at `:2076-2077` returns early and keeps the real file, which is not a stand-in. The `py` row for `agent-foreground-guard` and the `sh` row for `agent-cap-guard`/`agent-phase` take that path. Facts kept: it acts on a resolved name; `form` is `sh` or `py`; otherwise the file is replaced by a stand-in. Replacement docstring, verbatim:
   `"""Makes the copy hold a resolved name in \`form\` (\`sh\` or \`py\`): a copy already in that form is kept, else its file is replaced by a stand-in."""`

## Acceptance criteria

1. Models load, pass on the live `.sh` before the `.py`, and pass on both impls after the deletion; `origin.commit` is the base tip: **pass**.
   - Evidence: commit `edb6588` adds the models with no `.py`. All three `origin.commit` values are c4a1099, which equals `git merge-base origin/main HEAD`.
   - The implementer recorded 24 generated tests passing on both impls. Totality and reachability are enforced at class creation, and I checked them by reading. Stdout and stderr are matched by exact line count (`modelcheck.py:246`).
2. `agent-foreground-guard.py`: **pass**.
   - The model covers every payload class in Scope item 1.
   - `ArchivedShellTest` (`test_agent_foreground_guard.py:68`) compares the bytes of the deny line for four denied payloads against the archived `.sh`.
   - The existing `DecisionTest` and `FailOpenTest` fail on a lenient flag parse or a denied malformed stdin. The implementer's breaks are recorded.
3. `tree-record.py` hash equal to the `.sh` for clean, tracked, binary, untracked, and space-in-name trees; edit, rename, add, and ignored cases: **pass**.
   - `test_tree_record.py:59` compares full stdout for each tree.
   - The edit, rename, add, and ignored cases are the existing tests at `:28-57`.
   - Finding 1 is a case outside the listed trees.
4. `tree-record.py` failure exits and usage: **pass**.
   - Exit 1 with no `hash` line for a missing dir, a plain dir, and a repo with no commits: `:91`, `:100`, and the model.
   - Exit 2 for no argument and an empty argument: `:107`, `:112`, and the model.
   - The usage line names `tree-record.py`: `:110`.
5. `pr-comments.py` makes six `gh` calls with the archived argv and order, and pins the PR number in `--jq`: **pass**. The model's `two-prs` transition pins all six lines in order, the full argv included, with exact line count.
6. `pr-comments.py` on a `gh` failure, with no arguments, and with no PRs: **pass**.
   - `one-pr-gh-fails` and `two-prs-gh-fails` give exit 7, keep the first call's output, and allow no later line.
   - `no-args` exits 1.
   - `repo-only` prints nothing and leaves the fake `gh` uncalled.
7. Existing guard, tree-record, and retro-gather suites pass on the `.py`, and retro-gather resolves the `.py` alone: **pass**.
   - Evidence: the implementer's full-suite run (105/105 modules).
   - `test_retro_gather.py:112` copies only `pr-comments.py`.
8. `test_drive_loop.py` gets the foreground guard as `.py` while an `.sh`-only guard keeps `bash`: **pass**. `guard_command` (`:1053`) mirrors `script_cmd`'s rule, and pre-existing assertions are unchanged.
9. (respec 1) `PluginUpdateTest` resolved-name coverage: **pass** by reading.
   - `script()` follows the form the copy holds, so the removal tests remove the real `.py`.
   - `as_form` serves each form.
   - The per-session test swaps `agent-cap-guard` and expects `python3 <copy>/scripts/agent-foreground-guard.py` in both sessions.
   - With the base helpers, `script("agent-foreground-guard")` names a missing `.sh` and `os.remove` raises.
10. Prompt files name no `tree-record.sh` or `pr-comments.sh`, and the `common.md` call runs through `python3`: **pass**.
    - `git grep` finds the `.sh` names only in the model `origin.path` and in the archived-path lines of the two comparison tests.
    - `common.md:223` reads `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.py" <task checkout>`.
    - `test_allow_coverage.py` passes (20 OK), and `allow.py:60` has `tree-record`.
11. Full suite, allow-coverage, load-budget, `py_compile`, and shell lint: **pass**.
    - The implementer recorded the full suite.
    - I ran `commands.lint` (bash -n, py_compile, shellcheck present, both prompt tests, migration-check): rc 0.
12. No INVARIANTS.md regressions: **pass** (below).

Pre-existing test edits are each covered by a ticket rule:
- the `SCRIPT` and interpreter switches, and the `test_usage_error` rename with its stderr assertion (item 3 and criterion 4);
- `session_hooks` (item 3);
- the `PluginUpdateTest` helpers and the swap test (respec 1);
- the `RetroCase` copy and the dropped `os.remove` (respec 1).

Mutation record:
- `mutation-items.sh check` over origin/main with `ENG-271-implementer-5.md` exits 0: no missing item and a current hash. It printed only "skipped ... models/*.json: unrecognized test file kind".
- Claim rows exist for `test_agent_foreground_guard.py:68`, `test_tree_record.py:59` (each tree kind), and `test_tree_record.py:107` (the exit code and the script name). Each claim's failing line is the assertion that checks it.
- The implementer ran every break at the final tip.

## Invariants

- Rules agree across agents: **holds**. All four prompt files and `retro-gather.sh`'s header say `.py`. Nothing in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, or `README.md` names a deleted `.sh`. The call shape matches `commands/manage.md:38-41`.
- Plugin paths stay portable: **holds**. The changed call uses `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: **holds**. `pr-comments.py` runs only `gh api` GETs, and none of the three scripts opens, readies, or merges a PR.
- State upgrades are never skipped: not touched. No REPO.md field or state format changed.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the bot was skipped.

## Non-blocking notes

- `pr-comments.py:10-11`: with no arguments the port prints `usage: pr-comments.py <host/owner/repo> <pr>...` where bash printed `<path>/pr-comments.sh: line 6: $1: unbound variable`. The exit code (1) is unchanged, the model's `{script}` pattern accepts both, and the implementer disclosed it. Strictly, it is a changed stderr line, but bash's own message cannot be ported meaningfully.
- `tests/acceptance/models/tree-record.json` `record-no-commits` pins git's three-line `ambiguous argument` message ("Use '--' to separate paths", "'git <command>"). LESSONS.md bars resting a test on git error wording that varies by version. This text has been stable across recent git versions, and the model format forces a pattern per line, so this is not blocking. Watch CI's newer git.
- `scripts/agent-foreground-guard.py:30`: `UnicodeDecodeError` is already a `ValueError`, so listing it is redundant. This is harmless.
- `mutation-items.sh` does not list model JSON transitions as items, so model rows carry no per-row break record. This is a tooling gap that earlier port reviews (ENG-267, ENG-273) also noted.

## Coverage

- **Files reviewed:** all 21 changed files, plus the base `.sh` sources, `scripts/drive-loop.sh:150-185` (guard resolution), `tests/acceptance/modelcheck.py` (line matching), the `PluginUpdateTest` helpers in context, sibling `scripts/allow.py`, `commands/manage.md` Plugin script calls, and the M7 design.
- **Not run:** the acceptance suite and the model tests, which review does not run. Their results come from the implementer's record.
- **Other limits:**
  - UI inspection did not apply (no UI, and `commands.preview` is empty).
  - No LSP tool was available.
  - `REPO.md` Review checklist: I applied Every diff, Engine prompts, and Scripts. Each git call in `tree-record.py` runs in `<dir>`, or in the cwd for `hash-object --stdin` as the `.sh` did. A failed `-C` fails closed.

## Required fixes

- [ ] scripts/tree-record.py:35 - Keep the `git status` listing as bytes (no `.decode()`), strip only trailing `\n`, and write it through `sys.stdout.buffer` before the `hash` line, so a raw non-UTF-8 path printed under `core.quotePath=false` matches the `.sh` output. Add a row to `test_hash_equals_the_shell_original_for_each_kind_of_tree` (`tests/acceptance/test_tree_record.py:59`) that sets `core.quotePath false` in the scratch repo and writes an untracked file named `b'\xff.txt'`, and compares stdout as bytes. It fails today (port rc 1, empty stdout; `.sh` prints `?? \377.txt` and the hash) and passes after the fix.
  criterion: new: `tree-record.py` prints the same bytes and exit code as the archived `.sh` for a repo with `core.quotePath false` and an untracked file whose name is not valid UTF-8
- [ ] tests/acceptance/test_drive_loop.py:2074 - (text) Replace the docstring with: `"""Makes the copy hold a resolved name in \`form\` (\`sh\` or \`py\`): a copy already in that form is kept, else its file is replaced by a stand-in."""`

## Verdict
verdict: REQUEST_CHANGES
tip: 2b0aa969c1970a29089e739e7a7725b873e3fdba
text-only: no

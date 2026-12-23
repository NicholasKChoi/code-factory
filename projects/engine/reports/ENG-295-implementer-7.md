# ENG-295 implementer report 7 (rework 1)

- Ticket ENG-295, branch `eng-295-port-init-state`, tip `9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-295-port-init-state`.
- `checkout.sh task` ran: the checkout was reused at the same tip. It had no `origin/<branch>` ref, so the own-commit check is skipped.

## Files touched
- `scripts/init-state.py`: the exclude file is read and appended in binary (`os.fsencode` entry, `rb`, `split(b"\n")`, `ab`). The unused `quiet` parameter and its `stderr=DEVNULL` branch are removed from `git()`.
- `tests/acceptance/test_init_state.py`: new `test_exclude_file_with_non_utf8_bytes_still_gets_the_entry_once`. It writes `b"caf\xe9.txt\n"`, runs init twice, and asserts the bytes equal `b"caf\xe9.txt\n/.claude/code-factory/\n"`.

Both Required-fixes boxes are done. The ticket file was not edited, so the boxes are not ticked there.

## Tests
- `test_init_state.py`: 8 pass. `test_init_state_model.py`: 49 pass.
- `commands.lint` parts that I ran: `py_compile`, `test_allow_coverage`, `test_load_budget` and `migration-check.py` pass. `bash -n` and shellcheck were not run (no `.sh` changed).
- `commands.unit` (`bot/tests`): 163 ran, 0 failures, 66 skipped (no discord.py).
- The new test encodes one invariant: a non-UTF-8 exclude file does not stop the entry being appended once, with exit 0.
- Pre-existing tests edited: none.
- Doc claims: none added or changed.
- Pinned outputs: none.
- Not a Bug ticket.

## Mutation checks
`mutation-items.sh` run: `at 5f00606f6ea18c887139e1591e97d0ac44a5ed63 4548ba57b17e28ae`, taken before I committed. The test file is unchanged since. Rows for the items in `test_init_state_model.py` are unchanged from report 5 and not re-run. I re-ran the rows for the `test_init_state.py` items, whose lines shifted or are new.

Breaks ran in the `mutate-ENG-295` scratch, with no provisioning needed (stdlib only). `tree-record.py` on the task checkout before and after the scratch: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (taken after the commit). The scratch is removed.

| item | break (`scripts/init-state.py`) | failing line |
|------|------|------|
| tests/acceptance/test_init_state.py:42 | read the exclude file as text (`open(exclude)`) | tests/acceptance/test_init_state.py:46 (the `init` call's exit check, UnicodeDecodeError, exit 1) |
| claim tests/acceptance/test_init_state.py:42 non-UTF-8 exclude still exits 0 | read as text | tests/acceptance/test_init_state.py:46 |
| claim tests/acceptance/test_init_state.py:42 entry appended once | drop the already-present check (`if False:`) | tests/acceptance/test_init_state.py:49 |
| tests/acceptance/test_init_state.py:49 | drop the already-present check | tests/acceptance/test_init_state.py:49 |
| tests/acceptance/test_init_state.py:71 | `sys.exit(1)` instead of git's status | tests/acceptance/test_init_state.py:79 |
| claim tests/acceptance/test_init_state.py:71 ends with git's exit status | `sys.exit(1)` instead of git's status | tests/acceptance/test_init_state.py:79 |
| claim tests/acceptance/test_init_state.py:71 no cloned line | print `cloned: early` before the clone | tests/acceptance/test_init_state.py:80 |
| tests/acceptance/test_init_state.py:79 | `sys.exit(1)` | tests/acceptance/test_init_state.py:79 |
| tests/acceptance/test_init_state.py:80 | print `cloned: early` | tests/acceptance/test_init_state.py:80 |
| tests/acceptance/test_init_state.py:81 | `makedirs(state_dir)` before the clone | tests/acceptance/test_init_state.py:81 |
| tests/acceptance/test_init_state_model.py:335, 336, 337, 339, 342, 343, 344, 346, 353, 354 (and their claim rows) | unchanged from implementer-5 (report 5 rows, same text and lines) | same lines as in report 5 |

## Codegen, build, lint
Codegen and build are unset. Lint ran as listed above. Shellcheck was not run.

## Invariant check
Unchanged from report 5. The state layout, `.gitignore` bytes and config keys are unchanged. The script runs only `git`. Git's stderr now always passes through.

## Unverified assumptions added
None.

## Defects fixed in code this ticket adds or changes
- `scripts/init-state.py` `exclude_state_dir`: a non-UTF-8 exclude file crashed with a UnicodeDecodeError (exit 1). It is now handled in binary. Test: `test_exclude_file_with_non_utf8_bytes_still_gets_the_entry_once`.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 9ba6cfa6df642b3463fbd98a2b0bc5980d1325aa

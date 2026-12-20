# ENG-246 implementer report 10 (rework 2)

- Ticket ENG-246, branch `eng-246-state-py-shared-state-reader`, tip `fe039ca95a3e7de5745c2a02d68bac1e8a265403`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-246-state-py-shared-state-reader`
- `checkout.sh task` reused the checkout, tip unchanged (f4e782e); no `origin/<branch>` ref existed, so no own-commit check applied.

## Rework 2 checklist

- [x] tests/acceptance/test_state.py:150 - `test_a_stale_temp_does_not_block_or_leak` rewritten: writes `{}`, runs a subprocess that patches `os.replace` to `os._exit(3)` around `state.update_checkpoint` (a real crashed write), asserts return code 3, one temp left, target still `{}`; then calls `update_checkpoint` in `try` with `except OSError as e: self.fail(...)` (line 162), asserts the target is `{"openPRs": {"5": {"headSha": "abcdef0"}}}` and the one stale temp is still present. Added `import subprocess`. A fixed `path + ".tmp"` opened `O_EXCL` fails at the `self.fail` line (verified).

## Files touched

- `tests/acceptance/test_state.py`: the rewrite above plus the `subprocess` import. Nothing else changed.

## Tests run

- `test_state.py` 17 pass; `test_allow_coverage.py` OK; `test_load_budget.py` OK; `py_compile` of the test OK. Earlier full results (test_next, test_merge, test_allow, bot/tests) are unchanged since no production file changed.
- No acceptance-spec beyond these harness unit tests; each run alone with `python3 -m unittest discover -s tests/acceptance -p <file>` (no `acceptanceSetup`). Not a Bug ticket.

## Pre-existing tests edited

None.

## Doc claims

None added or changed (no comment or docstring touched).

## Pinned outputs

None new.

## Mutation checks

`mutation-items.sh` run: `at fe039ca95a3e7de5745c2a02d68bac1e8a265403 d7e8850e76dcdf7c`

Ran in scratch `mutate-ENG-246` (`checkout.sh scratch`, branch at fe039ca, no copy-in needed: the tree was committed and clean). `tree-record.sh` on the task checkout: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, taken after the commit and again after the scratch was removed; the two match. No provisioning commands (no dependency install or codegen exists). Every break was reset (`git diff --exit-code` clean). Breaks ran from `/tmp/implementer-ENG-246/mut3.py` (all earlier breaks re-run at the new line numbers, test_allow class renamed) and `mut4.py` (new test's breaks, plus the malformed-JSON breaks, whose old text no longer applied after `from e`). test_state.py items after line 37 moved by +1 (import) and, after line 150, +8; their breaks were re-run. test_allow.py and test_merge.py rows from implementer-8 keep their lines and are unchanged.

Breaks for the new test (`mut4.py`):
- fixed `path + ".tmp"` opened `O_WRONLY|O_CREAT|O_EXCL` instead of `mkstemp` (`state.py:96`): fails `test_state.py:162` (`self.fail`).
- adopt any stale `.tmp` onto the target before reading: fails `test_state.py:163`.
- delete every `.tmp` after `fn`: fails `test_state.py:164`.
- `os.replace(tmp, path)` replaced by `os.unlink(tmp)`: fails `test_state.py:156` (the crash never happens, so return code is 0).
- `os.unlink(tmp); os.replace(tmp, path)`: fails `test_state.py:157` (no temp left by the crash).

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_state.py:38 | claims below | see claims |
| claim tests/acceptance/test_state.py:38 rows of every same-header table are returned | graph `first=True` (rejected alternative) | tests/acceptance/test_state.py:43 |
| claim tests/acceptance/test_state.py:38 empty ids are dropped | graph drop the `r["id"]` condition | tests/acceptance/test_state.py:43 |
| tests/acceptance/test_state.py:42 | header taken from `h[-1] == "id"` | tests/acceptance/test_state.py:42 |
| tests/acceptance/test_state.py:43 | `first=True`; drop the id condition | tests/acceptance/test_state.py:43 |
| tests/acceptance/test_state.py:45 | claim below | see claim |
| claim tests/acceptance/test_state.py:45 rows of a different-header table are dropped | drop `list(r) == cols` (merge, rejected alternative) | tests/acceptance/test_state.py:49 |
| tests/acceptance/test_state.py:48 | header taken from `h[-1] == "id"` | tests/acceptance/test_state.py:48 |
| tests/acceptance/test_state.py:49 | drop `list(r) == cols` | tests/acceptance/test_state.py:49 |
| tests/acceptance/test_state.py:51 | claims below | see claims |
| claim tests/acceptance/test_state.py:51 a malformed row raises in the first table | `strict=False` | tests/acceptance/test_state.py:60 |
| claim tests/acceptance/test_state.py:51 a malformed row raises in a later same-header table | `strict=False` | tests/acceptance/test_state.py:60 |
| claim tests/acceptance/test_state.py:51 a malformed row raises in a table whose header differs | `mdtable.rows(text, set(cols), ...)` | tests/acceptance/test_state.py:60 |
| claim tests/acceptance/test_state.py:51 the error names the file | drop `where=path` | tests/acceptance/test_state.py:62 |
| tests/acceptance/test_state.py:58 | per row: `set(cols)` fails the different-header row; `strict=False` fails all three | tests/acceptance/test_state.py:60 |
| tests/acceptance/test_state.py:60 | `strict=False` | tests/acceptance/test_state.py:60 |
| tests/acceptance/test_state.py:62 | drop `where=path` | tests/acceptance/test_state.py:62 |
| tests/acceptance/test_state.py:64 | `graph` missing-file branch dropped | tests/acceptance/test_state.py:65 |
| claim tests/acceptance/test_state.py:64 a missing graph file gives no columns and no rows | `graph` missing-file branch dropped | tests/acceptance/test_state.py:65 |
| tests/acceptance/test_state.py:65 | missing-file branch dropped | tests/acceptance/test_state.py:65 |
| tests/acceptance/test_state.py:69 | claims below | see claims |
| claim tests/acceptance/test_state.py:69 splits on commas and whitespace together | split on `[,]+` only; on `\s+` only | tests/acceptance/test_state.py:79 |
| claim tests/acceptance/test_state.py:69 drops empty cells | drop the `if d` filter | tests/acceptance/test_state.py:79 |
| claim tests/acceptance/test_state.py:69 a row with no dependsOn gives [] | `row["dependsOn"]` | tests/acceptance/test_state.py:79 |
| tests/acceptance/test_state.py:78 | per row: `[,]+` fails the whitespace row, `\s+` the comma row, no filter the trailing-comma and empty rows, `row[...]` the no-column row | tests/acceptance/test_state.py:79 |
| tests/acceptance/test_state.py:79 | the breaks above | tests/acceptance/test_state.py:79 |
| tests/acceptance/test_state.py:83 | `checkpoint` missing returns `{}` | tests/acceptance/test_state.py:84 |
| claim tests/acceptance/test_state.py:83 a missing checkpoint reads as `{"openPRs": {}}` | missing returns `{}` | tests/acceptance/test_state.py:84 |
| tests/acceptance/test_state.py:84 | missing returns `{}` | tests/acceptance/test_state.py:84 |
| tests/acceptance/test_state.py:86 | `checkpoint` returns `{}` for a valid file | tests/acceptance/test_state.py:88 |
| claim tests/acceptance/test_state.py:86 a valid file returns the parsed object | returns `{}` for a valid file | tests/acceptance/test_state.py:88 |
| tests/acceptance/test_state.py:88 | return `{}` | tests/acceptance/test_state.py:88 |
| tests/acceptance/test_state.py:90 | claims below | see claims |
| claim tests/acceptance/test_state.py:90 malformed JSON raises, not read as empty | malformed reads as `{"openPRs": {}}` | tests/acceptance/test_state.py:94 |
| claim tests/acceptance/test_state.py:90 an array or scalar raises | drop the `isinstance(data, dict)` check | tests/acceptance/test_state.py:94 |
| tests/acceptance/test_state.py:92 | the two breaks above, per row | tests/acceptance/test_state.py:94 |
| tests/acceptance/test_state.py:94 | the two breaks above | tests/acceptance/test_state.py:94 |
| tests/acceptance/test_state.py:97 | claims below | see claims |
| claim tests/acceptance/test_state.py:97 a non-object raises NotAnObject | raise plain `StateError` | tests/acceptance/test_state.py:100 |
| claim tests/acceptance/test_state.py:97 malformed JSON does not raise NotAnObject | malformed JSON raises `NotAnObject` | tests/acceptance/test_state.py:104 |
| tests/acceptance/test_state.py:99 | raise plain `StateError` for a non-object | tests/acceptance/test_state.py:100 |
| tests/acceptance/test_state.py:102 | malformed JSON read as `{"openPRs": {}}` | tests/acceptance/test_state.py:102 |
| tests/acceptance/test_state.py:104 | malformed JSON raises `NotAnObject` | tests/acceptance/test_state.py:104 |
| tests/acceptance/test_state.py:108 | claims below | see claims |
| claim tests/acceptance/test_state.py:108 only a hex string matching `declines.HEX` in full | `HEX.match` instead of `fullmatch` | tests/acceptance/test_state.py:126 |
| claim tests/acceptance/test_state.py:108 non-strings, wrong-typed `openPRs` or entry, other PRs give None | drop the str check; drop the entry check; drop the `openPRs` check; read the first PR's entry | tests/acceptance/test_state.py:126 |
| tests/acceptance/test_state.py:125 | per row: the breaks above | tests/acceptance/test_state.py:126 |
| tests/acceptance/test_state.py:126 | the same breaks | tests/acceptance/test_state.py:126 |
| tests/acceptance/test_state.py:137 | claims below | see claims |
| claim tests/acceptance/test_state.py:137 the change is written | replace turned into unlink | tests/acceptance/test_state.py:140 |
| claim tests/acceptance/test_state.py:137 unrelated keys kept | keep only `openPRs` after `fn` | tests/acceptance/test_state.py:140 |
| tests/acceptance/test_state.py:140 | nothing written; unrelated keys dropped | tests/acceptance/test_state.py:140 |
| tests/acceptance/test_state.py:142 | copy over the target instead of `os.replace`, leaving the temp | tests/acceptance/test_state.py:142 |
| tests/acceptance/test_state.py:144 | claims below | see claims |
| claim tests/acceptance/test_state.py:144 created with openPRs plus the change | missing file starts from `{}` | tests/acceptance/test_state.py:146 |
| claim tests/acceptance/test_state.py:144 mode 0o644 | new-file mode 0o600 | tests/acceptance/test_state.py:148 |
| tests/acceptance/test_state.py:146 | missing file starts from `{}` | tests/acceptance/test_state.py:146 |
| tests/acceptance/test_state.py:148 | new-file mode 0o600 | tests/acceptance/test_state.py:148 |
| tests/acceptance/test_state.py:150 | claims below | see claims |
| claim tests/acceptance/test_state.py:150 a stale temp does not block | fixed `path + ".tmp"` opened `O_EXCL` instead of `mkstemp` | tests/acceptance/test_state.py:162 |
| claim tests/acceptance/test_state.py:150 a stale temp does not leak into the write | adopt a stale `.tmp` onto the target before the read | tests/acceptance/test_state.py:163 |
| tests/acceptance/test_state.py:156 | `os.replace` turned into `os.unlink` (the crash never happens) | tests/acceptance/test_state.py:156 |
| tests/acceptance/test_state.py:157 | `os.unlink(tmp)` before `os.replace` (crash leaves no temp) | tests/acceptance/test_state.py:157 |
| tests/acceptance/test_state.py:158 | write the target before the crash point (target no longer `{}`): `fn` result written then replace crashes | tests/acceptance/test_state.py:158 |
| tests/acceptance/test_state.py:163 | adopt a stale `.tmp` onto the target | tests/acceptance/test_state.py:163 |
| tests/acceptance/test_state.py:164 | delete every `.tmp` after `fn` | tests/acceptance/test_state.py:164 |
| tests/acceptance/test_state.py:166 | mode forced to 0o644 | tests/acceptance/test_state.py:170 |
| claim tests/acceptance/test_state.py:166 the target's file mode is kept | mode forced to 0o644 | tests/acceptance/test_state.py:170 |
| tests/acceptance/test_state.py:170 | mode forced to 0o644 | tests/acceptance/test_state.py:170 |
| tests/acceptance/test_state.py:172 | claims below | see claims |
| claim tests/acceptance/test_state.py:172 the target is unchanged when `fn` raises | write before `fn`; swallow `fn`'s error | tests/acceptance/test_state.py:180 |
| claim tests/acceptance/test_state.py:172 StateError and unchanged target on a malformed file | malformed file read as `{}`; overwrite with `{}` then raise | tests/acceptance/test_state.py:183 |
| claim tests/acceptance/test_state.py:172 no temp left behind | temp created before `fn`; temp created on the malformed branch | tests/acceptance/test_state.py:181 |
| tests/acceptance/test_state.py:178 | swallow `RuntimeError` from `fn` | tests/acceptance/test_state.py:178 |
| tests/acceptance/test_state.py:180 | write before `fn` | tests/acceptance/test_state.py:180 |
| tests/acceptance/test_state.py:181 | temp file created before `fn` | tests/acceptance/test_state.py:181 |
| tests/acceptance/test_state.py:183 | malformed file read as `{}` | tests/acceptance/test_state.py:183 |
| tests/acceptance/test_state.py:186 | overwrite the malformed file with `{}` then raise | tests/acceptance/test_state.py:186 |
| tests/acceptance/test_state.py:187 | temp file created on the malformed branch | tests/acceptance/test_state.py:187 |
| tests/acceptance/test_state.py:189 | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:193 |
| claim tests/acceptance/test_state.py:189 a failed write removes its temp file | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:193 |
| tests/acceptance/test_state.py:191 | swallow the write error (`pass` after the unlink) | tests/acceptance/test_state.py:191 |
| tests/acceptance/test_state.py:193 | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:193 |
| tests/acceptance/test_state.py:197 | claims below | see claims |
| claim tests/acceptance/test_state.py:197 only `run-*.md` | glob `*.md`; glob `run-*` | tests/acceptance/test_state.py:203 |
| claim tests/acceptance/test_state.py:197 sorted by name, not creation time | sort by mtime (rejected alternative) | tests/acceptance/test_state.py:203 |
| claim tests/acceptance/test_state.py:197 [] when reports/ is absent | assert `reports/` exists before the glob | tests/acceptance/test_state.py:198 |
| tests/acceptance/test_state.py:198 | assert `reports/` exists | tests/acceptance/test_state.py:198 |
| tests/acceptance/test_state.py:203 | glob `*.md`; `run-*`; mtime sort | tests/acceptance/test_state.py:203 |

The `:158` break (`shutil.copy(tmp, path)` before `os.replace`, from `mut5.py`) was run in a second `mutate-ENG-246` scratch, removed afterwards; the task checkout's `tree-record.sh` hash was again `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The `:178` and `:191` rows come from the swallow-error breaks in `mut3.py`, which failed at those lines.

## Codegen, build, lint

Codegen and build unset. Lint stages: `py_compile` of the changed test, `test_allow_coverage.py`, `test_load_budget.py` pass. `shellcheck` absent locally; no shell file changed this pass.

## Invariant check

No production file touched. Nothing under `bot/`; no merge path added.

## Unverified assumptions

None added. The crash is simulated by patching `os.replace` in a subprocess to `os._exit(3)`; real crash timing (power loss) is not exercised.

## Defects fixed in this ticket's code

None this pass. The prior test planted a stale temp under a fixed name, so it could not catch a fixed-temp-name implementation that used `O_EXCL` on a different name; the rewrite catches it.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: fe039ca95a3e7de5745c2a02d68bac1e8a265403

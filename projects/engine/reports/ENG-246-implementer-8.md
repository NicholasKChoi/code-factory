# ENG-246 implementer report 8 (rework 1)

- Ticket ENG-246, branch `eng-246-state-py-shared-state-reader`, tip `f4e782e40bdbe8b23935f1c9513279338996d960`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-246-state-py-shared-state-reader`
- Prerequisites: python3, bash present; no install needed. `shellcheck` not run (lint command skips it when absent; no `.sh` file beyond a 7-line rule addition to `allow.sh`, `bash -n` passes).

## Rework 1 checklist

- [x] scripts/refresh.py:66 - `state.checkpoint` raises `StateError(...) from e` (`scripts/state.py:79`); `refresh.read_checkpoint` has `except state.StateError as e: raise Failed("checkpoint.json unreadable: %s" % e.__cause__)` before `except (OSError, ValueError)`. New test `tests/acceptance/test_merge.py:547` pins the output for `{`: `checkpoint.json unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)`, file named once.
- [x] tests/acceptance/test_allow.py:185 - `M6ScriptAllowTest` renamed `PythonScriptAllowTest`.
- [x] Claim rows added below for `test_state.py:63`, `:82`, `:85`, `:158`, `:181`.

## Files touched (rework adds: refresh.py, state.py one-line, test_merge.py new test, test_allow.py rename)

- `scripts/state.py` (new): `graph`, `deps`, `checkpoint`, `recorded_head`, `update_checkpoint`, `run_logs`, `StateError`, `NotAnObject(StateError)` (the subclass tells a non-object from malformed JSON).
- `scripts/next.py`: imports `state as statefile` (spec-gate note); `graph_rows`, `recorded_head`, and the checkpoint read in `read_state` use it; unused `json` import and local `recorded_head` removed.
- `scripts/refresh.py`: `read_checkpoint` reads through `state.checkpoint` with the same `Failed` messages; `write_head(project, pr, head)` is an `update_checkpoint` call; `recorded_head` from `state`; write failure catch is `(OSError, state.StateError)`; `tempfile` import removed.
- `scripts/allow.sh`: seven `python3` base-group rules (`batch.py`, `backlog.py`, `reconcile.py`, `rework.py`, `model.py`, `gate-skip.py`, `runlog.py`). Header comment enumerates no base-group scripts, so unchanged.
- `tests/acceptance/test_state.py` (new): 17 tests on `ScratchCase`.
- `tests/acceptance/test_allow.py`: `PythonScriptAllowTest` (3 tests).

## Tests run

- `test_state.py` 17 pass; `test_allow.py` + `test_allow_coverage.py` 32 pass; `test_next.py` 58 pass; `test_merge.py` 33 pass; `test_state.py` 17, `test_allow.py` 13, `test_next.py` and `test_allow_coverage.py` OK after the rework (includes the `refresh` cases); `test_load_budget.py` 4 pass.
- `commands.lint` pieces run: `py_compile` of `bot/*.py scripts/*.py tests/acceptance/*.py`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`, all pass. `commands.unit` (`bot/tests`): 160 run, 63 skipped (discord.py absent locally, per Tooling gaps), OK.
- No acceptance spec file beyond `test_state.py` and `test_allow.py` (plain acceptance-harness unit tests of a script module); each was run alone with `python3 -m unittest discover -s tests/acceptance -p <file>` (no `acceptanceSetup` set). Not a Bug ticket.
- Invariants encoded: graph keeps every same-header table, drops other-header tables, raises on a malformed row in any `id` table; a corrupt checkpoint never reads as empty in `state`; `update_checkpoint` never touches the target on a failed read or `fn`, leaves no temp, keeps the mode; script names never equal a `bot/*.py` module.

## Pre-existing tests edited

None. No assertion in `test_next.py` or `test_merge.py` changed.

## Doc claims

All in `scripts/state.py` module docstring; each checked against the code:
- "A missing file gives ([], [])" - `graph` `except FileNotFoundError`.
- "Any other OSError propagates" - `checkpoint` catches only `FileNotFoundError` and `ValueError`.
- "Nothing is written when the read or fn raises; a failed write removes its temp file; a temp left by a crashed write is never reused" - `update_checkpoint` reads and runs `fn` before `mkstemp` (unique names); `except BaseException: os.unlink(tmp)`.
- "(0o644 for a new file)" - `os.chmod(... else 0o644)`.
- `refresh.py` docstring of `write_head` unchanged ("Sets openPRs.<pr>.headSha and replaces checkpoint.json atomically").

## Pinned outputs

`test_merge.py:547`: checkpoint `{` gives `checkpoint.json unreadable: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)` (the Python json parser's message, as at the base).

## Mutation checks

`mutation-items.sh` run: `at f4e782e40bdbe8b23935f1c9513279338996d960 af0b341fed25868f`

Ran in scratch `mutate-ENG-246` (a `checkout.sh scratch` of the branch at the tip, f4e782e; the tree was clean; test_state and test_allow rows were run at 8942d18 and their files are unchanged but for the class rename; the new test_merge rows were run at f4e782e; nothing was copied in; the repo has no dependency install or codegen, so none was run). `tree-record.sh` on the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). No provisioning commands were needed. Each break edited one file in the scratch, ran the one test, and was reset (`git diff --exit-code`). Breaks ran from `/tmp/implementer-ENG-246/mut.py`; every one failed on the line named. Table rows share a failing line where one assertion checks the whole table; the break cell then names what the row distinguishes.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_allow.py:194 | test; claims below | see claims |
| claim tests/acceptance/test_allow.py:194 one rule for each of the seven scripts | `allow.sh` drop `batch.py` rule; duplicate `model.py` rule | tests/acceptance/test_allow.py:198 |
| claim tests/acceptance/test_allow.py:194 none for automerge or intake | `allow.sh` add `automerge.py` rule | tests/acceptance/test_allow.py:200 |
| tests/acceptance/test_allow.py:198 | `allow.sh` drop `batch.py` rule | tests/acceptance/test_allow.py:198 |
| tests/acceptance/test_allow.py:200 | `allow.sh` add `automerge.py` rule | tests/acceptance/test_allow.py:200 |
| tests/acceptance/test_allow.py:202 | `allow.sh` drop `runlog.py` rule | tests/acceptance/test_allow.py:205 |
| claim tests/acceptance/test_allow.py:202 a plain run adds the rules | same break | tests/acceptance/test_allow.py:205 |
| tests/acceptance/test_allow.py:205 | `allow.sh` drop `runlog.py` rule | tests/acceptance/test_allow.py:205 |
| tests/acceptance/test_allow.py:207 | `allow.sh` add `intake.py` rule | tests/acceptance/test_allow.py:212 |
| claim tests/acceptance/test_allow.py:207 no script name equals a bot module, listed at run time | `allow.sh` add `intake.py` rule | tests/acceptance/test_allow.py:212 |
| tests/acceptance/test_allow.py:209 | glob `bot/tests/*.py` instead of `bot/*.py` | tests/acceptance/test_allow.py:209 |
| tests/acceptance/test_allow.py:212 | `allow.sh` add `intake.py` rule | tests/acceptance/test_allow.py:212 |
| tests/acceptance/test_merge.py:547 | claims below | see claims |
| claim tests/acceptance/test_merge.py:547 prints the JSON parser's message | `refresh.py` `% e` instead of `% e.__cause__`; `state.py` drop `from e` (cause None) | tests/acceptance/test_merge.py:550 |
| claim tests/acceptance/test_merge.py:547 names the file once | `refresh.py` prefix message with a second `checkpoint.json` | tests/acceptance/test_merge.py:551 |
| tests/acceptance/test_merge.py:550 | `% e` instead of `% e.__cause__` (and `from e` dropped) | tests/acceptance/test_merge.py:550 |
| tests/acceptance/test_merge.py:551 | second `checkpoint.json` in the message | tests/acceptance/test_merge.py:551 |
| tests/acceptance/test_state.py:37 | claims below | see claims |
| claim tests/acceptance/test_state.py:37 rows of every same-header table are returned | `state.py` graph `first=True` (rejected alternative) | tests/acceptance/test_state.py:42 |
| claim tests/acceptance/test_state.py:37 empty ids are dropped | `state.py` graph drop the `r["id"]` condition | tests/acceptance/test_state.py:42 |
| tests/acceptance/test_state.py:41 | graph header taken from `h[-1] == "id"` | tests/acceptance/test_state.py:41 |
| tests/acceptance/test_state.py:42 | `first=True`; drop the id condition | tests/acceptance/test_state.py:42 |
| tests/acceptance/test_state.py:44 | claim below | see claim |
| claim tests/acceptance/test_state.py:44 rows of a different-header table are dropped | `state.py` graph drop `list(r) == cols` (merge, rejected alternative) | tests/acceptance/test_state.py:48 |
| tests/acceptance/test_state.py:47 | graph header taken from `h[-1] == "id"` | tests/acceptance/test_state.py:47 |
| tests/acceptance/test_state.py:48 | drop `list(r) == cols` | tests/acceptance/test_state.py:48 |
| tests/acceptance/test_state.py:50 | claims below | see claims |
| claim tests/acceptance/test_state.py:50 a malformed row raises in the first table | `mdtable.rows(..., strict=False)` | tests/acceptance/test_state.py:59 |
| claim tests/acceptance/test_state.py:50 a malformed row raises in a later same-header table | `strict=False` | tests/acceptance/test_state.py:59 |
| claim tests/acceptance/test_state.py:50 a malformed row raises in a table whose header differs | `mdtable.rows(text, set(cols), ...)` (only tables with the first header checked) | tests/acceptance/test_state.py:59 |
| claim tests/acceptance/test_state.py:50 the error names the file | drop `where=path` | tests/acceptance/test_state.py:61 |
| tests/acceptance/test_state.py:57 | per row: `set(cols)` fails the different-header row; `strict=False` fails all three | tests/acceptance/test_state.py:59 |
| tests/acceptance/test_state.py:59 | `strict=False` | tests/acceptance/test_state.py:59 |
| tests/acceptance/test_state.py:61 | drop `where=path` | tests/acceptance/test_state.py:61 |
| tests/acceptance/test_state.py:63 | `graph` missing-file branch dropped | tests/acceptance/test_state.py:64 |
| claim tests/acceptance/test_state.py:63 a missing graph file gives no columns and no rows | `graph` missing-file branch dropped | tests/acceptance/test_state.py:64 |
| tests/acceptance/test_state.py:64 | missing-file branch dropped | tests/acceptance/test_state.py:64 |
| tests/acceptance/test_state.py:68 | claims below | see claims |
| claim tests/acceptance/test_state.py:68 splits on commas and whitespace together | split on `[,]+` only; on `\s+` only | tests/acceptance/test_state.py:78 |
| claim tests/acceptance/test_state.py:68 drops empty cells | drop the `if d` filter | tests/acceptance/test_state.py:78 |
| claim tests/acceptance/test_state.py:68 a row with no dependsOn gives [] | `row["dependsOn"]` instead of `.get` | tests/acceptance/test_state.py:78 |
| tests/acceptance/test_state.py:77 | per row: `[,]+` fails the whitespace row, `\s+` the comma row, no filter the trailing-comma and empty rows, `row[...]` the no-column row | tests/acceptance/test_state.py:78 |
| tests/acceptance/test_state.py:78 | the breaks above | tests/acceptance/test_state.py:78 |
| tests/acceptance/test_state.py:82 | `checkpoint` missing returns `{}` | tests/acceptance/test_state.py:83 |
| claim tests/acceptance/test_state.py:82 a missing checkpoint reads as `{"openPRs": {}}` | `checkpoint` missing returns `{}` | tests/acceptance/test_state.py:83 |
| tests/acceptance/test_state.py:83 | missing returns `{}` | tests/acceptance/test_state.py:83 |
| tests/acceptance/test_state.py:85 | `checkpoint` returns `{}` for a valid file | tests/acceptance/test_state.py:87 |
| claim tests/acceptance/test_state.py:85 a valid file returns the parsed object | `checkpoint` returns `{}` for a valid file | tests/acceptance/test_state.py:87 |
| tests/acceptance/test_state.py:87 | return `{}` | tests/acceptance/test_state.py:87 |
| tests/acceptance/test_state.py:89 | claims below | see claims |
| claim tests/acceptance/test_state.py:89 malformed JSON raises, not read as empty | malformed reads as `{"openPRs": {}}` (base-like alternative) | tests/acceptance/test_state.py:93 |
| claim tests/acceptance/test_state.py:89 an array or scalar raises | drop the `isinstance(data, dict)` check | tests/acceptance/test_state.py:93 |
| tests/acceptance/test_state.py:91 | the two breaks above, per row | tests/acceptance/test_state.py:93 |
| tests/acceptance/test_state.py:93 | the two breaks above | tests/acceptance/test_state.py:93 |
| tests/acceptance/test_state.py:96 | claims below | see claims |
| claim tests/acceptance/test_state.py:96 a non-object raises NotAnObject | raise plain `StateError` | tests/acceptance/test_state.py:99 |
| claim tests/acceptance/test_state.py:96 malformed JSON does not raise NotAnObject | malformed JSON raises `NotAnObject` | tests/acceptance/test_state.py:103 |
| tests/acceptance/test_state.py:98 | raise plain `StateError` for a non-object | tests/acceptance/test_state.py:99 |
| tests/acceptance/test_state.py:101 | malformed JSON read as `{"openPRs": {}}` | tests/acceptance/test_state.py:101 |
| tests/acceptance/test_state.py:103 | malformed JSON raises `NotAnObject` | tests/acceptance/test_state.py:103 |
| tests/acceptance/test_state.py:107 | claims below | see claims |
| claim tests/acceptance/test_state.py:107 only a hex string matching `declines.HEX` in full | `HEX.match` instead of `fullmatch` | tests/acceptance/test_state.py:125 |
| claim tests/acceptance/test_state.py:107 non-strings, wrong-typed `openPRs` or entry, other PRs give None | drop the `isinstance(sha, str)` check; drop the entry dict check; drop the `openPRs` dict check; read the first PR's entry | tests/acceptance/test_state.py:125 |
| tests/acceptance/test_state.py:124 | per row: the breaks above (`abcdef0zz` fails only on `match`; int on the str check; `"x"` entry on the entry check; `[]` and `"x"` `openPRs` on the prs check; PR 6 on the lookup) | tests/acceptance/test_state.py:125 |
| tests/acceptance/test_state.py:125 | the same breaks | tests/acceptance/test_state.py:125 |
| tests/acceptance/test_state.py:136 | claims below | see claims |
| claim tests/acceptance/test_state.py:136 the change is written | replace turned into unlink | tests/acceptance/test_state.py:139 |
| claim tests/acceptance/test_state.py:136 unrelated keys kept | keep only `openPRs` after `fn` | tests/acceptance/test_state.py:139 |
| tests/acceptance/test_state.py:139 | nothing written; unrelated keys dropped | tests/acceptance/test_state.py:139 |
| tests/acceptance/test_state.py:141 | copy over the target instead of `os.replace`, leaving the temp | tests/acceptance/test_state.py:141 |
| tests/acceptance/test_state.py:143 | claims below | see claims |
| claim tests/acceptance/test_state.py:143 created with openPRs plus the change | missing file starts from `{}` | tests/acceptance/test_state.py:145 |
| claim tests/acceptance/test_state.py:143 mode 0o644 | new-file mode 0o600 | tests/acceptance/test_state.py:147 |
| tests/acceptance/test_state.py:145 | missing file starts from `{}` | tests/acceptance/test_state.py:145 |
| tests/acceptance/test_state.py:147 | new-file mode 0o600 | tests/acceptance/test_state.py:147 |
| tests/acceptance/test_state.py:149 | claims below | see claims |
| claim tests/acceptance/test_state.py:149 a stale temp does not block | fixed temp name opened with O_EXCL | tests/acceptance/test_state.py:152 |
| claim tests/acceptance/test_state.py:149 a stale temp does not leak into the write | write via unlink instead of replace | tests/acceptance/test_state.py:153 |
| tests/acceptance/test_state.py:153 | `os.replace` turned into `os.unlink` (run on this test) | tests/acceptance/test_state.py:153 |
| tests/acceptance/test_state.py:154 | delete every `.tmp` in the dir | tests/acceptance/test_state.py:154 |
| tests/acceptance/test_state.py:156 | truncate every `.tmp` in the dir | tests/acceptance/test_state.py:156 |
| tests/acceptance/test_state.py:158 | mode forced to 0o644 | tests/acceptance/test_state.py:162 |
| claim tests/acceptance/test_state.py:158 the target's file mode is kept | mode forced to 0o644 | tests/acceptance/test_state.py:162 |
| tests/acceptance/test_state.py:162 | mode forced to 0o644 | tests/acceptance/test_state.py:162 |
| tests/acceptance/test_state.py:164 | claims below | see claims |
| claim tests/acceptance/test_state.py:164 the target is unchanged when `fn` raises | write before `fn`; swallow `fn`'s error | tests/acceptance/test_state.py:172 |
| claim tests/acceptance/test_state.py:164 StateError and unchanged target on a malformed file | malformed file read as `{}`; overwrite with `{}` then raise | tests/acceptance/test_state.py:175 |
| claim tests/acceptance/test_state.py:164 no temp left behind | temp created before `fn`; temp created on the malformed branch | tests/acceptance/test_state.py:173 |
| tests/acceptance/test_state.py:170 | swallow `RuntimeError` from `fn` | tests/acceptance/test_state.py:170 |
| tests/acceptance/test_state.py:172 | write before `fn` | tests/acceptance/test_state.py:172 |
| tests/acceptance/test_state.py:173 | temp file created before `fn` | tests/acceptance/test_state.py:173 |
| tests/acceptance/test_state.py:175 | malformed file read as `{}` | tests/acceptance/test_state.py:175 |
| tests/acceptance/test_state.py:178 | overwrite the malformed file with `{}` then raise | tests/acceptance/test_state.py:178 |
| tests/acceptance/test_state.py:179 | temp file created on the malformed branch | tests/acceptance/test_state.py:179 |
| tests/acceptance/test_state.py:181 | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:185 |
| claim tests/acceptance/test_state.py:181 a failed write removes its temp file | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:185 |
| tests/acceptance/test_state.py:183 | swallow the write error (`pass` after the unlink) | tests/acceptance/test_state.py:183 |
| tests/acceptance/test_state.py:185 | `os.unlink(tmp)` removed from the failure path | tests/acceptance/test_state.py:185 |
| tests/acceptance/test_state.py:189 | claims below | see claims |
| claim tests/acceptance/test_state.py:189 only `run-*.md` | glob `*.md`; glob `run-*` | tests/acceptance/test_state.py:195 |
| claim tests/acceptance/test_state.py:189 sorted by name, not creation time | sort by mtime (rejected alternative; files are created in reverse name order) | tests/acceptance/test_state.py:195 |
| claim tests/acceptance/test_state.py:189 [] when reports/ is absent | assert `reports/` exists before the glob | tests/acceptance/test_state.py:190 |
| tests/acceptance/test_state.py:190 | assert `reports/` exists | tests/acceptance/test_state.py:190 |
| tests/acceptance/test_state.py:195 | glob `*.md`; `run-*`; mtime sort | tests/acceptance/test_state.py:195 |

## Codegen, build, lint

Codegen and build unset. Lint stages run as above, all green; `shellcheck` absent locally (skipped, per Tooling gaps).

## Invariant check

- No owner answer is lost: nothing under `bot/` touched; script names checked against `bot/*.py` by `test_no_script_name_equals_a_bot_module`.
- Merging stays gated: no `gh pr create/ready/merge` path added; `refresh.py` still only reads PR state and records a head.
- Rules agree across agents: no prompt touched. No state file format or layout change, so no migration or `stateVersion` bump.

## Unverified assumptions

Ticket's existing entry (atomic `os.replace`) holds; none added. A `refresh.py` write now rereads the checkpoint inside `update_checkpoint` instead of reusing the dict `read_checkpoint` returned; tests use a real temp dir, so they show the final content only.

## Defects fixed in this ticket's code

Rework: a non-JSON checkpoint printed `checkpoint.json unreadable: checkpoint.json: <err>`; fixed, test `test_merge.py:547`.

During testing: a `missing file` test whose setter set `openPRs` itself could not tell a missing file starting from `{}` from one starting from `{"openPRs": {}}` (mutation passed); fixed by a setter that does not touch `openPRs`. A `recorded_head` table row for a sha with trailing non-hex text was missing (`match` vs `fullmatch` passed); added.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: f4e782e40bdbe8b23935f1c9513279338996d960

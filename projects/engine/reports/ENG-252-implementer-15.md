# ENG-252 implementer report 15 (Re-spec 3)

- Ticket: ENG-252, `tickets/ENG-252-merge-qualify-open-automerge-py.md` (risk high)
- Branch: `eng-252-merge-qualify-open-automerge-py`
- Tip: `3b45cd9db0b0ed87f48111c37b590cfd27414b4a`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-252-merge-qualify-open-automerge-py`
- Base: `origin/main` at `6e0c43c5c73f9b6ee018fabf0ba511bb145dda43`

## What this pass did

The base moved: ENG-255 merged. `checkout.sh task` reused the checkout at 724780bb. It skipped the own-commit check because the checkout holds no `origin/<branch>` ref, so the script could not rewrite any local commit. I merged `origin/main` into the branch with no rebase (merge commit `7fe8b1bd`). One conflict came up, in `docs/guide.md`: the `BATCH` row takes main's `batch.py` entry, and the `PR` row keeps this branch's `merge.sh` text (`qualify` and `open` through `automerge.py`). `commands/manage.md` merged cleanly. Its Auto-merge section, from `### Auto-merge` to the next `###`, is 5,999 bytes after the merge. At the base it is 10,381 bytes. The bound is 6,000.

Re-spec 3 changes, on top of the merge:
- `a32fdf60`: `open_declines` now also reads `ARCHIVE.md` rows, through the new `archived_rows`. This commit also updates the `automerge.py` docstring's `open` paragraph, updates the `merge.sh` header's `open` entry and its exit 2 list, and adds a new `OpenTest` case.
- `afdfedfb`: wraps the long exit 2 header line.
- `3b45cd9d`: drops a setup assertion that no production break could fail (the mutation rule).

Everything else at 724780bb stands as it was.

## Files touched (this pass)

- `scripts/automerge.py`: new `archived_rows(project)`, which reads `<project>/ARCHIVE.md` with state.graph's table rule and row rule. A missing file gives `[]`. `TableError` and other `OSError`s propagate. `open_declines` adds these rows to the graph rows for the `integrated` test. The docstring's `open` paragraph states the archive rule.
- `scripts/merge.sh`: the header's `open` entry states the archive rule. The exit 2 list names `ARCHIVE.md`.
- `tests/acceptance/test_automerge.py`: `AutomergeCase.graph` gains a `name` argument, so the same row builder writes `ARCHIVE.md`. New `OpenTest.test_an_archived_row_counts_only_when_integrated`.
- `docs/guide.md`: merge-conflict resolution only. Main's `batch.py` is kept in the `BATCH` row.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_automerge.py`: 21 run, 21 pass, at the final tip.
- `python3 -m unittest discover -s tests/acceptance -p test_merge.py`: 33 run, 33 pass, after the code change. Later commits touched only a header comment and a test-file line.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 run, OK, 63 skipped. The skips are the discord.py tests that REPO.md Tooling gaps names.
- Invariants the new case encodes:
  - `open` counts a row archived beside the graph only when its status is `integrated`.
  - A missing `ARCHIVE.md` lists the PR and exits 0.
  - A malformed `ARCHIVE.md` and a directory in its place each exit 2, with nothing on stdout and a stderr message naming `ARCHIVE.md`.
- No acceptance spec outside `test_automerge.py` was added or edited. The full `commands.acceptance` suite was not run; that run belongs to acceptance-test.

## Pre-existing tests edited

None. `test_automerge.py` is this ticket's own new file. The `graph` helper change keeps its default behavior.

## Doc claims

- `scripts/automerge.py` docstring: "which no task row with that pr has as integrated. Task rows are those of TASK-GRAPH.md and of ARCHIVE.md beside it (where graph.sh archive moves a retired row), each read as state.graph reads the graph; an archived row counts only when integrated, and a missing ARCHIVE.md has no rows."
  - Sources: `automerge.py:open_declines`, where line 254 builds `rows` and line 265 builds the `merged` set from `status == "integrated"`.
  - `automerge.py:archived_rows`, lines 239-247: the same `mdtable.tables`/`mdtable.rows` calls and `r["id"] and list(r) == cols` filter as `state.py:graph`, and `FileNotFoundError` gives `[]`.
  - `scripts/graph.sh` lines 164-170: archive writes `$(dirname "$file")/ARCHIVE.md`.
- `scripts/automerge.py` docstring: "An unreadable TASK-GRAPH.md, ARCHIVE.md, or run log is exit 2 with a stderr message naming the file."
  - Source: `open_declines`, lines 262-264, catches `mdtable.TableError` and `OSError`.
  - `TableError` names the file through `where=path`, in `archived_rows` and in `state.graph`.
  - An `OSError` from `open()` carries the filename in its text. The test checks this for the directory case.
- `scripts/merge.sh` header: "(declines.latest is not None and no task row with that pr is integrated: a row of TASK-GRAPH.md, or of ARCHIVE.md beside it, where graph.sh archive moves a retired row; a missing ARCHIVE.md has no rows)". Sources: same as above.
- `scripts/merge.sh` header, exit 2: "for open, an unreadable TASK-GRAPH.md, ARCHIVE.md, or run log". Source: `open_declines`, lines 262-264.

## Pinned outputs

None.

## Mutation checks

Built from `at 3b45cd9db0b0ed87f48111c37b590cfd27414b4a 422dbd850270b14e`.

The test file changed since report 9, so the stale hash meant the table had to be rebuilt. The production lines its breaks named had also moved: the simplify pass at 724780bb moved `decline_lines` into `scripts/declines.py`. So I rebuilt the whole table at the current line numbers and re-ran every break, not only the new items.

All breaks ran in the scratch `mutate-ENG-252` (`checkout.sh scratch ... mutate-ENG-252 <branch> <branch>`, created at 3b45cd9d). The task checkout had no uncommitted changes, so nothing was copied in. No provisioning was needed: the code is stdlib-only, `commands.codegen` is empty, and the Tooling gaps entries do not apply to these tests.

The driver was `/tmp/implementer-ENG-252/r15/mutate.py`. For each break it applies the edit, runs the named test alone (`python3 -m unittest test_automerge.<Class>.<test>` in `tests/acceptance`), records the `test_automerge.py` frames of the first failure and its subtest, then resets with `git checkout -- <file>` and `git diff --exit-code`. All 111 break runs failed, and none survived. `git status` in the scratch was empty before removal.

`tree-record.sh` on the task checkout before the scratch was created and after it was removed: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

Abbreviations: `A` = `scripts/automerge.py`, `M` = `scripts/merge.sh`, `DL` = `scripts/declines.py`. "T:a via b" means test line `a` called helper assertion `b`, which failed.

| item | break (file:line, change) | alternative | failing assertion |
|------|---------------------------|-------------|-------------------|
| tests/acceptance/test_automerge.py:113 | M:180 decline arm `exit 0` -> `exit 1` | | tests/acceptance/test_automerge.py:113 (via 169) |
| tests/acceptance/test_automerge.py:118 | A:236 `return 3` -> `return 0` (row risk) | | tests/acceptance/test_automerge.py:118 (via 224) |
| tests/acceptance/test_automerge.py:123 | M:132 caller check -> `true` | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "usage errors" exit 2 | M:134 gate check -> `true`; M:135 checks form -> `true`; M:136 line-break check -> `true` (each its own row) | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "config errors": exit 4 before the requireChecks match | A:102-103 Off moved after the match at A:107-110 | exit 4 checked after the requireChecks match | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "config errors": absent or empty requireChecks reads true | A:94 `return True` -> `return False` (row "requireChecks absent"); A:92 `!= "false"` -> `== "true"` (row "requireChecks empty") | absent or empty read as false | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "state errors" | A:117 `except (state.StateError, mdtable.TableError, OSError)` -> `except (KeyError,)` (row "unreadable checkpoint") | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "before any gh call" | A:222 `merge_risk(repo, pr)` called before `settings` | gh read first | tests/acceptance/test_automerge.py:152 |
| tests/acceptance/test_automerge.py:144 | A:102-103 Off moved after the match (row "none with requireChecks true, maxMergeRisk empty") | exit 4 checked late | tests/acceptance/test_automerge.py:151 |
| tests/acceptance/test_automerge.py:151 | A:94 absent requireChecks -> False (row "none with requireChecks absent") | | tests/acceptance/test_automerge.py:151 |
| tests/acceptance/test_automerge.py:152 | A:222 gh body read before the checks (row "none with requireChecks true, maxMergeRisk empty") | | tests/acceptance/test_automerge.py:152 |
| tests/acceptance/test_automerge.py:156 | A:205 `>` -> `>=` (row high/high) | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "printing only the pin" | A:232 extra `print("merge it")` added | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "at" the maximum | A:205 `>` -> `>=` (row high/high) | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "below" the maximum | A:205 `>` -> `!=` (row medium/low) | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:158 | A:205 `>` -> `!=` (row medium/low) | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:161 | A:232 prints `qualified #12` with no pin | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:163 | A:205 risk check -> `if False:` | | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "risk above the maximum" | A:205 -> `if False:` | | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "reads only the merge risk line" (any bold word) | A:131 first `**word**` anywhere in the body returned | first bold word in the body | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "reads only the merge risk line" (ticket tier) | A:202 risk taken from the graph row's `risk` cell | ticket risk tier | tests/acceptance/test_automerge.py:168 (via 118) |
| tests/acceptance/test_automerge.py:168 | A:131 first bold word in the body | first bold word in the body | tests/acceptance/test_automerge.py:168 (via 118) |
| tests/acceptance/test_automerge.py:169 | A:206 detail -> `"merge risk %s over %s"` | | tests/acceptance/test_automerge.py:169 |
| tests/acceptance/test_automerge.py:171 | A:126 failed gh read -> body `## Merge risk\n**low**` (row "gh read fails") | | tests/acceptance/test_automerge.py:185 (via 118) |
| claim tests/acceptance/test_automerge.py:171 "is risk" for each unreadable kind | A:137 missing section -> `"low"`; A:136 unknown word -> `"low"`; A:135 regex `\**(\w+)\**`; A:126 non-JSON read as a bare word (each fails its own row) | | tests/acceptance/test_automerge.py:185 (via 118) |
| claim tests/acceptance/test_automerge.py:171 "with a fixed detail" | A:63 `UNREADABLE = "unreadable merge risk"` | | tests/acceptance/test_automerge.py:186 |
| tests/acceptance/test_automerge.py:180 | A:137 `return None` -> `return "low"` (row "no Merge risk section") | | tests/acceptance/test_automerge.py:185 (via 118) |
| tests/acceptance/test_automerge.py:185 | A:136 a word not in LEVELS -> `"low"` (row "word not low, medium, or high") | | tests/acceptance/test_automerge.py:185 (via 118) |
| tests/acceptance/test_automerge.py:186 | A:63 detail text changed | | tests/acceptance/test_automerge.py:186 |
| tests/acceptance/test_automerge.py:188 | A:202 gate checked before risk (row "risk over gate") | reversed pair order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 risk/gate | A:202-208 gate before risk (row "risk over gate") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 gate/stale-body | A:207-211 stale-body before gate (row "gate over stale-body") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 stale-body/stack | A:209-214 stack before stale-body (row "stale-body over stack") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 stack/no-head | A:212-217 no-head before stack (row "stack over no-head") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 no-head/checks | A:215-218 checks class before no-head (row "no-head over checks-pending") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 exit 1 `no current head` over checks-failed | A:183 `no current head` rule -> `if False:` (row "no current head over checks-failed") | | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:202 | A:212-217 no-head before stack (row "stack over no-head") | reversed order | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:206 | A:215-218 checks class before no-head | reversed order | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:208 | A:197 124 -> `checks-failed` (row checks-pending) | | tests/acceptance/test_automerge.py:224 |
| claim tests/acceptance/test_automerge.py:208 "each class alone is the printed class" | A:153 stale-body -> `gate` (row stale-body); A:197 pending -> failed (row checks-pending); A:236 `return 0` (row risk, via 118) | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:220 | A:153 `"stale-body"` -> `"gate"` (row stale-body) | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:224 | A:153 `"stale-body"` -> `"gate"` | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:228 | A:202 `stale_body(...)` run first, its result used at A:209 (row "risk unmet") | eager check | tests/acceptance/test_automerge.py:237 |
| claim tests/acceptance/test_automerge.py:228 "only once risk ... hold" | eager check (row "risk unmet") | eager check | tests/acceptance/test_automerge.py:237 |
| claim tests/acceptance/test_automerge.py:228 "and gate hold" | A:207-211 stale-body before gate (row "gate unmet") | check after risk only | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:232 | A:207-211 stale-body before gate (row "gate unmet") | | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:237 | eager stale-body check (row "risk unmet") | | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:239 | A:143 log argument -> `/dev/null` (row "both hold") | | tests/acceptance/test_automerge.py:239 |
| tests/acceptance/test_automerge.py:241 | A:151 unsaved only when no stale-body line (row "both") | stale-body wins when both | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "map to stale-body" | A:153 stale-body -> `gate` (row "saved body") | | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "or gate" | A:151 unsaved rule -> `if False:` (row "unsaved body") | unsaved classed stale-body | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "none of its lines reach stdout" | A:147 `sys.stdout.write(done.stdout)` added (row "saved body") | stdout passed on | tests/acceptance/test_automerge.py:254 |
| tests/acceptance/test_automerge.py:246 | A:151 unsaved rule -> `if False:` (row "unsaved body") | | tests/acceptance/test_automerge.py:253 |
| tests/acceptance/test_automerge.py:253 | A:153 `"stale-body"` -> `"gate"` (row "saved body") | | tests/acceptance/test_automerge.py:253 |
| tests/acceptance/test_automerge.py:254 | A:152 unsaved detail -> `""` (row "unsaved body") | | tests/acceptance/test_automerge.py:254 |
| tests/acceptance/test_automerge.py:256 | A:154 class `gate` -> `stale-body` (row "first err") | | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "any other failure" | A:150 `== 3` -> `in (2, 3)` (row "spaced err") | exit 2 parsed like 3 | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "is gate" | A:154 class -> `stale-body` | | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "one line of its output" | A:154 whole stderr joined (row "first err"); A:154 no stdout fallback (row "out line"); A:155 exit text changed (row "...exited 7"); A:75 no strip (row "out line") | multi-line stderr reaches the detail | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:269 | A:154 `first_line(done.stderr)` only (row "out line") | | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:274 | A:154 whole stderr as the detail (row "first err") | multi-line stderr | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:275 | A:143 pr argument dropped from the check call | | tests/acceptance/test_automerge.py:275 |
| tests/acceptance/test_automerge.py:280 | A:212 `blocker = None` (row "dependency with a PR in review") | | tests/acceptance/test_automerge.py:296 (via 118) |
| claim tests/acceptance/test_automerge.py:280 "only an open PR below blocks" | A:165 `in ("", pr)` -> `== pr` (no-PR dependency blocks); A:165 a no-row dependency returns a blocker; A:165 `in ("", pr)` -> `== ""` (shared PR blocks); A:167 -> `if True:` (integrated blocks), each failing its own row | each rejected rule | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:292 | A:165 `in ("", pr)` -> `== pr` (row "dependency without a PR") | a dependency with no PR blocks | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:296 | A:162 `for row in own[:1]` (row "second row's dependency") | | tests/acceptance/test_automerge.py:296 (via 118) |
| tests/acceptance/test_automerge.py:297 | A:168 detail `<id> is <status>`, without the PR | | tests/acceptance/test_automerge.py:297 |
| tests/acceptance/test_automerge.py:299 | A:167 -> `if True:` (row "dependency integrated") | | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:303 | A:185 -> `if False:` (row open-pr true PASS HEAD) | recorded head as the open-pr pin | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (open-pr line) | A:185 -> `if False:` | recorded head | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (batch/babysit recorded) | A:185 -> `if required:` (row batch true PASS HEAD) | line SHA for every caller | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (open-pr, requireChecks false) | A:185 -> `if caller == "open-pr":` (row open-pr false none HEAD) | line for open-pr whatever requireChecks | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "the no-head cases" | A:190 no recorded head -> pin `0000000` (via 118); A:189 no `qualified at` -> recorded head (via 118); A:183 `no current head` rule off (row open-pr no_current HEAD) | | tests/acceptance/test_automerge.py:332 |
| claim tests/acceptance/test_automerge.py:303 open-pr with checks never reads the recorded head | A:186-187 non-zero exit -> recorded-head rule (row open-pr `1:...not qualified` None) | recorded head read first | tests/acceptance/test_automerge.py:332 |
| tests/acceptance/test_automerge.py:326 | A:186-187 non-zero exit reads the recorded head (row open-pr `1:...not qualified`, no head) | recorded head read first | tests/acceptance/test_automerge.py:332 |
| tests/acceptance/test_automerge.py:330 | A:185 -> `if required:` (row batch) | | tests/acceptance/test_automerge.py:330 |
| tests/acceptance/test_automerge.py:332 | A:189 `else (None, line)` -> `else (recorded, None)` (row open-pr `0:#12: checks passed`) | | tests/acceptance/test_automerge.py:332 (via 118) |
| tests/acceptance/test_automerge.py:334 | A:186 and A:195 treat a line holding `qualified at` as passing (row batch 124) | line read as evidence | tests/acceptance/test_automerge.py:348 (via 118) |
| claim tests/acceptance/test_automerge.py:334 "never passing evidence" | same break (row batch 124 not qualified at) | line read as evidence | tests/acceptance/test_automerge.py:348 (via 118) |
| tests/acceptance/test_automerge.py:345 | A:197 `== 124` -> `in (124, 5)` (row `5:`) | | tests/acceptance/test_automerge.py:348 |
| tests/acceptance/test_automerge.py:348 | A:197 `== 124` -> `== 5` (row 124) | | tests/acceptance/test_automerge.py:348 |
| tests/acceptance/test_automerge.py:349 | A:197 detail `line` -> `""` | | tests/acceptance/test_automerge.py:349 |
| tests/acceptance/test_automerge.py:353 | DL:76 class compared is the latest line's own class (row "checks-pending after checks-failed") | repeat by PR only | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "holds back a logged line" | DL:76 -> `if True:` (row "checks-failed at the same head") | repeat check skipped | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "by class" | DL:76 class from the latest line (row "checks-pending after checks-failed") | class ignored | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "and recorded head" (headed class at a new head) | DL:76 head passed to `prints` as None (row "checks-failed at a new head") | | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 recorded head, not the pin | A:234 decline head = the pin (row "gate for open-pr") | pin compared instead of the recorded head | tests/acceptance/test_automerge.py:379 |
| claim tests/acceptance/test_automerge.py:353 head ignored for stack, no-head, pending | DL:102 `if cls not in HEADED` -> `if False:` (row "checks-pending at another head") | all classes headed | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:372 | DL:102 all classes headed (row "checks-pending at another head") | | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:376 | A:236 `return 3 if out else 0` (row "checks-failed at the same head") | | tests/acceptance/test_automerge.py:376 |
| tests/acceptance/test_automerge.py:377 | DL:76 -> `if True:` | | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:379 | A:234 pin as the decline head (row "gate for open-pr") | pin instead of the recorded head | tests/acceptance/test_automerge.py:379 |
| tests/acceptance/test_automerge.py:383 | DL:61 resolved rule -> `if False:` | resolved lines ignored | tests/acceptance/test_automerge.py:389 |
| claim tests/acceptance/test_automerge.py:383 "a later merged line lets the same decline print again" | DL:61 -> `if False:` | | tests/acceptance/test_automerge.py:389 |
| tests/acceptance/test_automerge.py:385 | DL:76 -> `if True:` | | tests/acceptance/test_automerge.py:385 |
| tests/acceptance/test_automerge.py:388 | A:236 `return 3 if not out else 0` | | tests/acceptance/test_automerge.py:388 |
| tests/acceptance/test_automerge.py:389 | DL:77 a trailing space added to the line | | tests/acceptance/test_automerge.py:389 |
| tests/acceptance/test_automerge.py:391 | A:234 qualify drops the `issue:` line | detail dropped without the issue line | tests/acceptance/test_automerge.py:395 |
| claim tests/acceptance/test_automerge.py:391 "dropped as merge.sh decline drops it" | A:234 qualify drops the `issue:` line | | tests/acceptance/test_automerge.py:395 |
| tests/acceptance/test_automerge.py:395 | A:234 qualify drops the `issue:` line | | tests/acceptance/test_automerge.py:395 |
| tests/acceptance/test_automerge.py:396 | DL:73 `dropped = False` | detail head kept | tests/acceptance/test_automerge.py:396 |
| tests/acceptance/test_automerge.py:399 | A:236 exit 0 when only the issue line prints | | tests/acceptance/test_automerge.py:399 |
| tests/acceptance/test_automerge.py:400 | A:234 qualify prints the issue line only with a decline line | issue line only with the decline line | tests/acceptance/test_automerge.py:400 |
| tests/acceptance/test_automerge.py:401 | DL:76 -> `if True:`; DL:79 `if dropped and out:` (each its own run) | | tests/acceptance/test_automerge.py:401 |
| tests/acceptance/test_automerge.py:403 | A:232 `gh pr ready` call added (row qualifies) | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "never readies" | A:232 `gh pr ready` call added (row qualifies) | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "or merges" | A:232 `gh pr merge` call added (row qualifies) | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "a repeat call gives the same output" | A:235 qualify appends its own decline line to `<log>` (row "declines on a stale body") | qualify logs the line itself | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:405 | A:235 qualify logs its own line (row "declines on a stale body") | | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:411 | A:235 qualify logs its own line | | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:412 | A:224 a checkpoint.json write after the state read (row qualifies) | | tests/acceptance/test_automerge.py:412 |
| tests/acceptance/test_automerge.py:413 | A:232 `gh pr merge` call added | | tests/acceptance/test_automerge.py:413 |
| tests/acceptance/test_automerge.py:429 | A:267 integrated check dropped | an integrated PR listed | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 "each open latest decline" | A:267 integrated check dropped; A:267 `declines.latest` check dropped (resolved PR listed); A:261 first line kept (reopened #16 prints the old line) | | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 "by PR number" | A:266 `sorted(last)` (string order) | string sort | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 openPRs changes nothing | A:267 listed only when in `openPRs` | openPRs consulted | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:445 | A:267 listed only when in `openPRs` (row `{'openPRs': {}}`) | openPRs consulted | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:448 | A:266 `sorted(last)` | string sort | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:449 | A:266 a `gh pr list` call added | | tests/acceptance/test_automerge.py:449 |
| tests/acceptance/test_automerge.py:451 | A:261 the first line per PR kept | earlier line printed | tests/acceptance/test_automerge.py:457 |
| claim tests/acceptance/test_automerge.py:451 "the later line" | A:261 first line kept | earlier line | tests/acceptance/test_automerge.py:457 |
| claim tests/acceptance/test_automerge.py:451 "from needs-you on" | A:260 `line.rstrip()` (prefix kept); A:260 `.rstrip("\n")` (trailing spaces kept) | time prefix kept | tests/acceptance/test_automerge.py:457 |
| tests/acceptance/test_automerge.py:457 | A:260 whole line kept | prefix kept | tests/acceptance/test_automerge.py:457 |
| tests/acceptance/test_automerge.py:460 | A:269 `return 0 if last else 1` | | tests/acceptance/test_automerge.py:462 |
| claim tests/acceptance/test_automerge.py:460 "exit 0 for none" | A:269 exit 1 when none | | tests/acceptance/test_automerge.py:462 |
| claim tests/acceptance/test_automerge.py:460 "2 for an unreadable graph" | A:262 `except (OSError,)`, so TableError goes uncaught | | tests/acceptance/test_automerge.py:466 |
| tests/acceptance/test_automerge.py:462 | A:269 exit 1 when none | | tests/acceptance/test_automerge.py:462 |
| tests/acceptance/test_automerge.py:466 | A:262 `except (OSError,)` | | tests/acceptance/test_automerge.py:466 |
| tests/acceptance/test_automerge.py:467 | A:263 message without the file name | | tests/acceptance/test_automerge.py:467 |
| tests/acceptance/test_automerge.py:469 | A:254 `+ archived_rows(project)` dropped (row integrated) | reads only TASK-GRAPH.md | tests/acceptance/test_automerge.py:490 |
| claim tests/acceptance/test_automerge.py:469 "an archived row counts" | A:254 archive rows dropped (row integrated) | reads only TASK-GRAPH.md | tests/acceptance/test_automerge.py:490 |
| claim tests/acceptance/test_automerge.py:469 "only when integrated" | A:254 every archived row counted as integrated (row "not integrated") | any archived row counts | tests/acceptance/test_automerge.py:490 |
| tests/acceptance/test_automerge.py:480 | A:244-245 missing file re-raised (row missing); A:244 `except OSError:` returns no rows (row "a directory"); A:247 `strict=False` (row malformed); A:254 archived rows forced integrated (row "not integrated"), each its own run | | tests/acceptance/test_automerge.py:490 |
| tests/acceptance/test_automerge.py:490 | A:244 `except FileNotFoundError` -> `except OSError` (row "a directory") | unreadable archive read as missing | tests/acceptance/test_automerge.py:490 |
| tests/acceptance/test_automerge.py:492 | A:247 `where=path` dropped (row malformed); A:263 message without the file name (row malformed) | | tests/acceptance/test_automerge.py:492 |
| tests/acceptance/test_automerge.py:494 | M:119 qualify usage line removed | | tests/acceptance/test_automerge.py:497 |
| claim tests/acceptance/test_automerge.py:494 "lists qualify" | M:119 removed | | tests/acceptance/test_automerge.py:497 |
| claim tests/acceptance/test_automerge.py:494 "and open" | M:122 removed | | tests/acceptance/test_automerge.py:498 |
| tests/acceptance/test_automerge.py:496 | M:124 `exit 2` -> `exit 1` | | tests/acceptance/test_automerge.py:496 |
| tests/acceptance/test_automerge.py:497 | M:119 removed | | tests/acceptance/test_automerge.py:497 |
| tests/acceptance/test_automerge.py:498 | M:122 removed | | tests/acceptance/test_automerge.py:498 |

## Codegen, build, lint

- `commands.codegen` and `commands.build` are empty in REPO.md, so neither was run.
- `commands.lint` (through `run.sh`) exits 0. It covers `bash -n`, `py_compile`, `shellcheck -S warning` (shellcheck is present and ran), `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh`.
- `bash -n` and `shellcheck -S warning` on `scripts/merge.sh` after the final header edit: clean.
- `git diff --stat origin/main` lists only this ticket's files: `commands/manage.md`, `docs/guide.md`, `scripts/automerge.py`, `scripts/declines.py`, `scripts/merge.sh`, `tests/acceptance/test_automerge.py`. No tool made changes of its own.

## Invariant check

- Merging stays gated: upheld. `open` still makes no `gh` call (O1 line 449), and `qualify` is unchanged.
- Rules agree across agents: upheld. `open`'s archive rule is stated in the `automerge.py` docstring and the `merge.sh` header and in no prompt. manage.md is not changed in this pass.
- Plugin paths stay portable: upheld, with no prompt edits in this pass.
- State upgrades are never skipped: no state format change. `ARCHIVE.md` is an existing file that `graph.sh archive` writes, and it is only read here.

## Unverified assumptions added

None. The `ARCHIVE.md` layout was read from `scripts/graph.sh` (archive arm, lines 164-170), and the test writes the file in that layout. No external behavior is faked.

## Defects fixed in code this ticket adds

- `scripts/automerge.py:open_declines`: a PR whose row had been archived as `integrated` was listed as an open decline. Covered by `OpenTest.test_an_archived_row_counts_only_when_integrated`.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 3b45cd9db0b0ed87f48111c37b590cfd27414b4a

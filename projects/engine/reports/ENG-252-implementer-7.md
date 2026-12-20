# ENG-252 implementer report 7

- Ticket: ENG-252 (Feature, risk high), first implementation pass (no Rework section; Re-spec 1 and 2 say no branch work existed).
- Branch: `eng-252-merge-qualify-open-automerge-py`, base `origin/main` (3ddccee).
- Tip: `c007227dc49ea9dc36132b6137556cb812d594ab`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-252-merge-qualify-open-automerge-py`
- Commits: 0f75fb5 (feature), ece389d (drop a redundant assertion), c007227 (docstring wording).
- Own-commit check: skipped. The checkout did not exist before the `checkout.sh task` call.

## Files touched

- `scripts/automerge.py` (new, 276 lines, about 200 of logic and the rest docstring): `qualify` (check order, lazy class evaluation, merge-risk read, stale-body parse, stack, pin/no-head, checks classes, the `merge.sh decline` output rule) and `open`.
- `scripts/merge.sh`: header and `usage()` list `qualify` and `open`, with arguments, check order, and exits. Adds the `qualify:8` and `open:2` argument checks and execs into `automerge.py`. `run`, `decline`, and `refresh` are unchanged.
- `commands/manage.md`: the Auto-merge section is now the `merge.sh qualify` call plus an exit table, with pointers to the headers. Its Head pin, Failed merge, Decline line, and denial paragraphs are kept. The Stale PR body bullet for Auto-merge now says `qualify` runs the check.
- `docs/guide.md`: the `PR` row's `merge.sh` entry names `qualify` and `open` through `automerge.py`.
- `tests/acceptance/test_automerge.py` (new): 20 tests on `ScratchCase`. It has a gh stub that answers by subcommand, and a copied scripts dir whose `stale-body.sh` is replaced by a stub for the failure-detail cases.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_automerge.py`: 20 run, 20 pass. What they encode:
  - Exit order: usage errors, then maxMergeRisk exit 4, then requireChecks, then state. There is no gh call before any of them.
  - Merge risk: only the bold word under `## Merge risk` is read; the ticket tier is never used.
  - Class order: every adjacent pair, and each class on its own.
  - `stale-body.sh check` runs only once risk and gate hold, and its stdout is parsed but never copied. Unsaved maps to `gate`, also alongside a saved body. A failure detail is one stripped line.
  - Stack: blocks only on a dependency row with an open PR of its own.
  - Pin source per caller. The `no-head` cases. A non-zero `<checks>` exit is never passing evidence.
  - Exit 3 output equals `merge.sh decline` output, including the repeat rule (by class and by recorded head, never the pin), the later `resolved:` reset, and the detail-head drop.
  - No `gh pr ready` or `gh pr merge`, no file write, and the same output on a repeat call.
  - `open`: the listing rule, ascending PR order, the decline line printed from `needs-you:` on (the later line, time prefix dropped), exit codes, and the usage text.
- `python3 -m unittest discover -s tests/acceptance -p 'test_merge*.py'`: 53 run, 53 pass. That includes `test_merge.py` (33), with no assertion edited.
- `test_allow.py` 13/13, `test_next.py` 58/58, and `test_checkout.py` 169/169 pass. These are the other acceptance files that name manage.md or merge.sh.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 run, OK, 63 skipped. The skips are discord.py, absent locally per REPO.md Tooling gaps.
- Acceptance spec file added: `tests/acceptance/test_automerge.py`. Single-file command: `python3 -m unittest discover -s tests/acceptance -p 'test_automerge.py'`, run through `run.sh` (`commands.acceptanceSetup` is empty). Result: 20/20 OK.

## Pre-existing tests edited

None.

## Doc claims

- `scripts/automerge.py` docstring:
  - "qualify evaluates the classes in Decline line order and stops at the first unmet one, so a later class's reads and writes never run once an earlier one is unmet": `automerge.py:first_unmet` returns at each unmet class before calling the next reader.
  - risk paragraph: `merge_risk`, `first_unmet`.
  - gate paragraph: `first_unmet`.
  - stale-body paragraph: `stale_body`. The narrowed sentence "a call that cannot start is class gate with its error's first line" is the `except OSError` branch.
  - stack paragraph: `blocking_dependency`.
  - no-head paragraph: `pin_or_no_head`.
  - checks paragraphs: `checks_class`.
  - "prints what merge.sh decline prints for that class, detail, and the recorded head (never the pin)": `qualify` passes `state.recorded_head(cp, pr)` to `decline_lines`, which mirrors the `merge.sh` decline heredoc line for line.
  - "It writes nothing but what stale-body.sh check writes, and never readies or merges a PR": no `open(..., "w")` or gh write call exists in the module.
  - open paragraph: `open_declines`.
- `scripts/merge.sh` header:
  - The new first lines: the `qualify` and `open` dispatch.
  - The `qualify:` block, checks 1 to 4: the `qualify:8` case arm, then `automerge.py:settings` and `read_state`, called in that order before `first_unmet`.
  - "stale-body.sh check runs only once risk and gate hold": `first_unmet`.
  - The exits: `automerge.py:qualify` returns 0, 3, 4, or 2.
  - The `open:` block: `open_declines`.
  - The Exit 2 additions: the `qualify:8` checks, `settings`/`read_state` raising `Usage`, and the `open_declines` except branch.
- `commands/manage.md` Auto-merge:
  - "`qualify` adds an unsaved body" (to `gate`): `stale_body` returns gate on `open #<n> unsaved`.
  - "which the script runs (Stale PR body, Batch gate) once `risk` and `gate` hold": `first_unmet`.
  - The exit table: `automerge.py:qualify` together with the merge.sh exit-2 checks.
  - "the pin `qualify` prints ... for the open-PR pass with `requireChecks` true, the SHA after `qualified at` in its step 3 line; otherwise the recorded `openPRs.<PR>.headSha`": `pin_or_no_head`.
  - "The `automerge.py` header maps each `<checks>` exit to its class (124 `checks-pending`; 1 naming `no current head` `no-head`; other non-zero, config exit 5 included, `checks-failed`)": `checks_class`, and `pin_or_no_head` line 180.
  - "The repeat rule (`declines.py`; `merge.sh` decline) prints a line only for a new class, a new recorded head for `risk`, `gate`, `stale-body`, and `checks-failed`, or after a later `resolved: PR #<n> <file> (merged)` or `(closed)` line": `declines.prints` and `declines.latest`.
  - The denial paragraph: "When the permission check denies `merge.sh` (`qualify`, `open`, `run`, or `decline`)". This is prose routing with no code behind it.
- Stale PR body bullet: "`merge.sh qualify` runs `stale-body.sh check` for that PR itself and maps its open items to classes (Auto-merge)". Backed by `stale_body`.
- `docs/guide.md`: "decides Auto-merge qualification with `qualify` and lists open declines with `open`, both through `automerge.py`". Backed by the `merge.sh` dispatch.
- Section byte count, `### Auto-merge` up to `### Rebases`: 10,381 bytes at the base and 5,987 after. manage.md as a whole went from 169,049 to 164,469 bytes.

## Pinned outputs

None; the ticket asks for no pinned engine values. The detail wording below is my own (the ticket leaves it to the implementer). The tests compare against `merge.sh decline` with the same detail.
- `merge risk <word> is above maxMergeRisk <max>`, from `test_risk_above_the_maximum_reads_only_the_merge_risk_line` (risk high, max medium).
- The `stack` detail `#<pr> (<id>) is <status>`.
- The `no-head` detail `no recorded head`.

## Mutation checks

Listing the table was built from (task checkout against `origin/main`): `at ece389d2779114cf315c27633d7dc69ac9ce2d33 5d51d671bbc71f4d`. At the final tip c007227 the listing prints the same hash, `5d51d671bbc71f4d`; that commit changed only a docstring in a non-test file.

The checks ran in the `mutate-ENG-252` scratch, created by `checkout.sh scratch ... mutate-ENG-252 <branch> <branch>` at ece389d. No provisioning was needed: the scripts and tests are stdlib-only, `commands.codegen` is empty, and nothing in Tooling gaps applies. `tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before the scratch was made and after it was removed. The two match. The scratch was committed clean, so nothing needed copying.

Each break ran as `python3 -m unittest test_automerge.<Class>.<test>` from the scratch's `tests/acceptance`, followed by `git checkout -- <file>` and `git diff --exit-code`. Production line numbers below are at the tip. `A` = `scripts/automerge.py`, `M` = `scripts/merge.sh`. In the last column, `a>b` means the test line `a` called the helper assertion `b`, which failed.

| item | break (file:line, change) | alternative | failing assertion |
|------|---------------------------|-------------|-------------------|
| tests/acceptance/test_automerge.py:113 | M:188 decline arm `exit 0` -> `exit 1` | | tests/acceptance/test_automerge.py:113 (via 169) |
| tests/acceptance/test_automerge.py:118 | A:248 `return 3` -> `return 0` | | tests/acceptance/test_automerge.py:118 (via 224) |
| tests/acceptance/test_automerge.py:123 | M:129 caller check -> `true` | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "usage errors" exit 2 | M:131 gate check -> `true`; M:132 checks form -> `true`; M:133 line-break check -> `true` | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "config errors" (exit 4 before requireChecks; unknown values exit 2) | A:98-100 Off raised after the requireChecks match | exit 4 checked after requireChecks | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "config errors" absent/empty requireChecks reads true | A:91 `return True` -> `return False`; A:89 `!= "false"` -> `== "true"` | absent/empty read as false | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "state errors" | A:114 `except (...)` -> `except ()` | | tests/acceptance/test_automerge.py:151 |
| claim tests/acceptance/test_automerge.py:123 "before any gh call" | A:233 `merge_risk(repo, pr)` called first in `qualify` | | tests/acceptance/test_automerge.py:152 |
| tests/acceptance/test_automerge.py:144 | A:98-100 Off moved after the requireChecks match (rows "none with requireChecks true, maxMergeRisk empty", "bad requireChecks, maxMergeRisk empty") | exit 4 checked late | tests/acceptance/test_automerge.py:151 |
| tests/acceptance/test_automerge.py:151 | A:91 absent requireChecks -> False (row "none with requireChecks absent") | | tests/acceptance/test_automerge.py:151 |
| tests/acceptance/test_automerge.py:152 | A:233 gh body read before the checks | | tests/acceptance/test_automerge.py:152 |
| tests/acceptance/test_automerge.py:156 | A:202 `>` -> `>=` | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "printing only the pin" | A:244 an extra `print("merge it")` | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "at" the maximum | A:202 `>` -> `>=` (rows high/high, medium/medium) | | tests/acceptance/test_automerge.py:161 |
| claim tests/acceptance/test_automerge.py:156 "below" the maximum | A:202 `>` -> `!=` (row medium/low) | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:158 | A:202 `>` -> `!=` (row medium/low) | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:161 | A:244 prints `qualified #12` with no pin | | tests/acceptance/test_automerge.py:161 |
| tests/acceptance/test_automerge.py:163 | A:202 risk check -> `if False:` | | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "risk above the maximum" | A:202 -> `if False:` | | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "reads only the merge risk line" (any bold word) | A:128 first `**word**` anywhere in the body | first bold word in the body | tests/acceptance/test_automerge.py:168 (via 118) |
| claim tests/acceptance/test_automerge.py:163 "reads only the merge risk line" (ticket tier) | A:199 risk taken from the graph row's `risk` cell | ticket risk tier | tests/acceptance/test_automerge.py:168 (via 118) |
| tests/acceptance/test_automerge.py:168 | A:128 first bold word in the body | first bold word in the body | tests/acceptance/test_automerge.py:168 (via 118) |
| tests/acceptance/test_automerge.py:169 | A:203 detail `"merge risk %s over %s"` | | tests/acceptance/test_automerge.py:169 |
| tests/acceptance/test_automerge.py:171 | A:123 failed gh read -> body `## Merge risk\n**low**` | | tests/acceptance/test_automerge.py:185 (via 118) |
| claim tests/acceptance/test_automerge.py:171 "is risk" (each unreadable kind) | A:133 missing section -> `"low"`; A:133 unknown word -> `"low"`; A:132 regex `\**(\w+)\**`; A:123 non-JSON -> raw body read; A:123 gh failure -> low body | | tests/acceptance/test_automerge.py:185 (via 118) |
| claim tests/acceptance/test_automerge.py:171 "with a fixed detail" | A:60 `UNREADABLE = "unreadable merge risk"` | | tests/acceptance/test_automerge.py:186 |
| tests/acceptance/test_automerge.py:180 | A:133 after the loop `return None` -> `return "low"` (row "no Merge risk section") | | tests/acceptance/test_automerge.py:185 (via 118) |
| tests/acceptance/test_automerge.py:185 | A:133 a word not in LEVELS -> "low" (row "word not low, medium, or high") | | tests/acceptance/test_automerge.py:185 (via 118) |
| tests/acceptance/test_automerge.py:186 | A:60 detail text changed | | tests/acceptance/test_automerge.py:186 |
| tests/acceptance/test_automerge.py:188 | A:199-205 gate checked before risk | reversed pair order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 risk/gate | A:199-205 gate before risk (row "risk over gate") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 gate/stale-body | A:204-208 stale-body before gate (row "gate over stale-body") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 stale-body/stack | A:206-211 stack before stale-body (row "stale-body over stack") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 stack/no-head | A:209-214 no-head before stack (row "stack over no-head") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 no-head/checks | A:212-215 checks class before no-head (rows "no-head over checks-pending", "no-head over checks-failed") | reversed order | tests/acceptance/test_automerge.py:206 |
| claim tests/acceptance/test_automerge.py:188 exit 1 `no current head` over checks-failed | A:180 `no current head` rule -> `if False:` (row "no current head over checks-failed") | | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:202 | A:209-214 no-head before stack (row "stack over no-head") | reversed order | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:206 | A:212-215 checks class before no-head | reversed order | tests/acceptance/test_automerge.py:206 |
| tests/acceptance/test_automerge.py:208 | A:194 124 -> `checks-failed` (row checks-pending) | | tests/acceptance/test_automerge.py:224 |
| claim tests/acceptance/test_automerge.py:208 "each class alone is the printed class" | A:150 stale-body -> `gate` (row stale-body); A:194 pending -> failed (row checks-pending); A:248 exit 0 (every row) | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:220 | A:150 `"stale-body"` -> `"gate"` (row stale-body) | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:224 | A:150 `"stale-body"` -> `"gate"` | | tests/acceptance/test_automerge.py:224 |
| tests/acceptance/test_automerge.py:228 | A:199 `stale_body(...)` called first, its result used in place | eager check, then ordered evaluation | tests/acceptance/test_automerge.py:237 |
| claim tests/acceptance/test_automerge.py:228 "only once risk ... hold" | eager check (row "risk unmet") | eager check | tests/acceptance/test_automerge.py:237 |
| claim tests/acceptance/test_automerge.py:228 "and gate hold" | A:204-208 stale-body before gate (row "gate unmet") | check after risk only | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:232 | A:204-208 stale-body before gate (row "gate unmet") | | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:237 | eager stale-body check (rows "risk unmet", "gate unmet") | | tests/acceptance/test_automerge.py:237 |
| tests/acceptance/test_automerge.py:239 | A:140 log argument -> `/dev/null` (row "both hold") | | tests/acceptance/test_automerge.py:239 |
| tests/acceptance/test_automerge.py:241 | A:148 stale-body line checked before unsaved (row "both") | stale-body wins when both | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "map to stale-body" | A:150 stale-body -> `gate` (row "saved body") | | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "or gate" | A:148 unsaved rule -> `if False:` (rows "unsaved body", "both") | unsaved classed stale-body | tests/acceptance/test_automerge.py:253 |
| claim tests/acceptance/test_automerge.py:241 "none of its lines reach stdout" | A:144 `sys.stdout.write(done.stdout)` added | stdout passed on | tests/acceptance/test_automerge.py:254 |
| tests/acceptance/test_automerge.py:246 | A:148 unsaved rule -> `if False:` (row "unsaved body") | | tests/acceptance/test_automerge.py:253 |
| tests/acceptance/test_automerge.py:253 | A:150 `"stale-body"` -> `"gate"` (row "saved body") | | tests/acceptance/test_automerge.py:253 |
| tests/acceptance/test_automerge.py:254 | A:149 unsaved detail -> `""` | | tests/acceptance/test_automerge.py:254 |
| tests/acceptance/test_automerge.py:256 | A:151 class `gate` -> `stale-body` | | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "any other failure" | A:147 `== 3` -> `in (2, 3)` (row "spaced err", an exit 2 holding an `open #12 stale-body` line) | exit 2 parsed like 3 | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "is gate" | A:151 class -> `stale-body` | | tests/acceptance/test_automerge.py:274 |
| claim tests/acceptance/test_automerge.py:256 "one line of its output" | A:151 whole stderr joined (rows "first err", "out line"); A:151 no stdout fallback (row "out line"); A:152 exit text changed (row "...exited 7"); A:72 no strip (rows "out line", "spaced err") | multi-line stderr reaches the detail | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:269 | A:151 `first_line(done.stderr)` only (row "out line") | | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:274 | A:151 whole stderr as the detail | multi-line stderr | tests/acceptance/test_automerge.py:274 |
| tests/acceptance/test_automerge.py:275 | A:140 pr argument dropped from the check call | | tests/acceptance/test_automerge.py:275 |
| tests/acceptance/test_automerge.py:280 | A:209 `blocker = None` | | tests/acceptance/test_automerge.py:296 (via 118) |
| claim tests/acceptance/test_automerge.py:280 "only an open PR below blocks" | A:162 a dependency with no PR blocks; A:162 a no-row dependency blocks; A:162 a shared PR blocks; A:164 an integrated dependency blocks | each rejected rule | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:292 | A:162 `in ("", pr)` -> `== pr` (row "dependency without a PR") | a dependency with no PR blocks | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:296 | A:159 `for row in own[:1]` (row "second row's dependency") | | tests/acceptance/test_automerge.py:296 (via 118) |
| tests/acceptance/test_automerge.py:297 | A:165 detail `<id> is <status>` (without the PR) | | tests/acceptance/test_automerge.py:297 |
| tests/acceptance/test_automerge.py:299 | A:164 -> `if True:` (row "dependency integrated") | | tests/acceptance/test_automerge.py:299 |
| tests/acceptance/test_automerge.py:303 | A:182 -> `if False:` (recorded head for every caller) | recorded head as the open-pr pin | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (open-pr line) | A:182 -> `if False:` (open-pr rows with PASS) | recorded head | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (batch/babysit recorded) | A:182 -> `if required:` (batch, babysit rows) | line SHA for every caller | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "pin source per caller" (open-pr, requireChecks false) | A:182 -> `if caller == "open-pr":` | line for open-pr whatever requireChecks | tests/acceptance/test_automerge.py:330 |
| claim tests/acceptance/test_automerge.py:303 "the no-head cases" | A:187 no recorded head -> pin None; A:186 no `qualified at` -> recorded head; A:180 `no current head` rule off | | tests/acceptance/test_automerge.py:332 |
| claim tests/acceptance/test_automerge.py:303 open-pr with checks never reads the recorded head | A:183-184 non-zero exit -> recorded-head rule | recorded head read first | tests/acceptance/test_automerge.py:332 |
| tests/acceptance/test_automerge.py:326 | A:183-184 non-zero exit reads the recorded head (rows open-pr `1:...not qualified`, `124` with no head) | recorded head read first | tests/acceptance/test_automerge.py:332 |
| tests/acceptance/test_automerge.py:330 | A:182 -> `if required:` (rows batch, babysit) | | tests/acceptance/test_automerge.py:330 |
| tests/acceptance/test_automerge.py:332 | A:186 `else (None, line)` -> `else (recorded, None)` (row open-pr `0:#12: checks passed`) | | tests/acceptance/test_automerge.py:332 (via 118) |
| tests/acceptance/test_automerge.py:334 | A:183 and A:192 treat a line holding `qualified at` as passing | line read as evidence | tests/acceptance/test_automerge.py:348 (via 118) |
| claim tests/acceptance/test_automerge.py:334 "never passing evidence" | same break (rows batch 124, open-pr 124 with and without a head) | line read as evidence | tests/acceptance/test_automerge.py:348 (via 118) |
| tests/acceptance/test_automerge.py:345 | A:194 `== 124` -> `in (124, 5)` (row `5:`) | | tests/acceptance/test_automerge.py:348 |
| tests/acceptance/test_automerge.py:348 | A:194 `== 124` -> `== 5` (rows 124, 5) | | tests/acceptance/test_automerge.py:348 |
| tests/acceptance/test_automerge.py:349 | A:194 detail `line` -> `""` | | tests/acceptance/test_automerge.py:349 |
| tests/acceptance/test_automerge.py:353 | A:224 class ignored (latest class used) | repeat by PR only | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "holds back a logged line" | A:224 -> `if True:` (rows at the same head) | repeat check skipped | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "by class" | A:224 class taken from the latest line (row "checks-pending after checks-failed") | class ignored | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 "and recorded head" (headed new head) | A:224 head passed as None (row "checks-failed at a new head") | | tests/acceptance/test_automerge.py:377 |
| claim tests/acceptance/test_automerge.py:353 recorded head, not the pin | A:246 decline head = open-pr line SHA (row "gate for open-pr") | pin compared instead of the recorded head | tests/acceptance/test_automerge.py:379 |
| claim tests/acceptance/test_automerge.py:353 head ignored for stack/no-head/pending | A:224 every class compares heads (rows "checks-pending at another head", "stack at another head") | all classes headed | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:372 | A:224 all classes headed | | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:376 | A:248 `return 3 if out else 0` | | tests/acceptance/test_automerge.py:376 |
| tests/acceptance/test_automerge.py:377 | A:224 -> `if True:` | | tests/acceptance/test_automerge.py:377 |
| tests/acceptance/test_automerge.py:379 | A:246 pin as the decline head (row "gate for open-pr") | pin instead of the recorded head | tests/acceptance/test_automerge.py:379 |
| tests/acceptance/test_automerge.py:383 | scripts/declines.py:62 a resolved line no longer clears | resolved lines ignored | tests/acceptance/test_automerge.py:389 |
| claim tests/acceptance/test_automerge.py:383 "a later merged line lets the same decline print again" | same break | | tests/acceptance/test_automerge.py:389 |
| tests/acceptance/test_automerge.py:385 | A:224 -> `if True:` | | tests/acceptance/test_automerge.py:385 |
| tests/acceptance/test_automerge.py:388 | A:248 `return 3 if not out else 0` | | tests/acceptance/test_automerge.py:388 |
| tests/acceptance/test_automerge.py:389 | A:225 a trailing space added to the line | | tests/acceptance/test_automerge.py:389 |
| tests/acceptance/test_automerge.py:391 | A:221 `dropped = False` | detail head kept | tests/acceptance/test_automerge.py:395 |
| claim tests/acceptance/test_automerge.py:391 "dropped as merge.sh decline drops it" | A:221 `dropped = False` | | tests/acceptance/test_automerge.py:395 |
| tests/acceptance/test_automerge.py:395 | A:221 `dropped = False` | | tests/acceptance/test_automerge.py:395 |
| tests/acceptance/test_automerge.py:396 | A:221 and M:178 both `dropped = False` | | tests/acceptance/test_automerge.py:396 |
| tests/acceptance/test_automerge.py:399 | A:248 exit 0 when only the issue line prints | | tests/acceptance/test_automerge.py:399 |
| tests/acceptance/test_automerge.py:400 | A:227 `if dropped and out:` | issue line only with the decline line | tests/acceptance/test_automerge.py:400 |
| tests/acceptance/test_automerge.py:401 | A:224 and M:181 repeat rule -> `if True:` | | tests/acceptance/test_automerge.py:401 |
| tests/acceptance/test_automerge.py:403 | A:244 `gh pr ready` called after qualifying | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "never readies" | A:244 `gh pr ready` call added (row qualifies) | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "or merges" | A:244 `gh pr merge` call added (row qualifies) | | tests/acceptance/test_automerge.py:413 |
| claim tests/acceptance/test_automerge.py:403 "a repeat call gives the same output" | A:246 qualify appends its own decline line to `<log>` (row "declines on a stale body") | qualify logs the line itself | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:405 | A:246 qualify logs its own line (row "declines on a stale body") | | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:411 | A:246 qualify logs its own line | | tests/acceptance/test_automerge.py:411 |
| tests/acceptance/test_automerge.py:412 | A:236 `state.update_checkpoint(...)` after the state read | | tests/acceptance/test_automerge.py:412 |
| tests/acceptance/test_automerge.py:413 | A:244 `gh pr merge` call added | | tests/acceptance/test_automerge.py:413 |
| tests/acceptance/test_automerge.py:429 | A:268 integrated check dropped | an integrated PR listed | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 "each open latest decline" | A:268 integrated check dropped; A:268 `declines.latest` check dropped (resolved PR listed); A:262 first line kept (reopened #16 prints the old line) | | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 "by PR number" | A:267 `sorted(last)` (string order) | string sort | tests/acceptance/test_automerge.py:448 |
| claim tests/acceptance/test_automerge.py:429 openPRs changes nothing | A:268 listed only when in `openPRs` | openPRs consulted | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:445 | A:268 listed only when in `openPRs` (both checkpoint rows) | openPRs consulted | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:448 | A:267 `sorted(last)` | string sort | tests/acceptance/test_automerge.py:448 |
| tests/acceptance/test_automerge.py:449 | A:266 a `gh pr list` call added | | tests/acceptance/test_automerge.py:449 |
| tests/acceptance/test_automerge.py:451 | A:262 the first line per PR kept | earlier line printed | tests/acceptance/test_automerge.py:457 |
| claim tests/acceptance/test_automerge.py:451 "the later line" | A:262 first line kept | earlier line | tests/acceptance/test_automerge.py:457 |
| claim tests/acceptance/test_automerge.py:451 "from needs-you on" | A:261 `line.rstrip()` (prefix kept); A:261 `.rstrip("\n")` (trailing spaces kept) | time prefix kept | tests/acceptance/test_automerge.py:457 |
| tests/acceptance/test_automerge.py:457 | A:261 whole line kept | prefix kept | tests/acceptance/test_automerge.py:457 |
| tests/acceptance/test_automerge.py:460 | A:270 `return 0 if last else 1` | | tests/acceptance/test_automerge.py:462 |
| claim tests/acceptance/test_automerge.py:460 "exit 0 for none" | A:270 exit 1 when none | | tests/acceptance/test_automerge.py:462 |
| claim tests/acceptance/test_automerge.py:460 "2 for an unreadable graph" | A:263 TableError no longer caught | | tests/acceptance/test_automerge.py:466 |
| tests/acceptance/test_automerge.py:462 | A:270 exit 1 when none | | tests/acceptance/test_automerge.py:462 |
| tests/acceptance/test_automerge.py:466 | A:263 `except (OSError,)` | | tests/acceptance/test_automerge.py:466 |
| tests/acceptance/test_automerge.py:467 | A:264 message without the file name | | tests/acceptance/test_automerge.py:467 |
| tests/acceptance/test_automerge.py:469 | M:116 qualify usage line removed | | tests/acceptance/test_automerge.py:472 |
| claim tests/acceptance/test_automerge.py:469 "lists qualify" | M:116 removed | | tests/acceptance/test_automerge.py:472 |
| claim tests/acceptance/test_automerge.py:469 "and open" | M:119 removed | | tests/acceptance/test_automerge.py:473 |
| tests/acceptance/test_automerge.py:471 | M:121 `exit 2` -> `exit 1` | | tests/acceptance/test_automerge.py:471 |
| tests/acceptance/test_automerge.py:472 | M:116 removed | | tests/acceptance/test_automerge.py:472 |
| tests/acceptance/test_automerge.py:473 | M:119 removed | | tests/acceptance/test_automerge.py:473 |

Every break failed. Of 109 breaks run, none survived, and each was reset with a clean `git diff` before the next.

I deleted one assertion before building this table. It was the `assertNotIn` loop in `test_open_items_map_to_stale_body_or_gate_and_none_of_its_lines_reach_stdout`: no break could fail it once the stdout-equality assertion before it had passed. The claim it covered is now checked by that equality assertion (row 254).

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint`, the whole chain, shellcheck present): pass. That includes `test_allow_coverage.py` (19 OK) and `test_load_budget.py` (4 OK), as CLAUDE.md requires for a `commands/` change.
- I could reproduce every stage, and every acceptance spec I added ran.
- `git diff --stat origin/main` touches only the five files above. No tool made changes of its own (`__pycache__` is gitignored).

## Invariant check

- **Merging stays gated:** `automerge.py` makes no `gh pr ready`, `gh pr merge`, or `gh pr create` call. Tests 403/413 enforce this, and `merge.sh run` stays the only merge.
- **Rules agree across agents:**
  - The `stale-body`/`unsaved` mapping now lives once, in `automerge.py`. The Stale PR body bullet points there.
  - The phrases other sections cite all still resolve in the section:
    - **Head pin**, which still names `openPRs.<PR>.headSha` "(Recorded PR head, Batch gate)" and babysit's fill before its first CI wait.
    - **Decline line**, which maps each `<checks>` exit to its class and points at the `automerge.py` header.
    - **Failed merge**, and "repeat rule".
    - "the checks condition", "the `stale-body` condition", "the `stack` condition", and "Its conditions".
  - Those citing sections are: babysit On GREEN, the `babysit-start.sh` exit 0 bullet, Open-PR pass step 3, and `checks-evidence.sh` line 2.
  - babysit On GREEN and Open-PR pass step 3 still describe the manager logging declines through Auto-merge. ENG-256 owns that text, and its statements stay true: decline lines still come from Auto-merge, now from `qualify` exit 3.
- **Plugin paths stay portable:** the new prose calls `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh` only.
- **State upgrades are never skipped:** not touched. No REPO.md field or state format changes; `requireChecks` was an existing field.

## Unverified assumptions added

None beyond the ticket's list. The fakes behind those listed assumptions:
- a stub `gh` that prints `{"body": ...}` JSON for `--json body` and `OPEN <sha>` for the `state,headRefOid` read;
- the real `stale-body.sh` for its exit 3 lines;
- a stub `stale-body.sh` for the other exits;
- literal `qualified at <sha>` lines in `<checks>`.

## Defects fixed in code this ticket adds

None found after the first test run.

## Out-of-scope findings

- `scripts/checks-evidence.sh:47` accepts a head of 7 to 64 hex digits, while `merge.sh run` pins only 7 to 40. A 64-digit (SHA-256 repo) head in a `qualified at` line therefore gives `no-head` from `qualify` (`QUALIFIED` uses `declines.HEX`), not a merge. That is fail-safe, but the two scripts disagree on head length.

## Verdict
verdict: needs_review
tip: c007227dc49ea9dc36132b6137556cb812d594ab

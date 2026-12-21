# ENG-252 implementer report 9

- Ticket: ENG-252 (Feature, risk high). This pass is Rework 1 (review, text-only). Source: `reports/ENG-252-review-8.md`. Bounced tip: c007227.
- Branch: `eng-252-merge-qualify-open-automerge-py`, base `origin/main` (3ddccee).
- Tip: `7f468ac2f074d34024e93ac099d3001b09f6c2e9`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-252-merge-qualify-open-automerge-py`
- New commit: 7f468ac, "docs: Keep the open-PR pass's recorded-head fill in Head pin", on top of c007227.
- Own-commit check: skipped. The checkout holds no `origin/eng-252-merge-qualify-open-automerge-py` ref because the branch was never pushed. `checkout.sh task` printed `reused ... c007227...`, so the tip was unchanged before and after the call.

## Rework 1 checklist

- Done: commands/manage.md:1790. I replaced the three **Head pin** lines with the review's text, verbatim. The ticket's checkbox is ticked.

## Files touched

- `commands/manage.md`: the **Head pin** paragraph, lines 1790-1792. No other file changed in this pass.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_automerge.py'`, through `run.sh`: 20 run, 20 OK. This is the acceptance spec file the ticket adds; I did not edit it in this pass.
- `python3 -m unittest discover -s tests/acceptance -p 'test_merge*.py'`: 53 run, 53 OK. The output also showed ResourceWarnings from `test_merge_message.py`, a file that predates this ticket.
- The lint chain includes `test_allow_coverage.py` (19 OK) and `test_load_budget.py` (4 OK).
- The invariants these tests encode are unchanged from report 7. This pass is prose only.

## Pre-existing tests edited

None.

## Doc claims

The changed text in `commands/manage.md` **Head pin**:

> recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate; filled when absent by babysit before its first CI wait and by the open-PR pass before `qualify`). It stays the pin when a wait passed on a newer head; GitHub then refuses the merge (a failed merge).

This text restores a manager-side rule that stood at the base. The base Head pin read: "open-PR pass with `requireChecks` false: the recorded `openPRs.<PR>.headSha`, filled per Recorded PR head when absent, read before the conditions are judged" (quoted in review-8 item 1). Babysit's fill before its first CI wait is kept from the prior text. The rest is unchanged from report 7.

Auto-merge section size, from `### Auto-merge` up to `### Rebases`: 10,381 bytes at the base, 5,987 at c007227, and 5,999 now. The limit is 6,000.

## Pinned outputs

None (unchanged from report 7).

## Mutation checks

The table was built from `at ece389d2779114cf315c27633d7dc69ac9ce2d33 5d51d671bbc71f4d`. At the final tip, `mutation-items.sh` prints `at 7f468ac2f074d34024e93ac099d3001b09f6c2e9 5d51d671bbc71f4d`. The content hash matches, so no test file has changed since the table was built.

This pass changed only `commands/manage.md`. No production line any break targets moved: `scripts/automerge.py` and `scripts/merge.sh` are byte-identical to c007227. So the table and breaks from report 7 still stand, and I ran no new breaks in this pass.

Those breaks ran in report 7's `mutate-ENG-252` scratch. It needed no provisioning: everything is stdlib-only and `commands.codegen` is empty. `tree-record.sh` on the task checkout gave the same output before and after: an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.

`A` = `scripts/automerge.py`, `M` = `scripts/merge.sh`. In the last column, `a>b` means test line `a` called helper assertion `b`, which failed.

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

Every one of the 109 breaks in that run failed its test, and none survived.

## Codegen, build, lint

- `codegen` and `build` are not set in REPO.md.
- `lint` (`commands.lint`, the whole chain, shellcheck included) passes at 7f468ac.
- `git diff --stat` for this pass shows only `commands/manage.md` (3 lines in, 3 out). No tool made changes of its own.
- I could reproduce every stage. There is no acceptance spec I could not run.

## Invariant check

- **Merging stays gated**: no code changed in this pass.
- **Rules agree across agents**: Head pin again carries the open-PR pass's fill rule that the base stated. The "(Recorded PR head, Batch gate)" cross-reference and babysit's fill before its first CI wait still resolve.
- **Plugin paths stay portable**: no path was added.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

The review finding above: **Head pin** had dropped the open-PR pass's fill of an absent recorded head. It is prose, so no test covers it.

## Out-of-scope findings

- `scripts/checks-evidence.sh:47` accepts a head of 7 to 64 hex digits, but `merge.sh run` and `declines.HEX` accept 7 to 40. Carried over from report 7.

## Verdict
verdict: needs_review
tip: 7f468ac2f074d34024e93ac099d3001b09f6c2e9

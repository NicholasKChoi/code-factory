# ENG-236 implementer report

- Ticket: ENG-236 (Bug, high risk), first pass (no Rework section).
- Branch: `eng-236-refresh-failed-checks`, base `origin/main` at `ace800bb1d585806a5c6e8bb28a1678372d92e09` (holds ENG-234 and ENG-238).
- Tip: `74a0cff815f91787ae3ae66aa8e35b5612e4e422` (3 commits; not pushed).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-236-refresh-failed-checks` (new checkout, so no own-commit check applied).

## Files touched

- `scripts/declines.py`: `FINAL` becomes `HEADED` (risk, gate, stale-body, checks-failed), used by `prints` and `fires`; header updated.
- `scripts/refresh.py` (new): the `merge.sh refresh` decision (row, decline, checkpoint, PR read, record, dedupe, compare, PUT, head wait, atomic checkpoint write).
- `scripts/merge.sh`: `refresh` subcommand (argument checks, then exec of refresh.py), usage line, header contract; the `decline` repeat-rule sentence moves checks-failed to the head-comparing classes.
- `commands/manage.md`: step 0.5 refresh call and exit handling; `next` step 2 class list; Recorded PR head; Repeat rule; Mode `merge` Accepted cost.
- `docs/guide.md`: Fresh-session loop sentence; `PR` row's `merge.sh` entry.
- `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`: `merge.sh` permission text names the base merge.
- `tests/acceptance/test_merge.py`: repeat-rule test moves checks-failed to the head-comparing rows (renamed); new `MergeRefreshTest` (10 tests).
- `tests/acceptance/test_next.py`: MergePickTest rows moved and added; shared-parsing rows; convergence test covers checks-failed.

## Tests run

- `test_merge test_next test_allow test_merge_message` (in the task checkout): 120 tests, OK.
- `test_merge.MergeRefreshTest`: 10 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 158 tests, OK (61 skipped: discord.py absent, a Tooling gaps item).
- `test_load_budget` and `test_allow_coverage` (part of lint): OK.

Invariants encoded:
- A checks-failed decline fires only when it carries a head and the recorded head is a different commit; it logs a same-class line only for a given head that differs from the carried one. Other non-final classes stay head-blind.
- `merge.sh refresh` reads the graph row, the decline, and checkpoint.json before any gh call. It sends at most one update-branch PUT, carrying the read head as `expected_head_sha`. It records the new head atomically and keeps every other key and field. It prints exactly one line, or nothing on a skip. The dedupe matches the exact PR number: `#123` does not block `#12`.
- No `pr merge`, `pr ready`, `pr create`, or `pr close` call is made in any refresh case. This is asserted in the `refresh` helper on every call.

No acceptance spec file was added or edited beyond the existing `tests/acceptance/test_merge.py` and `test_next.py`. Both are acceptance specs (`acceptanceHarness`). They were run per test class, not with `commands.acceptance`. `acceptanceSetup` is empty. Command: `cd tests/acceptance && timeout 500 python3 -W ignore -m unittest test_merge test_next test_allow test_merge_message`. Result: OK, 120 tests.

## Pre-existing tests edited

- `test_merge.py:MergeDeclineHeadTest.test_repeat_rule_compares_heads_for_final_classes_only` is renamed `..._for_final_classes_and_checks_failed_only`. checks-failed moves from the head-blind loop to the head-comparing rows. Allowed by Scope, Tests, third bullet.
- `test_next.py:MergePickTest.test_retryable_and_new_head_declines_pick_merge` gains the row "checks-failed at a new head". `test_declines_that_cannot_change_on_a_retry_keep_the_base_pick` drops the old "checks-failed" (A vs B) row and adds four non-firing rows: same head, same head with the carried head abbreviated, no carried head, no recorded head. Allowed by Scope, Tests, first bullet.
- `test_next.py:MergePickTest.test_shared_parsing_merge_and_next_agree`: checks-failed leaves the no-head loop and joins the final-class rows. Allowed by Scope, Tests, second bullet.
- `test_next.py:MergePickTest.test_convergence_a_final_retry_at_a_new_head_stops_firing` is renamed `test_convergence_a_final_or_checks_failed_retry_at_a_new_head_logs_once_and_stops_firing`. It now loops over risk and checks-failed and also asserts that a second decline at the same head prints nothing. Criterion 4 requires a test over `merge.sh decline` and `next.sh`, and this was the existing test of that flow.
- Rows that ENG-234 added: none carries a checks-failed decline with a head and a different recorded head, so none moved.

## Doc claims

- `scripts/declines.py` header: "classes outside HEADED never print; HEADED classes print when `head` is given and the latest decline carries no head or one that is not the same commit as `head`." Source: `declines.prints` (lines 84-89).
- `declines.py` header: "True when the latest class is in RETRYABLE, or is HEADED with a carried head and a recorded head that is not the same commit. False otherwise, including for no latest decline, an unreadable class, and `no-head`." Source: `declines.fires` (lines 92-98).
- `declines.py` header: "HEADED holds the final classes (`risk`, `gate`, `stale-body`) and `checks-failed`: a new head can change their outcome, so each is retried and logged once per head." Source: `declines.HEADED` (line 40), used by `prints` and `fires`.
- `scripts/merge.sh` header, decline: "For the same class, stack, no-head, checks-pending, and merge-failed never print; risk, gate, stale-body, and checks-failed print only when <head> is given ...". Source: `declines.prints`.
- `merge.sh` header, refresh block: each bullet matches `refresh.py`:
  - graph row: `graph_row` (lines 45-57)
  - decline: `refresh` (lines 168-170)
  - checkpoint: `read_checkpoint` (lines 60-76); it runs before `read_pr` (lines 171-172)
  - PR read: `read_pr` (lines 101-118)
  - record: `refresh` (lines 173-181)
  - dedupe: `failed_here` (lines 121-130)
  - compare: `behind_by` (lines 133-143)
  - PUT and wait: `push` (lines 146-161), env defaults at lines 152-153
  - atomic write: `write_head` (lines 79-96)
  - output: `main` (lines 194-202)
  - "never merges, readies, opens, closes, or force-pushes": the only gh calls are `pr view`, `api compare`, and `api -X PUT .../update-branch`.
- `merge.sh` header, exit 2 additions: the argument checks at `merge.sh` lines 106-118.
- `commands/manage.md` step 0.5: "After those calls return, for each PR the batched read reports open, one call at a time and with the same babysit-in-flight skip, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh" refresh ...` (the tip 0.2 fetched). Its header states which PRs it pushes a base merge into, its dedupe, and the head it records. Exit 0 or 1: log each stdout line ... Exit 2 or any other exit: one `issue:` line quoting its stderr and no other call for that PR this pass. A denied call: as Auto-merge says for `merge.sh`." Source: the merge.sh header and `refresh.py` `main` exits.
- manage.md `next` step 2: "`risk`, `gate`, `stale-body`, or `checks-failed` carrying a head that is not the recorded ...". Source: `declines.fires`.
- manage.md Recorded PR head: "`merge.sh refresh` (`run` step 0.5) writes it itself." Source: `refresh.write_head` calls at lines 178 and 188.
- manage.md Repeat rule: "For `stack`, `no-head`, `checks-pending`, and `merge-failed`, the head is ignored too ... For the final classes ... and for `checks-failed`, a same-class decline compares heads (`merge.sh` header, decline): one at a new head logs a new line ...". Source: `declines.prints`.
- manage.md Accepted cost: "A final-class or `checks-failed` decline converges ... For a genuinely red PR, each base move costs one update-branch push (`merge.sh refresh`, `run` step 0.5), one `checks-evidence.sh` wait, and the new `checks-failed` line at that head ...". Source: `refresh.push`, which sends one PUT per base tip, and `declines.fires`/`prints`.
- `docs/guide.md`: "or a risk, gate, stale-body, or checks-failed decline after a new push ... A standalone PR declined for failed checks whose base has moved since is first brought up to date with the base (`merge.sh refresh`), so it has a new head for CI to run on." Also: "`merge.sh` (which runs `merge-message.sh`, and with `refresh` merges the base into a checks-failed standalone PR's branch through GitHub's update-branch so it gets a new head)". Source: `refresh.graph_row` (milestone none) and `refresh.push`.
- `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`: "merges the base into a checks-failed PR's branch" and "so is the base merge that gives a checks-failed PR a new head". Source: `refresh.push`, which runs under the same `merge.sh` rule.

## Pinned outputs

None. No values are pinned from engine output.

## Bug regression

- Test: `tests/acceptance/test_next.py` `MergePickTest.test_retryable_and_new_head_declines_pick_merge`, row "checks-failed at a new head".
- Base SHA: `ace800bb1d585806a5c6e8bb28a1678372d92e09`, in scratch `regress-ENG-236` with the branch's test_next.py copied in.
- Command: `cd tests/acceptance && timeout 300 python3 -W ignore -m unittest test_next.MergePickTest.test_retryable_and_new_head_declines_pick_merge`.
- Result: FAILED (failures=2) on `[checks-failed at a new head]` for milestone none and M1, at `test_next.py:569` -> `assert_merge` `test_next.py:539`: `Tuples differ: ('continue', 'no') != ('merge', 'no')`. The scratch was removed after the run.

## Mutation checks

Built from: `at 74a0cff815f91787ae3ae66aa8e35b5612e4e422 a881ef5165cb910d`. The final-tip rerun prints the same line, so the hash is unchanged.

How the checks ran:
- Scratch `mutate-ENG-236` (`checkout.sh scratch ... mutate-ENG-236 eng-236-refresh-failed-checks eng-236-refresh-failed-checks`). The task tree was clean and committed, so nothing was copied in.
- No provisioning: the scripts and tests are stdlib-only, and `codegen` is empty.
- Each break was applied by a driver script outside the checkout. It ran one unittest id in the scratch, recorded the failing subtest and traceback lines, then ran `git checkout -- <file>` and `git diff --exit-code`.
- `tree-record.sh` on the task checkout, before the scratch: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing). After removing it: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.

Table notes:
- R = scripts/refresh.py, D = scripts/declines.py, M = scripts/merge.sh, N = scripts/next.py.
- When a failing cell names two lines, the first is the test's call site and the second is the helper assertion that fired.

| item | break | alternative (stated choice) | failing assertion |
|---|---|---|---|
| test_merge.py:265 test | D:40 HEADED without checks-failed (reproduces base) | base head-blind checks-failed | test_merge.py:284 (rows checks-failed x head / x, head B) |
| test_merge.py:265 claim row: "compares heads for final classes" | D:87 `or cls == "risk"` returns False | | test_merge.py:284 (risk rows) |
| test_merge.py:265 claim row: "and checks_failed" | D:87 `or cls == "checks-failed"` | head-blind checks-failed | test_merge.py:284 (checks-failed rows) |
| test_merge.py:265 claim row: "only" | D:87 `and False` (every class compares heads) | all classes head-sensitive | test_merge.py:284 (stack/no-head/checks-pending/merge-failed rows) |
| test_merge.py:371 assertion | R:148 adds `gh pr ready` before the PUT | | test_merge.py:371 |
| test_merge.py:375 assertion | R:198 skip reason to stdout | | test_merge.py:443 -> 375 |
| test_merge.py:376 assertion | R:198 skip prints nothing | | test_merge.py:443 -> 376 |
| test_merge.py:379 assertion | R:201 `return 1` -> `return 0` | | test_merge.py:543 -> 379 |
| test_merge.py:380 assertion | R:200 prints a second line | | test_merge.py:543 -> 380 |
| test_merge.py:381 assertion | R:200 failed line without the base tip | | test_merge.py:543 -> 381 |
| test_merge.py:383 test | R:188 write_head dropped after push | | test_merge.py:392 |
| test_merge.py:383 claim row: "one update_branch put" | R:148 PUT sent twice | | test_merge.py:387 |
| test_merge.py:383 claim row: "behind head" | R:134 compare SHAs swapped | | test_merge.py:391 |
| test_merge.py:383 claim row: "new head is recorded" | R:188 `write_head` -> `pass` | | test_merge.py:392 |
| test_merge.py:385 assertion | R:202 `return 0` -> `return 4` | | test_merge.py:385 |
| test_merge.py:386 assertion | R:191 pushed line names the old head | | test_merge.py:386 |
| test_merge.py:387 assertion | R:149 PUT without `expected_head_sha` | | test_merge.py:387 |
| test_merge.py:391 assertion | R:134 compare `head...base_tip` | | test_merge.py:391 |
| test_merge.py:392 assertion | R:86 dumps only `{"openPRs": {pr: {headSha}}}` (drops keys) | | test_merge.py:392 |
| test_merge.py:397 assertion | D:97 fires uses `HEADED - {"checks-failed"}` | | test_merge.py:397 |
| test_merge.py:398 assertion | N:298 why names `#pr` without class | | test_merge.py:398 |
| test_merge.py:400 test | R:167 `read_pr` before `graph_row` | | test_merge.py:424 (all 9 rows) |
| test_merge.py:400 claim row: "checks row" | R:54 milestone check -> `if False` | | test_merge.py:423 -> 375 [milestone row] |
| test_merge.py:400 claim row: "and decline" | R:169 also accepts checks-pending | | test_merge.py:423 -> 375 [checks-pending] |
| test_merge.py:400 claim row: "before any gh call" | R:167 `read_pr` before `graph_row` | | test_merge.py:424 |
| test_merge.py:416 row "no row" | R:50 `pr in cells[1]` | substring, not whole pr | test_merge.py:423 -> 375 [no row] |
| test_merge.py:416 row "two rows" | R:51 `if not rows` (first of many) | | test_merge.py:423 -> 375 [two rows] |
| test_merge.py:416 row "milestone row" | R:54 -> `if False` | | test_merge.py:423 -> 375 [milestone row] |
| test_merge.py:416 row "tested row" | R:56 -> `if False` | | test_merge.py:423 -> 375 [tested row] |
| test_merge.py:416 row "no decline" | R:168 absent decline taken as checks-failed at PIN | | test_merge.py:423 -> 375 [no decline] |
| test_merge.py:416 row "resolved" | D:62 resolved line ignored | | test_merge.py:423 -> 375 [resolved] |
| test_merge.py:416 row "checks-pending" | R:169 accepts checks-pending | | test_merge.py:423 -> 375 [checks-pending] |
| test_merge.py:416 row "other class after checks-failed" | R:169 accepts risk | | test_merge.py:423 -> 375 [other class after checks-failed] |
| test_merge.py:416 row "checks-failed carrying no head" | R:169 drops the head test; R:173 treats no head as moved | | test_merge.py:423 -> 375 [checks-failed carrying no head] |
| test_merge.py:423 assertion | R:54 -> `if False` | | test_merge.py:423 -> 375 |
| test_merge.py:424 assertion | R:167 `read_pr` before `graph_row` | | test_merge.py:424 |
| test_merge.py:425 assertion | R:167 writes checkpoint before `graph_row` | | test_merge.py:425 [no row] |
| test_merge.py:431 assertion | R:56 status set `("in_review",)` | | test_merge.py:431 |
| test_merge.py:433 test | R:114 -> `if False` | | test_merge.py:443 -> 375 [closed] |
| test_merge.py:433 claim row: "closed pr" | R:114 -> `if False` | | test_merge.py:443 -> 375 [closed] |
| test_merge.py:433 claim row: "another base" | R:116 -> `if False` | | test_merge.py:443 -> 375 [another base] |
| test_merge.py:433 claim row: "head not behind" | R:184 `== 0` -> `< 0` | | test_merge.py:443 -> 375 [not behind] |
| test_merge.py:440 row "closed" | R:114 -> `if False` | | test_merge.py:443 -> 375 [closed] |
| test_merge.py:440 row "another base" | R:116 -> `if False` | | test_merge.py:443 -> 375 [another base] |
| test_merge.py:440 row "not behind" | R:184 `< 0` | | test_merge.py:443 -> 375 [not behind] |
| test_merge.py:443 assertion | R:198 skip reason to stdout | | test_merge.py:443 -> 375 |
| test_merge.py:444 assertion | R:115 sends a PUT, then skips | | test_merge.py:444 [closed] |
| test_merge.py:445 assertion | R:185 writes checkpoint, then skips | | test_merge.py:445 [not behind] |
| test_merge.py:447 test | R:182 dedupe -> `if False` | | test_merge.py:470 (4 blocking rows) |
| test_merge.py:447 claim row: "blocks" | R:182 -> `if False` | | test_merge.py:470 [failed at the tip] |
| test_merge.py:447 claim row: "only that tip" | R:130 tip comparison dropped | any failed line blocks | test_merge.py:470 [failed at another tip] |
| test_merge.py:463 row "failed at the tip" | R:182 -> `if False` | | test_merge.py:470 |
| test_merge.py:463 row "failed at the tip, called abbreviated" | R:130 `latest[1] == base_tip` | exact text, not same commit | test_merge.py:470 |
| test_merge.py:463 row "failed at the abbreviated tip" | R:130 `latest[1] == base_tip` | exact text, not same commit | test_merge.py:470 |
| test_merge.py:463 row "failed at another tip" | R:130 tip comparison dropped | | test_merge.py:470 |
| test_merge.py:463 row "pushed after the failure" | R:129 keeps the latest failed line, not the latest line | latest failed line | test_merge.py:470 |
| test_merge.py:463 row "recorded after the failure" | R:129 keeps the latest failed line | latest failed line | test_merge.py:470 |
| test_merge.py:463 row "another PR's failure" | R:123 `#%s\S*` (prefix match) | `#12` prefix of `#123` | test_merge.py:470 |
| test_merge.py:463 row "failure after a pushed line" | R:128 first refresh line wins | first line, not latest | test_merge.py:470 |
| test_merge.py:470 assertion | R:182 -> `if False` | | test_merge.py:470 |
| test_merge.py:472 assertion | R:183 `Skip` -> `Failed` | | test_merge.py:472 -> 375 |
| test_merge.py:474 test | R:150 PUT exit ignored | | test_merge.py:490 -> 379 [put rejected] |
| test_merge.py:474 claim row: "rejected push" | R:150 -> `if False` | | test_merge.py:490 -> 379 [put rejected] |
| test_merge.py:474 claim row: "unseen push" | R:160 returns the old head after the bound | | test_merge.py:490 -> 379 [head never moves] |
| test_merge.py:474 claim row: "failed reads" | R:106 view failure -> Skip | | test_merge.py:490 -> 379 [view fails] |
| test_merge.py:474 claim row: "print failed" | R:201 -> `return 0` | | test_merge.py:543 -> 379 (shared helper) |
| test_merge.py:486 row "put rejected" | R:150 -> `if False` | | test_merge.py:490 -> 379 |
| test_merge.py:486 row "head never moves" | R:160 returns the old head | | test_merge.py:490 -> 379 |
| test_merge.py:486 row "head read prints an abbreviation of the old head" | R:158 `new != head` | exact text, not same commit | test_merge.py:490 -> 379 |
| test_merge.py:486 row "view fails" | R:106 -> Skip | | test_merge.py:490 -> 379 |
| test_merge.py:486 row "view prints no head" | R:113 -> Skip | | test_merge.py:490 -> 379 |
| test_merge.py:486 row "compare fails" | R:136 -> Skip | | test_merge.py:490 -> 379 |
| test_merge.py:486 row "compare has no behind_by" | R:138 `.get("behind_by", 1)` | | test_merge.py:490 -> 379 |
| test_merge.py:490 assertion | R:150 -> `if False` | | test_merge.py:490 -> 379 |
| test_merge.py:491 assertion | R:150 retries the PUT once | | test_merge.py:491 [put rejected] |
| test_merge.py:492 assertion | R:186 writes checkpoint before push | | test_merge.py:492 [put rejected] |
| test_merge.py:494 test | R:178 record write -> `pass` | | test_merge.py:499 |
| test_merge.py:494 claim row: "recorded" | R:178 -> `pass` | | test_merge.py:499 |
| test_merge.py:494 claim row: "without a put" | R:181 sends a PUT before returning recorded | | test_merge.py:500 |
| test_merge.py:497 assertion | R:181 recorded line names the carried head | | test_merge.py:497 |
| test_merge.py:499 assertion | R:178 -> `pass` | | test_merge.py:499 |
| test_merge.py:500 assertion | R:181 compare read before returning | | test_merge.py:500 |
| test_merge.py:502 row recorded=full | R:175 -> `if False` | | test_merge.py:505 -> 375 (recorded=c*40) |
| test_merge.py:502 row recorded=abbreviated | R:175 `recorded == head` | exact text, not same commit | test_merge.py:505 -> 375 (recorded=ccccccc) |
| test_merge.py:505 assertion | R:175 -> `if False` | | test_merge.py:505 -> 375 |
| test_merge.py:506 assertion | R:176 writes, then skips | | test_merge.py:506 |
| test_merge.py:508 test | R:81 `.get(pr, {})` (entry not created) | | test_merge.py:525 [no entry] |
| test_merge.py:508 claim row: "absent checkpoint" | R:65 missing file -> Failed | | test_merge.py:524 [no file] |
| test_merge.py:508 claim row: "openprs" | R:81 `checkpoint.get("openPRs", {})` | | test_merge.py:525 [no openPRs] |
| test_merge.py:508 claim row: "or entry" | R:81 `.get(pr, {})` | | test_merge.py:525 [no entry] |
| test_merge.py:518 row "no file" | R:65 -> Failed | | test_merge.py:524 |
| test_merge.py:518 row "no openPRs" | R:81 `checkpoint.get("openPRs", {})` | | test_merge.py:525 |
| test_merge.py:518 row "no entry" | R:81 `.get(pr, {})` | | test_merge.py:525 |
| test_merge.py:524 assertion | R:191 pushed line names the old head | | test_merge.py:524 |
| test_merge.py:525 assertion | R:81 `.get(pr, {})` | | test_merge.py:525 |
| test_merge.py:527 test | R:190 write error swallowed | | test_merge.py:532 -> 379 |
| test_merge.py:527 claim row: "prints failed" | R:190 -> `pass` | | test_merge.py:532 -> 379 |
| test_merge.py:527 claim row: "naming the head" | R:190 message without the head | | test_merge.py:532 -> 381 |
| test_merge.py:532 assertion | R:190 -> `pass` | | test_merge.py:532 -> 379 |
| test_merge.py:533 assertion | R:190 re-pushes before failing | | test_merge.py:533 |
| test_merge.py:534 assertion | R:190 writes `{}` in place before failing | | test_merge.py:534 |
| test_merge.py:536 test | R:171 checkpoint read after `read_pr` | | test_merge.py:544 (4 rows) |
| test_merge.py:536 claim row: "fails" | R:70 non-object -> `{}` | | test_merge.py:543 -> 379 [a list] |
| test_merge.py:536 claim row: "before any gh call" | R:171 read after `read_pr` | | test_merge.py:544 |
| test_merge.py:539 row "not JSON" | R:67 ValueError -> `{}` | | test_merge.py:543 -> 379 |
| test_merge.py:539 row "a list" | R:70 -> `return {}` | | test_merge.py:543 -> 379 |
| test_merge.py:539 row "openPRs a list" | R:73 replaces openPRs with `{}` | | test_merge.py:543 -> 379 |
| test_merge.py:539 row "entry a string" | R:75 replaces the entry with `{}` | | test_merge.py:543 -> 379 |
| test_merge.py:543 assertion | R:70 -> `return {}` | | test_merge.py:543 -> 379 |
| test_merge.py:544 assertion | R:171 read after `read_pr` | | test_merge.py:544 |
| test_merge.py:545 assertion | R:70 rewrites the file, then fails | | test_merge.py:545 [a list] |
| test_merge.py:547 test | M:93 `gh auth status` before validation | | test_merge.py:569 (all 12 rows) |
| test_merge.py:547 claim row: "exit 2" | M:117 pr regex allows letters | | test_merge.py:567 [pr not a number] |
| test_merge.py:547 claim row: "no gh call" | M:93 gh call first | | test_merge.py:569 |
| test_merge.py:547 claim row: "no file written" | M:93 truncates checkpoint.json first | | test_merge.py:570 |
| test_merge.py:565 row "too few" | M:106 `refresh:5 \| refresh:6` | | test_merge.py:567 |
| test_merge.py:565 row "too many" | M:106 `refresh:6 \| refresh:7` | | test_merge.py:567 |
| test_merge.py:565 row "pr not a number" | M:117 `[0-9a-z]*` | | test_merge.py:567 |
| test_merge.py:565 row "no project dir" | M:118 check -> `true` | | test_merge.py:567 |
| test_merge.py:565 row "empty base branch" | M:109 check -> `true` | | test_merge.py:567 |
| test_merge.py:565 row "tip too short" | M:110 `{6,40}` | | test_merge.py:567 |
| test_merge.py:565 row "tip too long" | M:110 `{7,41}` | | test_merge.py:567 |
| test_merge.py:565 row "tip upper-case" | M:110 `[0-9a-fA-F]` | | test_merge.py:567 |
| test_merge.py:565 row "tip not hex" | M:110 `^.+$` | | test_merge.py:567 |
| test_merge.py:565 row "repo without a host" | M:108 `^[^[:space:]]+$` | | test_merge.py:567 |
| test_merge.py:565 row "reads not a number" | M:111 `^[0-9]+$` | | test_merge.py:567 |
| test_merge.py:565 row "interval not a number" | M:113 `^-?[0-9]+...` | | test_merge.py:567 |
| test_merge.py:567 assertion | M:117 `[0-9a-z]*` | | test_merge.py:567 |
| test_merge.py:568 assertion | M:87 first usage line without `usage:` | | test_merge.py:568 |
| test_merge.py:569 assertion | M:93 `gh auth status` first | | test_merge.py:569 |
| test_merge.py:570 assertion | M:93 truncates checkpoint.json first | | test_merge.py:570 |
| test_next.py:761 test | D:97 fires ignores the head comparison | | test_next.py:775 (both rows) |
| test_next.py:761 claim row: "final or checks_failed" | D:87 prints uses `HEADED - {"checks-failed"}` | | test_next.py:772 [checks-failed] |
| test_next.py:761 claim row: "logs once" | D:89 `return bool(head)` | | test_next.py:777 (both rows) |
| test_next.py:761 claim row: "stops firing" | D:97 fires ignores the head comparison | | test_next.py:775 (both rows) |
| test_next.py:763 row risk | D:87 `HEADED - {"risk"}` | | test_next.py:772 [risk] |
| test_next.py:763 row checks-failed | D:87 `HEADED - {"checks-failed"}` | | test_next.py:772 [checks-failed] |
| test_next.py:772 assertion | D:87 `HEADED - {"checks-failed"}` | | test_next.py:772 |
| test_next.py:777 assertion | D:89 `return bool(head)` | | test_next.py:777 |
| test_next.py:562 row "checks-failed at a new head" (table row, not printed by the script) | D:40 HEADED without checks-failed (base) | base head-blind | test_next.py:569 -> 539 |
| test_next.py:591 row "checks-failed at the same head" | D:97 fires ignores the head comparison | | test_next.py:611 |
| test_next.py:593 row "checks-failed at the same head, carried abbreviated" | D:98 `last.head != recorded` | exact text, not same commit | test_next.py:611 |
| test_next.py:595 row "checks-failed with no carried head" | D:97 no carried head counts as different | | test_next.py:611 |
| test_next.py:596 row "checks-failed with no recorded head" | D:97 no recorded head counts as different | | test_next.py:611 |
| test_next.py shared-parsing row "checks-failed carrying a head" | D:40 HEADED without checks-failed (base) | | test_next.py:804 |
| test_next.py shared-parsing row "checks-failed carrying none" | D:89 `last.head is not None and ...` | | test_next.py:804 |

## Codegen, build, lint

- codegen: empty, so not run.
- build: empty, so not run.
- lint (`commands.lint`, through run.sh): exit 0. This covers bash -n, py_compile, shellcheck (`/usr/bin/shellcheck` present; it ran, not skipped), test_allow_coverage, test_load_budget, and migration-check.
- `commands/manage.md`: 175956 bytes at the tip. `MANAGE_LIMIT` = 180000, unchanged; `test_load_budget.py` has no diff against the base. test_load_budget passes.
- No acceptance spec was left unrun.

## Invariant check

- Merging stays gated: `refresh` never calls `pr merge`, `pr ready`, `pr create`, or `pr close` (asserted on every refresh test call). Its one write to a PR is GitHub's update-branch, which the ticket scopes. Upheld.
- Rules agree across agents: every site the ticket lists was updated. A grep over `agents/ commands/ pipelines/ references/ docs/ README.md` finds no remaining "checks-failed never fires" or "head-blind" statement. Upheld.
- Plugin paths stay portable: manage.md calls `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`. Upheld.
- State upgrades: no REPO.md field, state format, or layout change. `openPRs.<PR>.headSha` already exists, so no migration is needed.

## Unverified assumptions added

None. The script relies only on the behaviors the ticket already lists. `gh api --hostname <host>` follows `scripts/pr.sh`.

## Defects fixed in code this ticket adds

- A selection test row ("other class after checks-failed") had a risk line without a head, so the head check, not the class check, skipped it. The row now carries a head (`test_merge.py:411`).

## Out-of-scope findings

None.

## Notes for the manager

- Design choice: a `graph.sh list` failure is reported as `failed` (exit 1), matching `rebase.sh`. The ticket only specifies a skip for a row that is missing, duplicated, or not selected.
- The `failed` dedupe line also blocks refresh at that tip after a transient gh view or compare failure. This is the behavior Scope specifies.

## Verdict
verdict: needs_review
tip: 74a0cff815f91787ae3ae66aa8e35b5612e4e422

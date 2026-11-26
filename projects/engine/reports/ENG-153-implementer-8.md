# ENG-153 implementer (8): Rework 1 (review)

- Ticket: ENG-153 (`tickets/ENG-153-run-pass-py-batch-gate-new-batches.md`), Rework 1 Required fixes, all three ticked.
- Branch: `eng-153-run-pass-batch-gate`, tip `56457bb0ef441d827231bbb01aa1c93a7003d7bd`. It is stacked on the local `eng-152-run-pass-fast-path` (8c13289), which is not on `origin/main`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-153-run-pass-batch-gate`. `checkout.sh task ... origin/main` printed `reused ... d017bd0`. There was no `origin/<branch>` ref, so the own-commit check was skipped, and the tip did not change.
- Status: **needs_review**

## What this pass did

- **Interrupted pass, commit `d017bd0`** (kept as is). It adds the `in_review dependency` row to `test_not_fast_path`: ENG-4 `in_review` with `pr=12` and `openPRs {"12": {"headSha": "abc"}}`, and ENG-5 `tested` depending on ENG-4. The row expects exactly `["h1 ENG-5 state - - - Batch gate not fast path: dependency ENG-4 not integrated"]` and no calls. Every row now asserts the full handoff line. The `tested dependency` row is kept and asserts `2 tested rows`.
- **Interrupted pass, uncommitted edit** (kept and committed as `56457bb`):
  - A `case()` subtest context retires its rows in `finally`, so one failed row cannot leak into the next. It replaces the trailing `retire()` calls.
  - `retire` also removes the plugin copy.
  - `push_run` pushes by URL, so the task checkout's `origin/<branch>` moves only when the driver fetches it. Without this, `test_opened`'s origin assertion could not fail.
  - The no-tech-lead and no-calls assertions move ahead of the exit-code checks, so a break fails on its own check.
  - The full why is now asserted in `test_suite_fail_cap_and_threshold`, `test_suite_fail_no_rework`, `test_pr_view_mismatch`, and `test_checkout_after_open_fails`.
  - `test_suite_fail_rework` now starts from a prior Rework, so the `passed tips: none` choice is tested against carried tips.
  - Dropped assertions:
    - `test_opened`'s `handoff == []`. Its exit 0 already implies an empty handoff.
    - `test_graph_set_fails_after_entry`'s duplicate status check.
- **Mutation checks** for every item review-7 finding 1 lists (table below). Every break failed. No test needed rewriting.

## Files touched (whole branch vs eng-152)

- `scripts/run-pass.py`: stage 4 Batch gate (from 854037d; unchanged this pass).
- `tests/acceptance/test_run_pass.py`: `BatchGateTest` cases and `test_approve_then_pass` (this pass: d017bd0 and 56457bb).
- `CHANGELOG.md`: one Unreleased entry (unchanged). I reread it against the whole branch diff and it is still accurate.
- Ticket (state dir): Rework 1 boxes ticked.

## Tests run (task checkout)

- `python3 -m unittest discover -s tests/acceptance -p test_run_pass.py`: 92 tests, OK, about 92 s. This is the single-file form of `commands.acceptance`, and `commands.acceptanceSetup` is empty.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK (36 skipped, discord.py not installed; a known Tooling gap).
- `commands.lint`: exit 0, no output (bash -n, py_compile, and shellcheck all ran).
- `commands.build` and `commands.codegen`: not set.
- I did not run the whole acceptance suite, which is acceptance-test's to run.

Invariants the tests encode:
- Only a one-row, no-PR, deps-integrated, `simplify: none` batch launches anything.
- The suite routes its result.
- The tech-lead is never rerun.
- The PR is verified before recording, and recording runs in the order entry, then row, then checkout.
- The CI wait is bounded and kills the process group.
- No `gh pr ready` or `gh pr merge` is called.

## Pre-existing tests edited

- `test_run_pass.py:ReviewStageTest.test_approve_then_pass`: the `tested, awaiting Batch gate` assertion is replaced by the stage-4 outcome (suite BLOCKER return line). Ticket Scope 9 allows this.
- The rest of `BatchGateTest` is new on this branch, not pre-existing.

## Doc claims

None added this pass. The docstrings in 56457bb were checked against the code:
- `push_run`: "Pushes by URL, so the task checkout's origin/<branch> moves only when the driver fetches it". `git push <url>` updates no remote-tracking ref. The break `opened.origin` (no fetch) shows the ref is empty without the driver's `checkout.sh task`.
- `case`: "A subtest whose rows are retired even when it fails, so the next row starts clean". `retire` runs in `finally`.
- `retire`: "...handoff, checkpoint, gh stub, and plugin copy reset". The function removes `plugin/`, the handoff file, rewrites the checkpoint, and resets `gh_cfg`.

## Mutation checks

Where the checks ran:
- Scratch: `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-153 eng-153-run-pass-batch-gate eng-153-run-pass-batch-gate`, created at d017bd0.
- The task checkout's modified `tests/acceptance/test_run_pass.py` was copied in and committed in the scratch (4a12fda).
- Provisioning: none needed. The repo is stdlib Python, and `codegen` and `acceptanceSetup` are empty.

`tree-record.sh` on the task checkout, before and after (identical):
```
 M tests/acceptance/test_run_pass.py
hash 8b794bae0d891ea169503764496fa6ab8394a02e
```

How the breaks ran:
- A driver script in the scratch applied each break as exact-string substitutions in `scripts/run-pass.py`.
- It ran `python3 -m unittest test_run_pass.<Class>.<test>` alone from `tests/acceptance`.
- It recorded each failing subtest and the test-file line of the failing assertion.
- It then reset with `git checkout -- scripts/run-pass.py` and `git diff --exit-code`. All 146 resets were clean. Breaks never stacked.
- The scratch was removed afterwards (`removed .../worktrees/mutate-ENG-153`).

Line numbers:
- `file:line` is the line in `scripts/run-pass.py` at d017bd0/56457bb (the code is unchanged since 854037d).
- "Failures" uses `[subtest]L<n>` for the test-file line of the assertion that failed, where `-` means no subtest. Test-file lines are at 56457bb. L1103 and L1104 are the two assertions inside `assert_tested_no_pr`.
- Every break failed on an AssertionError at the named assertion. None failed on a setup error, a timeout, or a crash in the test.

Rejected alternatives used where a test name or criterion states a choice:
- tech-lead on the frontmatter model (`models.tl-frontmatter`);
- batch-risk's model ignored for low risk (`models.tl-table-not-low`);
- an `in_review` dependency treated as acceptable, i.e. stacked (`nfp.deps-in-review-ok`);
- `simplify: run` accepted (`nfp.simplify`);
- prior passed tips carried (`rw.passed-none`);
- environment mismatch blocking the tech-lead (`blk.mismatch-blocks`);
- tech-lead rerun (`nrr.rerun`);
- an `update` line recorded (`odd.update-recorded`);
- any task's `new` line recorded (`odd.any-task`);
- a matching `new` line not recorded when another line is present (`odd.rest-blocks-record`);
- the row set before the `openPRs` entry (`order.row-before-entry`, `gs.entry-kept`);
- checkout before the row (`order.checkout-before-row`);
- recording before verifying (`view.entry-first`, `view.row-first`);
- a non-atomic write (`cpw.non-atomic`);
- the row reverted on a checkout failure (`co.row-reverted`);
- `babysit` inverted (`am.babysit-inverted`);
- auto-merge gated on CI (`am.gated-on-ci`);
- killing only the leader process (`to.leader-only`);
- using the process exit code instead of 124 (`to.word`);
- the tech-lead also planned in the dry run (`dry.plan-tl`);
- the base behavior for `test_approve_then_pass` (`atp.base`, which restores the `tested, awaiting Batch gate` line).

The required check of `test_not_fast_path` `in_review dependency` with the `for d in r["deps"]` loop deleted is `nfp.deps-loop`. It failed at L1214 (suite was called for ENG-5).

| Break | file:line | Change | Test | Failures | Assertion |
|---|---|---|---|---|---|
| opened.rc | scripts/run-pass.py:1227 | `if self.cfg["maxMergeRisk"]:` -> `if True:` (auto-merge line always) | test_opened | -L1131 | L1131 `self.assertEqual(p.returncode, 0, ...)` |
| opened.row | scripts/run-pass.py:1266 | `status="in_review", pr=n, branchTip=sha)` -> `status="in_review", branchTip=sha)` | test_opened | -L1133 | L1133 `(row["status"], row["pr"], row["branchTip"])` |
| opened.layout | scripts/run-pass.py:1291 | `indent=2` -> `indent=4` | test_opened | -L1135 | L1135 `self.cp_text() == json.dumps(before, indent=2)` |
| opened.origin | scripts/run-pass.py:1270 | `checkout.sh task` call -> a fake result printing `reused - <sha>` (no fetch) | test_opened | -L1137 | L1137 `for-each-ref refs/remotes/origin/eng-7-add-widget` |
| opened.headline | scripts/run-pass.py:1269 | `self.moves[rid] = (f"in_review #{n}", None)` deleted | test_opened | -L1139 | L1139 headline `ENG-7 in_review #301` |
| opened.prompt-batch | scripts/run-pass.py:1547 | suite `Batch: {x['batch']}` -> `Batch: {row['id']}` | test_opened | -L1142 (text `Batch: ENG-7-ENG-7`) | L1142 `assertIn(text, suite["prompt"])` |
| opened.prompt-sha | scripts/run-pass.py:1549 | `Top-of-stack SHA: {row['branchTip']}` -> `{row['id']}` | test_opened | -L1142 (text `Top-of-stack SHA: <tip>`) | L1142 |
| opened.prompt-branch | scripts/run-pass.py:1550 | `Top branch: {row['branch']}` -> `{row['id']}` | test_opened | -L1142 (text `Top branch: eng-7-add-widget`) | L1142 |
| opened.suite-report | scripts/run-pass.py:1173 | suite launch `report_id` dropped | test_opened | -L1143 | L1143 suite report `batch-ENG-7-ENG-7-suite-1.md` |
| opened.tl-report | scripts/run-pass.py:1192 | tech-lead launch `report_id` dropped | test_opened | -L1145 | L1145 tech-lead report regex |
| opened.tl-base | scripts/run-pass.py:1193 | base `origin/<baseBranch>` -> `<baseBranch>` | test_opened | -L1146 | L1146 tech-lead prompt task line |
| opened.green | scripts/run-pass.py:1322 | `self.log(f"ci {n}: green")` -> `pass` | test_opened | -L1147 | L1147 `ci 301: green` in err |
| opened.checks-once | scripts/run-pass.py:1226 | `self.ci_wait(rid, n)` called twice | test_opened | -L1148 | L1148 one `pr checks 301` call |
| opened.clean | scripts/run-pass.py:1369 | commit drops `checkpoint.json` from its paths | test_opened | -L1149 | L1149 `state_clean()` |
| opened.teardown-ready | scripts/run-pass.py:1261 | `gh pr ready <n>` added before recording | test_opened | -L1034(tearDown) | L1034 `assertNotIn("pr ready", text)` |
| order.rc | scripts/run-pass.py:1227 | auto-merge line always | test_record_order | -L1157 | L1157 returncode 0 |
| order.one-set | scripts/run-pass.py:1266 | `status="in_review"` dropped from the set | test_record_order | -L1159 | L1159 `len(sets) == 1` |
| order.row-before-entry | scripts/run-pass.py:1261 | set_row block swapped before add_open_pr block | test_record_order | -L1160 | L1160 `sets[0].endswith("openPRs=1")` |
| order.checkout-before-row | scripts/run-pass.py:1265 | `checkout.sh task` moved before set_row | test_record_order | -L1161 | L1161 `co-task == ["graph-done=1"]` |
| noprs.rc | scripts/run-pass.py:1288 | absent `openPRs` not created (`if False: pass`) | test_no_open_prs_key | -L1169 | L1169 returncode 0 |
| noprs.entry | scripts/run-pass.py:1288 | `prs = cp["openPRs"] = {}` -> `prs = {}` (detached) | test_no_open_prs_key | -L1170 | L1170 `open_prs() == {"301": ...}` |
| models.tl-frontmatter | scripts/run-pass.py:1190 | tech-lead `table=r["tl_model"]` dropped (frontmatter opus) | test_models | (ENG-1 standard)L1186 (ENG-2 low)L1186 | L1186 tech-lead model |
| models.tl-table-not-low | scripts/run-pass.py:286 | `if table:` -> `if table and tier != "low":` | test_models | (ENG-2 low)L1186 | L1186 |
| models.suite-not-frontmatter | scripts/run-pass.py:1170 | suite model -> constant `"sonnet", False` | test_models | (ENG-1)L1185 (ENG-2)L1185 | L1185 suite model |
| models.suite-override-ignored | scripts/run-pass.py:1170 | suite `choose_model(..., None)` | test_models | (ENG-3 override)L1185 (ENG-4 override)L1185 | L1185 |
| models.tl-override-ignored | scripts/run-pass.py:1190 | tech-lead `choose_model(..., None, table=...)` | test_models | (ENG-3)L1186 (ENG-4)L1186 | L1186 |
| nfp.count | scripts/run-pass.py:1139 | `len(tested) > 1` -> `> 2` | test_not_fast_path | [two rows]L1214 [tested dependency]L1214 | L1214 no calls for the row ids |
| nfp.count-why | scripts/run-pass.py:1140 | `"{n} tested rows"` -> `"{n} rows tested"` | test_not_fast_path | [two rows]L1215 [tested dependency]L1215 | L1215 `handoff() == expected` |
| nfp.pr | scripts/run-pass.py:1143 | `if r["pr"]:` -> `if False:` | test_not_fast_path | [pr value]L1214 | L1214 |
| nfp.pr-why | scripts/run-pass.py:1144 | `has PR #{pr}` -> `has PR {pr}` | test_not_fast_path | [pr value]L1215 | L1215 |
| nfp.deps-loop | scripts/run-pass.py:1145 | `for d in r["deps"]` loop deleted | test_not_fast_path | [in_review dependency]L1214 | L1214 |
| nfp.deps-in-review-ok | scripts/run-pass.py:1146 | `!= "integrated"` -> `not in ("integrated", "in_review")` | test_not_fast_path | [in_review dependency]L1214 | L1214 |
| nfp.deps-why | scripts/run-pass.py:1147 | `not integrated` -> `is open` | test_not_fast_path | [in_review dependency]L1215 | L1215 |
| nfp.simplify | scripts/run-pass.py:1152 | `!= "none"` -> `not in ("none", "run")` | test_not_fast_path | [high row]L1214 | L1214 |
| nfp.simplify-why | scripts/run-pass.py:1153 | `simplify: {x}` -> `simplify {x}` | test_not_fast_path | [high row]L1215 | L1215 |
| nfp.status | scripts/run-pass.py:1165 | non-fast-path also sets the row `needs_spec` | test_not_fast_path | all 5 rows L1217 | L1217 row status unchanged |
| brf.calls | scripts/run-pass.py:1150 | batch-risk non-zero exit -> treated as `simplify: none`, `tech-lead: sonnet` | test_batch_risk_fails | -L1223 | L1223 `calls() == []` |
| brf.why | scripts/run-pass.py:1150 | `batch-risk.sh exit {rc}` -> `batch-risk.sh failed {rc}` | test_batch_risk_fails | -L1224 | L1224 handoff line |
| rw.no-tl | scripts/run-pass.py:1186 | `if v.word == "PASS"` -> `in ("PASS", "FAIL")` | test_suite_fail_rework | [impl-defect]L1238 [stale-test]L1238 | L1238 no tech-lead calls |
| rw.gate | scripts/run-pass.py:1202 | bounce gate `"suite"` -> `"review"` | test_suite_fail_rework | both rows L1240 | L1240 `## Rework 2 - ... (suite)` |
| rw.passed-none | scripts/run-pass.py:1202 | `passed_none=True` -> `False` (carry prior tips) | test_suite_fail_rework | both rows L1241 | L1241 `passed tips: none; bounced tip: <tip>` |
| rw.fix-text | scripts/run-pass.py:1119 | Rework section written without its fix lines | test_suite_fail_rework | both rows L1242 | L1242 `- [ ] t.py:1 - fix the test` |
| rw.criteria | scripts/run-pass.py:1108 | `edits = [...]` -> `edits = []` | test_suite_fail_rework | both rows L1243 | L1243 `- [ ] new (rework 2)` |
| rw.rc | scripts/run-pass.py:1203 | a `return` line added after the bounce | test_suite_fail_rework | both rows L1244 | L1244 returncode 0 |
| rw.count | scripts/run-pass.py:1128 | `str(count + 1)` -> `str(count)` | test_suite_fail_rework | both rows L1246 | L1246 `("rework", "2")` |
| rw.headline | scripts/run-pass.py:1129 | `set_row(rid, gate=gate, ...)` -> no gate | test_suite_fail_rework | both rows L1247 | L1247 headline `(suite)` |
| rw.stale-test-row | scripts/run-pass.py:1201 | `("stale-test", "impl-defect")` -> `("impl-defect",)` | test_suite_fail_rework | [stale-test]L1240 | L1240 |
| rw.impl-defect-row | scripts/run-pass.py:1201 | -> `("stale-test",)` | test_suite_fail_rework | [impl-defect]L1240 | L1240 |
| cap.no-tl | scripts/run-pass.py:1186 | `== "PASS"` -> `in ("PASS", "FAIL")` | test_suite_fail_cap_and_threshold | [ENG-1]L1257 [ENG-2]L1257 | L1257 no tech-lead |
| cap.cap-check | scripts/run-pass.py:1092 | reworkCap check -> `if False:` | test_suite_fail_cap_and_threshold | [ENG-1]L1259 | L1259 `len(lines) == 1` |
| cap.threshold-check | scripts/run-pass.py:1096 | respecThreshold check -> `if False:` | test_suite_fail_cap_and_threshold | [ENG-2]L1259 | L1259 |
| cap.why | scripts/run-pass.py:1093 (+1097) | `reworkCap N` / `respecThreshold N` -> `cap N` / `threshold N` | test_suite_fail_cap_and_threshold | [ENG-1]L1260 [ENG-2]L1260 | L1260 full why regex |
| cap.rework-written | scripts/run-pass.py:1093 (+1097) | a `## Rework 9` written before each refusal line | test_suite_fail_cap_and_threshold | [ENG-1]L1261 [ENG-2]L1261 | L1261 no `## Rework` |
| cap.status | scripts/run-pass.py:1093 (+1097) | refusal also sets the row `needs_spec` | test_suite_fail_cap_and_threshold | [ENG-1]L1262 [ENG-2]L1262 | L1262 status `tested` |
| sg.rc | scripts/run-pass.py:1206 | spec-gap `return` line removed | test_suite_fail_spec_gap | -L1268 | L1268 returncode 10 |
| sg.status | scripts/run-pass.py:1205 | spec-gap `needs_spec` set removed | test_suite_fail_spec_gap | -L1269 | L1269 status `needs_spec` |
| sg.why | scripts/run-pass.py:1206 | why -> `fail: spec-gap` | test_suite_fail_spec_gap | -L1270 | L1270 handoff line |
| sg.prescan | scripts/run-pass.py:618 | prescan handoff-file stop removed | test_suite_fail_spec_gap | -L1274 | L1274 next pass launches nothing |
| sg.reason | scripts/run-pass.py:619 | reason -> `handoff present` | test_suite_fail_spec_gap | -L1275 | L1275 `(10, "handoff file exists")` |
| nr.no-tl-fail | scripts/run-pass.py:1186 | `== "PASS"` -> `in ("PASS", "FAIL")` | test_suite_fail_no_rework | [ENG-1]L1287 [ENG-2]L1287 | L1287 no tech-lead |
| nr.sha-check | scripts/run-pass.py:1180 | suite `sha:` check -> `if False:` | test_suite_fail_no_rework | [ENG-3]L1287 | L1287 |
| nr.env-silent | scripts/run-pass.py:1208 | environmental `return` line removed | test_suite_fail_no_rework | [ENG-1]L1288 | L1288 returncode 10 |
| nr.other-silent | scripts/run-pass.py:1198 | other-task `return` line removed | test_suite_fail_no_rework | [ENG-2]L1288 | L1288 |
| nr.sha-silent | scripts/run-pass.py:1181 | sha-mismatch `return` line removed | test_suite_fail_no_rework | [ENG-3]L1288 | L1288 |
| nr.other-dropped | scripts/run-pass.py:1197 | `if other:` -> `if False:` (falls to "no Required fixes") | test_suite_fail_no_rework | [ENG-2]L1292 | L1292 why `fail: names another task ENG-9` |
| nr.extra-line | scripts/run-pass.py:1179 | an extra `state` line at the top of on_suite | test_suite_fail_no_rework | ENG-1/2/3 L1290 | L1290 `len(lines) == 1` |
| nr.report-id | scripts/run-pass.py:1173 | suite `report_id` dropped | test_suite_fail_no_rework | ENG-1/2/3 L1291 | L1291 report path regex |
| nr.env-why | scripts/run-pass.py:1208 | `fail: {cls}` -> `fail: class {cls}` | test_suite_fail_no_rework | [ENG-1]L1292 | L1292 why |
| nr.sha-why | scripts/run-pass.py:1181 | `suite sha ...` -> `sha ...` | test_suite_fail_no_rework | [ENG-3]L1292 | L1292 |
| nr.status | scripts/run-pass.py:1208 (+1198, 1181) | each return branch sets `needs_spec` | test_suite_fail_no_rework | ENG-1/2/3 L1293 | L1293 status `tested` |
| blk.no-tl | scripts/run-pass.py:1183 (+1186) | BLOCKER branch off, BLOCKER treated as PASS | test_suite_blocker_and_mismatch | -L1298 | L1298 no tech-lead |
| blk.why | scripts/run-pass.py:1184 | `suite BLOCKER` -> `suite blocked` | test_suite_blocker_and_mismatch | -L1299 | L1299 handoff line |
| blk.status | scripts/run-pass.py:1184 | BLOCKER also sets `needs_spec` | test_suite_blocker_and_mismatch | -L1301 | L1301 status `tested` |
| blk.issue | scripts/run-pass.py:1187 | mismatch `issue:` log off | test_suite_blocker_and_mismatch | -L1306 | L1306 `issue: suite ENG-7: runtime mismatch` |
| blk.mismatch-blocks | scripts/run-pass.py:1190 | mismatch returns before tech-lead | test_suite_blocker_and_mismatch | -L1307 | L1307 one tech-lead call |
| ul.no-tl | scripts/run-pass.py:786 | limit not detected for the suite | test_suite_usage_limit | -L1313 | L1313 no tech-lead |
| ul.rc | scripts/run-pass.py:788 | `self.limit_hit = ...` -> `pass` | test_suite_usage_limit | -L1314 | L1314 returncode 1 |
| ul.why | scripts/run-pass.py:794 | `usage-limit` -> `limit` | test_suite_usage_limit | -L1315 | L1315 `state suite ... usage-limit` line |
| ul.status | scripts/run-pass.py:794 | limit also sets `needs_spec` | test_suite_usage_limit | -L1316 | L1316 status `tested` |
| tlw.NEEDS_HUMAN_REVIEW | scripts/run-pass.py:1212 | that word taken down the OPENED path | test_tech_lead_other_words | [NEEDS_HUMAN_REVIEW]L1332 | L1332 handoff line |
| tlw.NEEDS_SPEC | scripts/run-pass.py:1212 | same for NEEDS_SPEC | test_tech_lead_other_words | [NEEDS_SPEC]L1332 | L1332 |
| tlw.NOT_LINEAR | scripts/run-pass.py:1212 | same for NOT_LINEAR | test_tech_lead_other_words | [NOT_LINEAR]L1332 | L1332 |
| tlw.EMPTY | scripts/run-pass.py:1212 | same for EMPTY | test_tech_lead_other_words | [EMPTY]L1332 | L1332 |
| tlw.rc | scripts/run-pass.py:1213 | other-word `return` line removed | test_tech_lead_other_words | all 4 rows L1331 | L1331 returncode 10 |
| tlw.status | scripts/run-pass.py:1213 | other word also sets `needs_spec` | test_tech_lead_other_words | all 4 rows L1103 | L1103 `(status, pr) == ("tested", "")` |
| tlw.openprs | scripts/run-pass.py:1213 | other word also adds `openPRs.301` | test_tech_lead_other_words | all 4 rows L1104 | L1104 `open_prs() == {}` |
| odd.any-task | scripts/run-pass.py:1216 | `mine` = any `new` line, not this task's | test_opened_odd_lines | [ENG-9 302 new]L1348 [ENG-3 + ENG-9]L1349 | L1348 return OPENED regex; L1349 status |
| odd.update-recorded | scripts/run-pass.py:1216 | `update` lines recorded too | test_opened_odd_lines | [ENG-2 update]L1345 | L1345 returncode 10 |
| odd.rest-blocks-record | scripts/run-pass.py:1218 | matching `new` line not recorded when another line exists | test_opened_odd_lines | [ENG-3 + ENG-9]L1349 | L1349 status `in_review` |
| odd.line-per-case | scripts/run-pass.py:1222 | one handoff line per case | test_opened_odd_lines | [ENG-9 302 new]L1347 [ENG-2 update]L1347 | L1347 `len(lines) == 1` |
| odd.no-entry | scripts/run-pass.py:1261 | `add_open_pr` skipped | test_opened_odd_lines | [ENG-3 + ENG-9]L1350 | L1350 `"301" in open_prs()` |
| view.draft | scripts/run-pass.py:1255 | draft check off | test_pr_view_mismatch | [ENG-1]L1363 | L1363 returncode 10 |
| view.state | scripts/run-pass.py:1253 | OPEN check off | test_pr_view_mismatch | [ENG-2]L1363 | L1363 |
| view.head | scripts/run-pass.py:1257 | head check off | test_pr_view_mismatch | [ENG-3]L1363 | L1363 |
| view.exit | scripts/run-pass.py:1245 | gh exit check off | test_pr_view_mismatch | [ENG-4]L1364 | L1364 error line regex |
| view.fmt | scripts/run-pass.py:1237 | error why `#{n} {sha}: ` -> `#{n}: ` | test_pr_view_mismatch | all 4 rows L1364 | L1364 |
| view.entry-first | scripts/run-pass.py:1244 | `add_open_pr` before `gh pr view` | test_pr_view_mismatch | all 4 rows L1104 | L1104 `open_prs() == {}` |
| view.row-first | scripts/run-pass.py:1244 | row set `in_review` before `gh pr view` | test_pr_view_mismatch | all 4 rows L1103 | L1103 status `tested` |
| cpw.non-atomic | scripts/run-pass.py:1294 | direct write to `checkpoint.json` (no temp + replace) | test_checkpoint_write_fails | -L1376 | L1376 file byte-unchanged |
| cpw.rc | scripts/run-pass.py:1264 | write failure -> `return True` | test_checkpoint_write_fails | -L1377 | L1377 returncode 10 |
| cpw.issue | scripts/run-pass.py:1264 | `issue=True` -> `False` | test_checkpoint_write_fails | -L1378 | L1378 `issue:` line |
| cpw.why | scripts/run-pass.py:1264 | `checkpoint.json openPRs write failed` -> `openPRs write failed` | test_checkpoint_write_fails | -L1378 | L1378 |
| cpw.fmt | scripts/run-pass.py:1237 | error why `#{n} {sha}: ` -> `#{n}: ` | test_checkpoint_write_fails | -L1379 | L1379 error line regex |
| cpw.graph-set | scripts/run-pass.py:1264 | continue after the failed write | test_checkpoint_write_fails | -L1380 | L1380 no `graph-set` call |
| cpw.co-task | scripts/run-pass.py:1264 | `checkout.sh task` run after the failed write | test_checkpoint_write_fails | -L1381 | L1381 no `co-task` call |
| gs.rc | scripts/run-pass.py:1268 | graph failure swallowed | test_graph_set_fails_after_entry | -L1389 | L1389 returncode 10 |
| gs.entry-kept | scripts/run-pass.py:1261 | row set before entry (entry never written) | test_graph_set_fails_after_entry | -L1390 | L1390 entry stays |
| gs.why | scripts/run-pass.py:1268 | `graph set in_review failed` -> `graph failed` | test_graph_set_fails_after_entry | -L1391 | L1391 error line |
| gs.co-task | scripts/run-pass.py:1268 | continue to `checkout.sh task` | test_graph_set_fails_after_entry | -L1392 | L1392 no `co-task` |
| co.exit-ignored | scripts/run-pass.py:1273 | checkout exit check off | test_checkout_after_open_fails | [exit 1]L1404 | L1404 `issue:` line why |
| co.exit-ok | scripts/run-pass.py:1275 | checkout exit -> `return True` | test_checkout_after_open_fails | [exit 1]L1403 | L1403 returncode 10 |
| co.tip-unchecked | scripts/run-pass.py:1276 | printed-tip check off | test_checkout_after_open_fails | [other tip]L1403 | L1403 |
| co.issue | scripts/run-pass.py:1275 (+1277) | `issue=True` dropped | test_checkout_after_open_fails | both rows L1404 | L1404 |
| co.fmt | scripts/run-pass.py:1237 | error why `#{n} {sha}: ` -> `#{n}: ` | test_checkout_after_open_fails | both rows L1405 | L1405 error line |
| co.row-reverted | scripts/run-pass.py:1275 (+1277) | row reset to `tested`, pr empty | test_checkout_after_open_fails | both rows L1407 | L1407 `("in_review", "301")` |
| co.entry-dropped | scripts/run-pass.py:1275 (+1277) | `openPRs.<n>` removed | test_checkout_after_open_fails | both rows L1408 | L1408 entry stays |
| co.ci-runs | scripts/run-pass.py:1275 (+1277) | `ci_wait` still runs | test_checkout_after_open_fails | both rows L1409 | L1409 no `pr checks` |
| nrr.rerun | scripts/run-pass.py:809 | `no_rerun` ignored | test_tech_lead_never_rerun | [is_error]L1420 [missing report]L1420 [limit]L1426 | L1420 one tech-lead call |
| nrr.limit-state | scripts/run-pass.py:790 | limit stop writes a `state` line, not an `error` line | test_tech_lead_never_rerun | [limit]L1423 | L1423 one `error` line |
| nrr.rc-silent | scripts/run-pass.py:810 | no_rerun `error` line removed | test_tech_lead_never_rerun | [is_error]L1421 [missing report]L1421 | L1421 returncode |
| nrr.rc-limit | scripts/run-pass.py:786 | limit not detected for the tech-lead | test_tech_lead_never_rerun | [limit]L1421 | L1421 returncode 1 |
| nrr.dup | scripts/run-pass.py:810 | `error` line written twice | test_tech_lead_never_rerun | [is_error]L1423 [missing report]L1423 | L1423 |
| nrr.why | scripts/run-pass.py:792 (+811) | `; PR state unknown` dropped | test_tech_lead_never_rerun | all 3 rows L1424 | L1424 `PR state unknown` |
| nrr.status | scripts/run-pass.py:791 (+810) | row set `in_review` on the error | test_tech_lead_never_rerun | all 3 rows L1103 | L1103 status `tested` |
| nrr.entry | scripts/run-pass.py:791 (+810) | `openPRs.301` added on the error | test_tech_lead_never_rerun | all 3 rows L1104 | L1104 `open_prs() == {}` |
| nrr.ci | scripts/run-pass.py:791 (+810) | `ci_wait` run on the error | test_tech_lead_never_rerun | all 3 rows L1426 | L1426 no `pr checks` |
| nrr.reason | scripts/run-pass.py:1477 | reason `usage-limit` -> `limit` | test_tech_lead_never_rerun | [limit]L1428 | L1428 reason |
| ci.rc | scripts/run-pass.py:1324 | red CI logged, no `ci` line | test_ci_fails | -L1438 | L1438 returncode 10 |
| ci.agent | scripts/run-pass.py:1324 | agent `babysitter` -> `-` | test_ci_fails | -L1439 | L1439 `ci` line |
| ci.status | scripts/run-pass.py:1324 | red CI resets the row to `tested` | test_ci_fails | -L1440 | L1440 status `in_review` |
| to.rc | scripts/run-pass.py:1320 | `rc = 124` -> `rc = 0` | test_ci_timeout_kills_gh | -L1448 | L1448 returncode 10 |
| to.word | scripts/run-pass.py:1320 | `rc = 124` -> `rc = p.returncode` | test_ci_timeout_kills_gh | -L1449 | L1449 word `124` |
| to.leader-only | scripts/run-pass.py:1316 | `os.killpg(...)` -> `p.kill()` | test_ci_timeout_kills_gh | -L1451 | L1451 stub PID gone |
| am.rc | scripts/run-pass.py:1228 | auto-merge line removed | test_no_babysit_and_auto_merge | -L1462 | L1462 returncode 10 |
| am.gated-on-ci | scripts/run-pass.py:1227 | auto-merge only when babysit (CI) ran | test_no_babysit_and_auto_merge | -L1462 | L1462 |
| am.babysit-inverted | scripts/run-pass.py:1305 | `if not babysit: return` -> `if babysit: return` | test_no_babysit_and_auto_merge | -L1463 | L1463 no `pr checks` |
| am.babysit-parse | scripts/run-pass.py:571 | `babysit` always true | test_no_babysit_and_auto_merge | -L1463 | L1463 |
| am.why | scripts/run-pass.py:1228 | why `#{n}` -> `PR {n}` | test_no_babysit_and_auto_merge | -L1464 | L1464 `auto-merge` line |
| am.maxrisk-parse | scripts/run-pass.py:577 | `^  maxMergeRisk:` -> `^maxMergeRisk:` | test_no_babysit_and_auto_merge | -L1462 | L1462 |
| am.teardown-merge | scripts/run-pass.py:1228 | `gh pr merge <n>` added | test_no_babysit_and_auto_merge | -L1035(tearDown) | L1035 `assertNotIn("pr merge", text)` |
| dry.calls | scripts/run-pass.py:1468 | dry run does not stop after the plan | test_dry_run | -L1472 | L1472 `calls() == []` |
| dry.rc | scripts/run-pass.py:1447 | batch plan raises NeedsManager | test_dry_run | -L1473 | L1473 returncode 0 |
| dry.plan-tl | scripts/run-pass.py:1447 | plan also lists the tech-lead | test_dry_run | -L1474 | L1474 plan lines |
| dry.clean | scripts/run-pass.py:1447 | plan writes `reports/run-x.md` | test_dry_run | -L1476 | L1476 `state_clean()` |
| dry.state | scripts/run-pass.py:1447 | plan writes and commits `reports/run-x.md` | test_dry_run | -L1477 | L1477 `(run_logs, cp_text, HEAD)` unchanged |
| atp.base | scripts/run-pass.py:1472 (+1001) | base behavior: no stage 4, `tested, awaiting Batch gate` line restored | test_approve_then_pass (ReviewStageTest) | -L598 | L598 suite BLOCKER return line |

Coverage:
- Every assertion line in every `BatchGateTest` test was failed by at least one break.
- Every row and subtest was failed by at least one break aimed at its condition.
- So were the two `tearDown` assertions and `test_approve_then_pass`'s changed assertion.
- `cpw.why` also fails L1378 (the `issue:` line shares the message). The handoff line L1379 is covered on its own by `cpw.fmt`.

## Invariant check

- **Merging stays gated**: upheld. The driver calls only `gh pr view` and, through `ci-wait.sh`, `gh pr checks`. The `tearDown` assertions are mutation-checked (`opened.teardown-ready`, `am.teardown-merge`).
- **Rules agree across agents**: no prompt or rule changed this pass.
- **State upgrades are never skipped**: not touched.

## Unverified assumptions added

None.

## Out-of-scope findings

- Commit `854037d`'s subject ends `(ENG-153)`, and the `BatchGateTest` docstring at `tests/acceptance/test_run_pass.py:1017` says `Stage 4, the Batch gate fast path (ENG-153)`. Both are ticket ids in shipped artifacts (common.md Shipped-artifact hygiene). Review did not flag them, so this pass left them as they are. The ENG-152 commit `8c13289` subject has the same `(ENG-152)` form.
- Review-7's non-blocking notes stand. None was in the Required fixes:
  - no test for the `pr: sha is not branchTip` check;
  - an `openPRs` non-object raises TypeError;
  - a non-integer `CODE_FACTORY_DRIVER_CI_TIMEOUT` raises;
  - a recorded PR beside another task's line skips the CI wait and auto-merge.

## Process note

The mutation scratch was removed before this report was written. The break table was carried over from the scratch run's output, which I had read before the removal.

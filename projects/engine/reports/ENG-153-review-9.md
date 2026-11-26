# ENG-153 review (9)

Branch `eng-153-run-pass-batch-gate` at `56457bb0ef441d827231bbb01aa1c93a7003d7bd`, stacked on
`eng-152-run-pass-fast-path`. Full review (rework after review-7, which bounced `854037d`).

The ENG-153 change is `8c13289..56457bb`. The local `eng-152-run-pass-fast-path` has moved to `ceac652`
(ENG-152 reworks rewrote `8c13289` as `de9dd78` and added three commits), so
`git diff eng-152-run-pass-fast-path...HEAD` also shows all of ENG-152. I reviewed `8c13289..HEAD` as
this ticket's diff. Since `854037d` only `tests/acceptance/test_run_pass.py` changed; `scripts/run-pass.py`
and `CHANGELOG.md` are as review-7 saw them.

**Verdict: REQUEST CHANGES** (one text-only finding; all three Rework 1 Required fixes are met)

## Rework 1 Required fixes

- [met] Mutation record: `reports/ENG-153-implementer-8.md` Mutation checks lists one break or more per item
  review-7 finding 1 named. Each entry gives the test, the row, the assertion line that failed, and the
  break. The `run-pass.py` line numbers match `56457bb` (spot-checked 1139, 1145, 1202, 1226, 1227, 1291,
  1316, 1320, 1447), and so do the test lines (L1103/1104, 1131-1149, 1214-1217, 1238-1247, 1331/1332,
  1420-1428, 1034/1035). Where a name states a choice, the rejected alternative was used (frontmatter
  model, rerun, row-before-entry, update recorded, babysit inverted, auto-merge gated on CI, leader-only
  kill, and others).
- [met] `test_not_fast_path` row `in_review dependency` (test_run_pass.py:1198-1200): ENG-4 is `in_review`
  with `pr=12`, `openPRs {"12": {"headSha": "abc"}}` (line 1206 keys on `rows[0]`'s `pr`), and ENG-5 is
  `tested` with `dependsOn: ENG-4`. The row expects exactly
  `["h1 ENG-5 state - - - Batch gate not fast path: dependency ENG-4 not integrated"]` and no calls for
  either id (1214). Break `nfp.deps-loop` (loop deleted) is recorded as failing at L1214.
- [met] Every row asserts the whole handoff list (1215), so each why is asserted in full. The
  `2 tested rows` row is kept (renamed to ids ENG-8/ENG-9).

## Blocking findings

1. `scripts/run-pass.py:1080`, `scripts/run-pass.py:1231`, `scripts/run-pass.py:283`,
   `tests/acceptance/test_run_pass.py:1017` - convention (text):
   - **What:** docstrings this branch adds or edits point into the ticket ("Scope 10", "Scope 3",
     "Scope 6") or name it ("(ENG-153)").
   - **Why it matters:** common.md Shipped-artifact hygiene keeps ticket ids and pointers into factory
     files out of code and tests. A reader of the merged repo cannot resolve "Scope 3". ENG-152's own
     rework (`ceac652` and earlier, on the dependency branch) already removed these pointers from the
     lines this branch edits, so the rebase onto it conflicts on these same docstrings.
   - **Direction:** apply these replacements verbatim.
   - `scripts/run-pass.py:1080-1081` (`bounce`). Replace with:
     ```
             """Writes the Rework section from the gate's Required fixes, then sets rework. The suite passes
             its own `### <id>` group's fixes, no passed tips, and its sha: as the bounced tip."""
     ```
     Facts kept: the driver writes the Rework from the fixes, then sets `rework`; the suite passes its own
     `### <id>` group's fixes, no passed tips, and its `sha:` as the bounced tip. Dropped (the defect):
     "Scope 10".
   - `scripts/run-pass.py:1231` (`record_pr`). Replace with:
     ```
             """Verifies the opened PR with gh pr view, then records it: the openPRs entry, the row, and
             the task checkout's origin tip. True when every step held."""
     ```
     Facts kept: it verifies and records an opened PR, and it returns True when every step held.
     Dropped (the defect): "Scope 3". Checked against the code: `gh pr view` at 1244, `add_open_pr` at
     1261, `set_row` at 1266, and `checkout.sh task` at 1270.
   - `scripts/run-pass.py:283-284` (`choose_model`). This branch edits the docstring and keeps "Scope 6".
     Replace with:
     ```
         """Model for one launch (manage.md Risk and model choice). rework_text: None (not a rework), True
         (latest heading text-only), False. table: the model a script decided (tech-lead from
         batch-risk.sh). Returns (model, overridden)."""
     ```
     This is ENG-152's reworded docstring plus this branch's `table:` sentence. Facts kept: what
     `rework_text` and `table` mean, and that it returns `(model, overridden)`. Dropped (the defect):
     "Scope 6 model table".
   - `tests/acceptance/test_run_pass.py:1017-1018` (`BatchGateTest`). Replace with:
     ```
         """Stage 4, the Batch gate fast path. Subtests each use their own row id, since a task branch
         name follows from it."""
     ```
     Facts kept: stage 4, the Batch gate fast path, one row id per subtest, and the reason for it.
     Dropped (the defect): "(ENG-153)".

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| (respec 1) Opened row end to end | pass | `record_pr`/`add_open_pr` (run-pass.py:1230-1302). In `test_opened` (1125-1149), the origin assertion now reads `refs/remotes/origin/...` after a push by URL (`push_run` 1062-1064), so only the driver's `checkout.sh task` fetch can set it (break `opened.origin`). Report ids are `batch-ENG-7-ENG-7-*`, as manage.md:211 says |
| (respec 1) Models | pass | `choose_model(table=)`, suite frontmatter `haiku` (agents/suite.md:5); `test_models`, 4 rows mutation-checked |
| (respec 1) Non-fast-path sets write state lines | pass | `fast_path` (1134-1157); `test_not_fast_path` 5 rows with exact handoff, plus the `in_review dependency` row that reaches the dependency loop; `test_batch_risk_fails` |
| (respec 1) Suite FAIL routing, cap, threshold, sha mismatch | pass | `on_suite` (1177-1208). `test_suite_fail_rework` now starts from a prior Rework carrying `review=` tips, so `passed tips: none` is a real choice (break `rw.passed-none`). The cap, threshold, and no-rework rows assert the full why |
| (respec 1) Suite BLOCKER; PASS with mismatch | pass | `test_suite_blocker_and_mismatch` |
| (respec 1) Tech-lead other words | pass | `test_tech_lead_other_words` |
| (respec 1) OPENED odd lines; checkout.sh task failure | pass | `test_opened_odd_lines`, `test_checkout_after_open_fails` (full why) |
| CI green / red / timeout kills gh; auto-merge | pass | `ci_wait` (1304-1324); `test_ci_fails`, `test_ci_timeout_kills_gh`, `test_no_babysit_and_auto_merge` |
| (respec 2) Tech-lead never rerun; no `openPRs` key; graph set fails; order | pass | `finish` no_rerun paths (790-813); `test_tech_lead_never_rerun`, `test_no_open_prs_key`, `test_graph_set_fails_after_entry`, `test_record_order`. Dropping the status check in `test_graph_set_fails_after_entry` is fine: the criterion does not name it |
| (respec 3) gh pr view mismatch; checkpoint write fails | pass | `test_pr_view_mismatch` (full why), `test_checkpoint_write_fails` |
| (respec 4) Dry run | pass | `plan` (1445-1447); `test_dry_run` |
| (respec 1) Suite usage limit | pass | `test_suite_usage_limit` |
| (respec 1) ENG-152 cases still pass; none asserts `tested, awaiting Batch gate` | pass by grep; suite run unverified by me (implementer records 92 OK for the file) | none in tests |
| No `gh pr ready` / `gh pr merge` | pass | `BatchGateTest.tearDown` (1030-1036), mutation-checked |
| py_compile and acceptance suite | py_compile pass (lint); acceptance unverified (review runs none) | |
| CHANGELOG entry | pass | CHANGELOG.md:5. Every clause checked against the branch diff |
| No INVARIANTS.md regressions | pass | below |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. The driver runs only `gh pr view` and `ci-wait.sh`
  (`gh pr checks`). Auto-merge is a handoff item.
- **Rules agree across agents**: holds. Report ids follow manage.md:211 (`batch-<first id>-<last id>`).
  The `openPRs.<n>.headSha` write follows the Recorded PR head rule (manage.md:1446). The order entry,
  row, checkout matches manage.md:1412-1433. `verdict.py` rule_suite (372-392) requires `sha` on
  PASS/FAIL and allows one `fail:` per task, which `on_suite` relies on.
- **State upgrades are never skipped**: not touched. `babysit` and `autoMerge.maxMergeRisk` are existing
  fields that are now read.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Lint

`commands.lint` in the scratch: exit 0, no output. That covers `bash -n`, py_compile, and shellcheck.

## Non-blocking notes

- **Stale stack (manager action).** The local `eng-152-run-pass-fast-path` is at `ceac652`, but this
  branch sits on the old `8c13289`.
  - `git merge-tree --merge-base=8c13289 eng-152-run-pass-fast-path 56457bb` reports content conflicts
    in `scripts/run-pass.py` (the `bounce` `open_fixes` line and docstring, and the `choose_model`
    docstring) and in `tests/acceptance/test_run_pass.py`.
  - The branch needs a rebase onto `ceac652` before tech-lead. After the rebase, the mutation record's
    line numbers no longer match, so the next gate should judge it against the rebased tip.
- Commit `854037d`'s subject ends `(ENG-153)` (the implementer flagged this too). With `squash`
  auto-merge, the PR title and body carry the shipped message. Tech-lead should keep the id out of them,
  and the rebase can reword the commit.
- **Repeated setup.** Six tests run `make_tested(); pass_suite(); opened_reply(); run_driver()`:
  `test_opened`, `test_record_order`, `test_no_open_prs_key`, `test_ci_fails`,
  `test_ci_timeout_kills_gh`, and `test_no_babysit_and_auto_merge`. Each step is already a helper and
  each test varies the setup (gh config, REPO.md, plugin copy), so this is not blocking. An
  `open_pr_run(**gh)` helper would shorten them.
- **Mutation record inconsistency.** The record lists `nrr.rerun` failing `[limit]L1426`. The break is at
  run-pass.py:809, which the limit path (786-796) never reaches, so that row's entry looks wrong. The
  limit row is still covered by `nrr.limit-state` (L1423), `nrr.rc-limit` (L1421), `nrr.ci` (L1426), and
  `nrr.status`/`nrr.entry`.
- These review-7 notes still stand:
  - run-pass.py:1262 (`pr: sha is not branchTip`) has no test.
  - A non-object `openPRs` raises TypeError, which `record_pr` does not catch.
  - A non-integer `CODE_FACTORY_DRIVER_CI_TIMEOUT` raises.
  - A recorded PR next to another task's `pr:` line skips the CI wait and auto-merge.
- `case()` retires rows in `finally`. If `retire` itself raises there, the error hides the subtest's own
  failure. This only affects diagnosis.

## Coverage

- Reviewed:
  - `git diff 8c13289..56457bb` for `scripts/run-pass.py`, `tests/acceptance/test_run_pass.py`, and
    `CHANGELOG.md`;
  - the rework delta `854037d..56457bb` line by line;
  - the BatchGateTest helpers (1016-1121) and the shared helpers they use (194-284).
- Compared against:
  - `scripts/verdict.py` rule_suite, commands/manage.md (Files, Batch gate, Recorded PR head);
  - agents/suite.md and agents/tech-lead.md frontmatter;
  - design/M4.md Stage groups 4;
  - the ENG-152 rework diff `8c13289..ceac652`.
- Implementer report checks:
  - Read all Mutation checks in implementer-1 and implementer-8 (the record is implementer-8's, at
    `56457bb`).
  - Checked each Doc claim (`push_run`, `case`, `retire`) against the code. Each holds: `git push <url>`
    updates no remote-tracking ref, and `retire` removes `plugin/`, the handoff file, the checkpoint, and
    `gh_cfg`.
- REPO.md Review checklist:
  - Every diff and Scripts were applied: no REPO.md format change, no destructive step, no new git
    command that could act on the wrong repo, and CHANGELOG has an entry.
  - Engine prompts, Bot, and Hook do not apply.
- LESSONS.md:
  - The CHANGELOG reread holds.
  - Fail-closed applies to no destructive step here.
  - No git-version-dependent behavior: the test reads `refs/remotes/origin/<branch>` that the driver's
    fetch writes, and a push by URL writes no tracking ref on any git version.
- UI inspection: not applicable (`commands.preview` is empty; no browser UI).
- Not run: the acceptance suite, and no mutations (the record was checked by reading).

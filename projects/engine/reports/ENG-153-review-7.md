# ENG-153 review (7)

Branch `eng-153-run-pass-batch-gate` at `854037d7fb3ffdf2514a709ce2dd80b3020f3e62`, stacked on
`eng-152-run-pass-fast-path`. Diff: `git diff eng-152-run-pass-fast-path...HEAD` (CHANGELOG.md,
scripts/run-pass.py, tests/acceptance/test_run_pass.py). First review of this branch (full mode).

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `/home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/ENG-153-implementer-1.md:13` - test -
   The mutation record covers 4 of the roughly 60 items the diff adds. The record lists four breaks
   ("removing the process-group kill, the suite `sha:` check, the PR draft check, or the 2-space layout
   each fails its test"). Those plausibly cover `test_ci_timeout_kills_gh`, `test_suite_fail_no_rework`
   row ENG-3, `test_pr_view_mismatch` row ENG-1, and the checkpoint-layout assertion in `test_opened`.
   None of them names the test or assertion that failed. Every other item has no entry:
   - `test_opened`: the remaining assertions (row status, pr, and branchTip; the task checkout's
     `origin/<branch>`; headline; suite prompt and report path; tech-lead report path and prompt; `ci 301:
     green`; one `pr checks` call; empty handoff);
   - `test_record_order`, `test_no_open_prs_key`;
   - `test_models` (4 rows);
   - `test_not_fast_path` (4 rows), `test_batch_risk_fails`;
   - `test_suite_fail_rework` (2 rows), `test_suite_fail_cap_and_threshold` (2 rows),
     `test_suite_fail_spec_gap`, `test_suite_fail_no_rework` rows ENG-1 and ENG-2,
     `test_suite_blocker_and_mismatch`, `test_suite_usage_limit`;
   - `test_tech_lead_other_words` (4 rows), `test_opened_odd_lines` (3 rows), `test_pr_view_mismatch`
     rows ENG-2 to ENG-4;
   - `test_checkpoint_write_fails`, `test_graph_set_fails_after_entry`,
     `test_checkout_after_open_fails` (2 rows), `test_tech_lead_never_rerun` (3 rows);
   - `test_ci_fails`, `test_no_babysit_and_auto_merge`, `test_dry_run`;
   - `BatchGateTest.tearDown`'s `pr ready` / `pr merge` assertions;
   - the changed handoff assertion in `test_approve_then_pass`.

   Why it matters: this is a `high` risk ticket, and an assertion that no break has failed may check
   nothing.

   Direction: in a `mutate-ENG-153` scratch (common.md Tests), make one break per item, run that test
   alone, and record the test, the row, the assertion that failed, and the break. Where a test name
   states a choice, use the rejected alternative as the break. Examples:
   - tech-lead on `frontmatter_model` (opus) instead of batch-risk's line;
   - `no_rerun` dropped, so tech-lead reruns;
   - `set_row` moved before `add_open_pr`;
   - recording on an `update` line;
   - `babysit` inverted;
   - the auto-merge item gated on CI green.

2. `tests/acceptance/test_run_pass.py:1185` (`test_not_fast_path`, row `"tested dependency"`) - test -
   The row is named for the dependency condition, but it exercises the row-count condition. The setup
   makes ENG-4 and ENG-5 both `tested`, so `fast_path` returns at `len(tested) > 1` ("2 tested rows",
   `scripts/run-pass.py:1141`) and never reaches the dependency loop (`scripts/run-pass.py:1146-1148`).
   No other test reaches that loop. Deleting it passes the whole suite, and then a one-row batch stacked
   on an `in_review` dependency would run suite and tech-lead with base `origin/main`. That is exactly the
   stacked batch Scope 1 and the Out of scope list hand off.

   Direction:
   - Add a row whose dependency is live, not `tested`, and not `integrated`: ENG-4 `in_review` with
     `pr=12`, `checkpoint2({"openPRs": {"12": {"headSha": "abc"}}})`, and ENG-5 `tested` with
     `dependsOn: ENG-4`.
   - In that row, assert the handoff equals `["h1 ENG-5 state - - - Batch gate not fast path: dependency
     ENG-4 not integrated"]` and that no suite is called.
   - Production break it must fail on: delete the `for d in r["deps"]` loop at
     `scripts/run-pass.py:1146-1148`. Before the fix, under the break, suite is called for ENG-5 (calls
     non-empty). After the fix, no call is made and the `dependency ENG-4 not integrated` line appears.
   - In every row, assert the full why, not only the `Batch gate not fast path: ` prefix, so each row
     is tied to the condition it names. The existing row's why is `2 tested rows`; keep the row, since
     the criterion names it.

## Spec gaps (NEEDS_SPEC)

None blocking. Note for the ticket owner: criterion 3's case "a row with a `tested` dependency" cannot
reach the dependency condition, because a `tested` dependency always makes two `tested` rows. A later
re-spec could name a dependency in another non-integrated status, such as `in_review`. Finding 2 covers
that case in the tests without a spec change.

## Acceptance criteria

| Criterion | Verdict | Evidence |
|---|---|---|
| (respec 1) Opened row end to end: in_review, pr 301, branchTip, openPRs byte layout, origin tip, headline, suite prompt, `<id>-<id>` report paths, 2-space fixture | pass (code); assertions unmutated (finding 1) | `record_pr` / `add_open_pr` (run-pass.py:1230-1302); `test_opened`. Report ids are `batch-ENG-7-ENG-7-*`, which agree with manage.md:211 and design/M4.md:228 ("manage.md's `batch-<id>-<id>` id"), so the criterion's `<id>-<id>` is met |
| (respec 1) Models | pass | `choose_model(table=)` (run-pass.py:281-303); suite frontmatter `haiku` (agents/suite.md); `test_models` |
| (respec 1) Non-fast-path sets write state lines | pass for 4 of 5 cases; the "tested dependency" case does not test the dependency condition | finding 2 |
| (respec 1) Suite FAIL routing, cap, threshold, sha mismatch | pass | `on_suite` (run-pass.py:1177-1208), `bounce` (passed_none, bounced); tests `test_suite_fail_*` |
| (respec 1) Suite BLOCKER; PASS with mismatch logs issue and tech-lead runs | pass | run-pass.py:1183-1191; `test_suite_blocker_and_mismatch` |
| (respec 1) Tech-lead other words table | pass | run-pass.py:1212-1214; `test_tech_lead_other_words` |
| (respec 1) OPENED odd lines; checkout.sh task exit 1 / other tip | pass | run-pass.py:1216-1225, 1266-1277; `test_opened_odd_lines`, `test_checkout_after_open_fails`. A literal "no `pr:` line" OPENED is rejected by verdict.py:397 (unparsed, so an `error` item); the "no line for this row" case is covered by row ENG-1 |
| CI green / red / timeout kills gh; auto-merge line | pass | `ci_wait` (run-pass.py:1304-1324: `start_new_session`, `killpg`); `test_ci_fails`, `test_ci_timeout_kills_gh`, `test_no_babysit_and_auto_merge`. Green is asserted in `test_opened` |
| (respec 2) Tech-lead never rerun; no `openPRs` key; graph set fails after entry; order | pass | `finish` `no_rerun` paths (run-pass.py:790-813); `test_tech_lead_never_rerun`, `test_no_open_prs_key`, `test_graph_set_fails_after_entry`, `test_record_order` |
| (respec 3) gh pr view not draft, closed, other head; checkpoint write fails | pass | run-pass.py:1250-1263; `test_pr_view_mismatch`, `test_checkpoint_write_fails` |
| (respec 4) Dry run plans the batch suite only | pass | `plan` (run-pass.py:1445-1447); `test_dry_run` |
| (respec 1) Suite usage limit: no tech-lead, state line | pass | `finish` limit path (run-pass.py:794); `test_suite_usage_limit` |
| (respec 1) ENG-152 cases still pass; none asserts `tested, awaiting Batch gate` | pass by grep for the second half. The suite run is unverified by me (review runs no acceptance tests); the implementer records 798 OK | grep for `awaiting Batch gate` in tests: none |
| No `gh pr ready` / `gh pr merge` | pass | `BatchGateTest.tearDown`; the driver calls only `gh pr view` and, through ci-wait.sh, `gh pr checks` |
| py_compile and acceptance suite | py_compile pass (lint run); acceptance unverified by me (implementer record) | |
| CHANGELOG entry | pass | CHANGELOG.md:5; every clause checked against the diff |
| No INVARIANTS.md regressions | pass | below |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. The driver opens no PR. It runs `gh pr view` (read)
  and `ci-wait.sh` (`gh pr checks --watch`), never `ready` or `merge`. Auto-merge is a handoff item.
- **Rules agree across agents**: holds.
  - The driver's order (headSha, then the row `in_review` with pr, then `checkout.sh task`) matches
    manage.md:1412-1433.
  - Record origin's tip failures leave the row state as it is, as manage.md says.
  - Report ids match manage.md Files (line 211).
  - The tech-lead input form (`task -> branch -> origin/<baseBranch>, **new**, risk`) matches
    agents/tech-lead.md:18-33.
  - The suite inputs (top-of-stack SHA, top branch, batch name) match agents/suite.md:14-16.
- **State upgrades are never skipped**: not touched. No REPO.md field, state format, or layout change:
  `babysit` and `autoMerge.maxMergeRisk` already exist, and the driver now only reads them.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` was run in the scratch: exit 0, no output (bash -n, py_compile, shellcheck all clean).

## Non-blocking notes

- `scripts/run-pass.py:1216-1225`: when the row's `new` line is recorded alongside another task's
  `pr:` line, the gate returns before `ci_wait` and the auto-merge item. Scope 4 and Scope 5 say "a PR
  recorded" gets both. The implementer chose this on purpose (report line 23) and hands the case to the
  manager, so the impact is small. No test covers it.
- `scripts/run-pass.py:1262`: the `pr: sha is not branchTip` check (design/M4.md:225) has no test. Every
  `test_pr_view_mismatch` row changes only the gh view. A row where the gh head equals a `pr:` sha that
  differs from branchTip would pin it.
- `scripts/run-pass.py:1289-1291`: an `openPRs` value that is not an object (for example a list) raises
  TypeError. `record_pr` catches only OSError and ValueError, so this becomes a pass-level driver error
  rather than an `error` item naming `#<n> <sha>`, after the PR is already open.
- `scripts/run-pass.py:1307`: a non-integer `CODE_FACTORY_DRIVER_CI_TIMEOUT` raises ValueError as a
  driver error after the PR is recorded. This is the same as the session timeout's handling.
- `tests/acceptance/test_run_pass.py` `test_ci_timeout_kills_gh`: `os.kill(pid, 0)` right after the
  kill can still see an unreaped zombie when the orphaned `gh` stub's reaper is slow. A slow reaper makes
  the test flaky, not falsely passing.
- `test_suite_fail_no_rework` row ENG-2 (a `fail:` naming another task) would still pass with the
  other-task branch deleted, because the filtered fixes are empty and fall through to "no Required
  fixes". Asserting the why `fail: names another task ENG-9` would pin the branch.
- design/M4.md Stage groups 4 is left to the session, per the ticket's Out of scope.

## Coverage

- Reviewed: the full diff of `scripts/run-pass.py`, `tests/acceptance/test_run_pass.py`, and
  `CHANGELOG.md`.
- Compared against `scripts/verdict.py` (suite and tech-lead rules), `scripts/batch-risk.sh`,
  `scripts/ci-wait.sh`, `scripts/checkout.sh` (task output form), commands/manage.md Batch gate and Record
  origin's tip, agents/suite.md, agents/tech-lead.md, and design/M4.md Stage groups 4.
- The Scripts and Every-diff REPO.md checklist sections were applied:
  - no REPO.md field or format change;
  - no git command in the diff that could act on the wrong repo; `checkout.sh task` runs through the
    plugin script;
  - no destructive step added. The tmp-file `os.remove` is the driver's own file.
- Test conventions match the file's siblings (subTest tables at test_run_pass.py:372, FakePluginCase
  helpers).
- UI inspection: not applicable (`commands.preview` is empty, and there is no browser UI).
- Not run: the acceptance suite (review runs no acceptance tests). Mutations were not run (the record is
  checked by reading).

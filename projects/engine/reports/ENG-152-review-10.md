# ENG-152 review (10)

Branch `eng-152-run-pass-fast-path`, tip `b4db9681de6c5cb9c7ffdf5b5637e8c7be4c0736`, stacked on
`eng-151-verdict-py`. Diff `980135c...b4db968` (the merge base with the dependency branch):
`scripts/run-pass.py` new, `tests/acceptance/test_run_pass.py` new, and one `CHANGELOG.md` entry.
This is a full review after Rework 2. I reread `scripts/run-pass.py` in full and the `LockTest` class.
I read the Rework 2 delta `d904e35..b4db968` line by line. I checked each Rework 2 Required fix
against `ENG-152-review-8.md`.

**Verdict: APPROVE**

## Rework 2 Required fixes

All three landed, and the delta touches nothing else:

1. Finding 1: `ENG-152-implementer-9.md` Mutation checks records the two dictated breaks.
   - Break 1 is `choose_model` :273, `elif agent == "acceptance-test": model = "opus"`. It fails on the
     subTest `('acceptance-test', 'high')`.
   - Break 2 is the rejected alternative at `finish` :775, which skips the rerun for `unparsed`. It
     fails `len(reports)` `1 != 2` on ENG-2. ENG-1 still reruns under this break, so the failure comes
     from the claimed unparsed case.
2. Finding 2 (text) is applied verbatim. `:1302` is
   `return [f"Rework: the latest Rework heading is {x['rework']}."]` and `:901` is
   `"none (a re-spec of started work)"`. The line now gives only an input. It no longer contradicts
   `agents/implementer.md:15-20` (Load the task step 1), which decides between Rework and Re-spec from
   the ticket itself. Grep confirms that no test or CHANGELOG text asserts either string.
3. Finding 3: `LockTest.setUp` (`test_run_pass.py:932-935`) calls `super().setUp()`, `self.row(status="draft")`
   and `self.reply("spec-gate", READY)`. The five tests no longer repeat these lines.
   `test_lock_renewed_and_released` keeps its own `reply` override. No assertion changed.

## Blocking findings

None.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

| # | Criterion (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | Each prescan condition exits 10 and changes nothing; an empty state is drained | pass | `prescan` :576-639; `PrescanTest`, `EmptyTest.test_drained` |
| 2 | (respec 1) An unknown status exits 10; a superseded row does not | pass | :627-633; `test_unknown_status`, `test_superseded_row_is_not_live` |
| 3 | draft READY ends ready; low is linted; a non-integrated dependency ends spec_ready; mechanical gaps run on sonnet, unmarked on opus, an owner gap hands off | pass | `stage1`, `respec`; `SpecStageTest` |
| 4 | (respec 1) Started work ends rework; spec_ready is promoted; risk drift is a return; review NEEDS_SPEC runs on opus | pass | :816, :819-825, :859-861; matching tests |
| 5 | (respec 3) The derived branch is eng-7-add-widget | pass | `prepare_impl` :915-919; `test_ready_row_builds` |
| 6 | ready -> in_progress -> needs_review with the tip; a bad tip or another word hands off; models and the override | pass | `on_impl`; `test_ready_row_builds`, `test_bad_tip_and_other_words`, `test_models`, `test_models_override` |
| 7 | (respec 1) A rework row with a pr writes a state line; a reviewed row gets acceptance-test only; tip mismatches are returns | pass | `test_rework_with_pr_and_open_dependency`, `test_reviewed_row_gets_acceptance_only`, `test_tip_mismatches` |
| 8 | APPROVE then PASS; skips; Rework byte for byte; text-only does not bump the count | pass | `bounce`; `test_approve_then_pass`, `test_skips`, `test_request_changes_writes_rework`, `test_text_only_does_not_bump` |
| 9 | (respec 1) Criterion edits; 99 past the list | pass | `apply_criteria`; `test_criterion_edits`, `test_criterion_past_list` |
| 10 | (respec 1) Source and passed tips; delta prompts; text-only delta | pass | `test_impl_defect_then_delta_review`, `test_bouncing_gate_drops_its_own_tip`, `test_text_only_delta` |
| 11 | (respec 2) Multi-bounce | pass | `test_multi_bounce` |
| 12 | (respec 2) Lint failure after Rework; stacked state line; BLOCKER and implementer returns; clean status | pass | `test_lint_failure_after_rework`, `test_blocker_and_stacked`, `test_bad_tip_and_other_words` |
| 13 | (respec 2) Config exception: result error, changed no, no log, free lock | pass | `test_unexpected_config_exception` (config is read before the lock is taken) |
| 14 | Cap and threshold hand off and write nothing | pass | `bounce` :1053-1061; `test_cap_and_threshold`, including the boundary row |
| 15 | A non-integrated dependency hands off; chore budget | pass | `test_rework_with_pr_and_open_dependency`, `test_chore_budget` |
| 16 | Rerun once on a new path; a second failure writes an error line; regex; unique keys | pass | `finish`, `report_path`; `LaunchTest` (the unparsed case now has its own break) |
| 17 | Parallel cap of 2; barrier with no lost write | pass | `run_group`; `test_parallel_cap`, `test_barrier_no_lost_write` |
| 18 | (respec 1) models reader forms | pass | `parse_models`; `test_models_forms` |
| 19 | Model table | pass | `choose_model`; `ModelTableTest` (the acceptance-test row now has its own break) |
| 20 | agent lines, cost sum, headline, log, commit message | pass | `test_stdout_log_and_commit` |
| 21 | Lock taken, held, skipped under DRIVE_PASS, renewed, released | pass | `take_lock`, `release_lock`; `LockTest` (breaks 3-8 of implementer-9 rerun on the shared setUp) |
| 22 | (respec 1) Graph failure; push, no push, failed push; timeout rerun | pass | `test_graph_failure`, `test_push`, `test_no_push`, `test_failed_push`, `test_timeout_reruns` |
| 23 | Usage limit | pass | `finish` :755-761, `run_group` :711-720; `test_usage_limit` |
| 24 | --dry-run | pass | `test_dry_run` |
| 25 | Launch flags and env; Pre-approved line; absolute report path | pass | `command`, `session`; `test_launch_flags` |
| 26 | py_compile and the acceptance suite pass | py_compile: pass (`commands.lint` exit 0). Suite: unverified. The implementer ran `test_run_pass.py` alone (66 OK), and review runs no acceptance tests. | |
| 27 | CHANGELOG entry | pass | Reread against the whole branch diff; every clause holds |
| 28 | No INVARIANTS.md regressions | pass | See below |

## Invariants touched

- **Merging stays gated**: holds. The only `gh` call is `gh pr view` (:617).
- **Rules agree across agents**: holds now. The implementer rework line passes the heading as input
  and leaves the rule to `agents/implementer.md`. The review and acceptance-test lines pass only
  tips, which matches their agents' delta rules. Gate order, skips, models, the Rework format, the
  cap, the threshold, and the transitions match manage.md as the ticket narrows them.
- **No owner answer is lost**: holds. An `answered` board item makes the prescan exit (:589-596).
- **Plugin paths stay portable**: holds. No prompt names a plugin file path.
- **State upgrades are never skipped**: not touched.

## Mutation record

Rework 2 adds and changes no assertion. Its only test change moves setup into `LockTest.setUp`, and
breaks 3-8 in implementer-9 show that each of the five tests still fails on its own assertion. The two
items review-8 found unbacked now have breaks that fail on their own row or case. The code change at
:901/:1302 touches no assertion or tested string. The rest of the unit is still covered by the
implementer-7 record that review-8 checked: no test, and none of the code those breaks ran against,
changed after that record except the two lines above. No item is unmatched. I ran no mutations.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

These carry over from review-8. All are still open and none blocks:

- `run-pass.py:755`: the usage-limit regex runs on the result text of successful sessions too. A
  report summary that quotes the limit message would stop the pass. ENG-154 should require
  `is_error` or a non-zero exit before the match.
- `plan` (:1192-1213) lists implementer launches the chore budget or a `pr` would hold back. It also
  ignores the text-only review model.
- `test_models_override` does not cover a non-text rework. The code returns the override first, so
  the criterion holds.
- The handoff regex is checked only in tests that call `handoff()`.
- `test_launch_flags` does not check the `--plugin-dir` value or the `--mcp-config` pair.
- Stack drift: `eng-151-verdict-py` is at `30fef3e`, past the `980135c` this branch sits on. One of
  those commits lets `criterion: <n>:` carry empty text, which `apply_criteria` would write as
  `- [ ]  (rework N)`. Tech-lead's rebase picks this up.
- Sessions run in their own process groups, so a SIGTERM to the driver leaves them running. This is
  for ENG-154.
- `body.rstrip("\n")` (:1077) drops trailing blank lines. `lock.sh acquire` exit 2 is reported as
  `lock held`. A dry run still fetches. Commit `8c13289`'s subject holds the ticket id, so the squash
  title must not.

## Coverage

- Reviewed: all of `scripts/run-pass.py`, `tests/acceptance/test_run_pass.py` `LockTest` and the
  Rework 2 delta, and the `CHANGELOG.md` entry. Cross-read `agents/implementer.md` Load the task.
  Review-8 covered the rest of the test file in full, and Rework 2 did not change it.
- Lint: `commands.lint` in the review scratch exited 0.
- There is no UI (`commands.preview` is empty), no review bot, and no LSP.
- REPO.md Review checklist: I applied Every diff and Scripts. There is no REPO.md field or state
  format change, and the CHANGELOG entry is present. Engine prompts, Bot, and Hook do not apply.
- Not run: the acceptance tests (review's rule). The ticket's assumptions about how real
  `claude -p --agent` sessions behave remain unverified.

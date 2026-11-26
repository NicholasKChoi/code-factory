# ENG-152 review (8)

Branch `eng-152-run-pass-fast-path`, tip `d904e358db4d8fb5fb8de6064d15f48e1e03fbf3`, stacked on
`eng-151-verdict-py`. Diff `980135c...d904e35` (merge base with the dependency branch):
`scripts/run-pass.py` new, `tests/acceptance/test_run_pass.py` new, `CHANGELOG.md` one entry. Full review
of the whole diff (not delta), plus a check of each Rework 1 Required fix against `ENG-152-review-6.md`.

**Verdict: REQUEST CHANGES**

## Rework 1 Required fixes

All six landed:

- Boundary tests: `test_cap_and_threshold` ENG-3 (reworkCount 2 -> `rework`/3) and
  `PrescanTest.test_rework_at_cap_runs`. The `spec_ready` dependency row ENG-9 is in
  `test_spec_ready_promoted`. The two-session cost and headline case is in
  `test_stdout_log_and_commit` (`cost: 0.75`, both rows in the headline). The self-comparing
  assertion is gone from `test_usage_limit`.
- `release_lock` joins the renew thread before `lock.sh release` (`run-pass.py:1185-1187`).
- The three delta strings are verbatim, and both tests match them (`:1287`, `:1289`, `:1296`).
- Text fixes 8-11 are verbatim: the header `:34-36` (rewrapped), `:264`, `:1043`, `:1253`, the test
  docstring, and the CHANGELOG entry.
- `test_pr_reads` uses the dictated table. `rework_loop_row()` does all three setup steps and returns
  the tip. `ModelTableTest.ROWS` is a 16-row `subTest` table.
- Mutation check rerun: 248 breaks are recorded. I reproduced the record's tree hash from the
  committed change: `git diff --binary 8c13289 d904e35` hashed as `tree-record.sh` hashes it gives
  `147b71eca03ab6a395bfac506e567103185c8cd8`, the same value. So the breaks ran against the code and
  tests now at the tip. Two items still have no break of their own (finding 1).

## Blocking findings

1. `tests/acceptance/test_run_pass.py:1032` and `:811-821` - test - Two items in the checked unit
   have no failing break of their own in `ENG-152-implementer-7.md` Mutation checks:
   - `ModelTableTest.ROWS` row `(("acceptance-test", "high"), {}, ("sonnet", False))`. Entries
     `mt-10-11` and `mt-11` both record the break `model = frontmatter_model(agent)` -> `"opus"`, and
     both record the failure on the `('spec-gate', 'high')` row. No entry records a failure on the
     acceptance-test row.
   - `test_rerun_missing_and_unparsed`, the unparsed case (ENG-2), which the test name claims.
     `rerun-none`, `rerun-same-path`, and `rerun-result` all fail on the first loop pass, ENG-1, the
     missing-report case. No break fails on ENG-2.

   Direction: run and record one break for each item, in a `mutate-ENG-152` scratch.
   - Row 11: at `scripts/run-pass.py:273`, insert `elif agent == "acceptance-test": model = "opus"`
     before the `else`. The spec-gate row still passes. The acceptance-test row gets `("opus", False)`
     where it expects `("sonnet", False)`.
   - Unparsed case: this is the rejected alternative, rerunning only on a missing report. At `:775`,
     make the condition `if not ln.get("retry") and self.limit_hit is None and not
     why.startswith("unparsed"):`. ENG-1 still reruns. ENG-2's first report is `no block` (unparsed),
     so it is no longer rerun, and `len(reports)` for ENG-2 goes from 2 to 1.

   Record each break with the assertion and row that failed.

2. `scripts/run-pass.py:1302` and `:901` - contract (Rules agree across agents) (text) - The
   implementer's rework line gives an instruction, as the review lines did before finding 7 fixed
   them: "Rework pass: fix the Required fixes of the latest section, {heading}". Stage 1 sets a
   re-specced row that has a branch to `rework`, and stage 2 launches the implementer on it in the
   same pass (`spec_pass` :820-821). `latest_rework` then returns the last `## Rework` heading even
   when a `## Re-spec` follows it. So this line tells the implementer to redo the Required fixes it has
   already ticked. `agents/implementer.md:15-20` says the opposite: when the newest section is a
   Re-spec, bring the branch to the rewritten Scope and Acceptance. With no Rework section, the line
   reads "fix the Required fixes of the latest section, (no Rework section; re-spec of started work)".
   The prompt should pass the input and leave the rule to the agent file.

   Replace `:1302` with
   `return [f"Rework: the latest Rework heading is {x['rework']}."]`
   and replace the placeholder at `:901`, `"(no Rework section; re-spec of started work)"`, with
   `"none (a re-spec of started work)"`.

   Facts kept: this is a rework pass, and the latest Rework heading (or that there is none because the
   rework follows a re-spec of started work). Dropped, as the defect: "fix the Required fixes of the
   latest section". No test asserts either string.

3. `tests/acceptance/test_run_pass.py:932-975` (`LockTest`) - convention - `test_lock_held`,
   `test_push`, `test_no_push`, and `test_failed_push` each repeat the same two setup lines,
   `self.row(status="draft")` and `self.reply("spec-gate", READY)`. `test_lock_renewed_and_released`
   also repeats the row line. Per common.md Tests, setup shared by three or more tests goes in a
   fixture. Direction: add `LockTest.setUp` that calls `super().setUp()` and then both lines, as
   `PrescanTest.setUp` (:305-308) does, and delete them from the five tests.
   `test_lock_renewed_and_released` keeps its own `self.reply("spec-gate", {...})`, which replaces the
   table entry (`reply`, :236-237).

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

| # | Criterion (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | Each prescan condition exits 10 and changes nothing; an empty state is drained | pass | `prescan` :576-639; `PrescanTest` (all conditions, plus at-cap and above-cap), `EmptyTest.test_drained` |
| 2 | (respec 1) An unknown status exits 10; a superseded row is not live | pass | :627-633; `test_unknown_status`, `test_superseded_row_is_not_live` |
| 3 | draft READY ends ready; low is linted; a non-integrated dependency ends spec_ready; mechanical gaps run sonnet, an unmarked gap opus, an owner gap hands off | pass | `stage1`, `respec`; `SpecStageTest` |
| 4 | (respec 1) Started work ends rework; spec_ready is promoted; risk drift is a return; review NEEDS_SPEC runs opus | pass | :816, :819-825, :859-861; `test_respecced_started_work_goes_to_rework`, `test_spec_ready_promoted` (ENG-9 negative case), `test_risk_drift_hands_off`, `test_needs_spec_from_review_on_opus` |
| 5 | (respec 3) The derived branch is eng-7-add-widget | pass | `prepare_impl` :915-919; `test_ready_row_builds` |
| 6 | ready -> in_progress at launch -> needs_review with the tip; bad tip and other words hand off; models and the override | pass (the override is tested on high and standard but not on a rework; see notes) | `on_impl`; `test_ready_row_builds`, `test_bad_tip_and_other_words`, `test_models`, `test_models_override` |
| 7 | (respec 1) A rework row with a pr writes a state line; a reviewed row gets acceptance-test only; tip mismatches are returns | pass | `test_rework_with_pr_and_open_dependency`, `test_reviewed_row_gets_acceptance_only`, `test_tip_mismatches` |
| 8 | APPROVE then PASS ends tested; skips; Rework byte for byte, Source, bump; text-only does not bump; lint passes | pass | `bounce`; `test_approve_then_pass`, `test_skips`, `test_request_changes_writes_rework` (status `rework` needs the driver's real ticket-lint run to pass), `test_text_only_does_not_bump` |
| 9 | (respec 1) Criterion edits; 99 past the list | pass | `apply_criteria`; `test_criterion_edits`, `test_criterion_past_list` |
| 10 | (respec 1) Source and passed tips; delta prompts; text-only delta | pass | `test_impl_defect_then_delta_review`, `test_bouncing_gate_drops_its_own_tip`, `test_text_only_delta` |
| 11 | (respec 2) Multi-bounce | pass | `test_multi_bounce` |
| 12 | (respec 2) Lint failure after Rework; stacked state line; BLOCKER and implementer returns; clean status | pass | `test_lint_failure_after_rework`, `test_blocker_and_stacked`, `test_bad_tip_and_other_words` |
| 13 | (respec 2) Config exception: result error, changed no, no log, free lock | pass | `test_unexpected_config_exception`. The lock and commit parts cannot fail on this path, because config is read before the lock and before any write. `test_graph_failure` shows the lock is free after an exception. |
| 14 | Cap and threshold hand off and write nothing | pass | `bounce` :1053-1061; `test_cap_and_threshold`, including the boundary row |
| 15 | A non-integrated dependency hands off; chore budget | pass | `test_rework_with_pr_and_open_dependency`, `test_chore_budget` |
| 16 | Rerun once with a new path; a second failure writes an error line; regex; unique keys | pass (the regex is checked only where a test reads the handoff; see notes) | `finish`, `report_path`; `LaunchTest`; `handoff()` helper |
| 17 | Parallel cap of 2; barrier with no lost write | pass | `run_group`; `test_parallel_cap`, `test_barrier_no_lost_write` |
| 18 | (respec 1) models reader forms | pass | `parse_models`; `test_models_forms` |
| 19 | Model table | pass in code; one row has no recorded break (finding 1) | `choose_model`; `ModelTableTest` |
| 20 | agent lines, cost sum, headline, log, commit message | pass | `test_stdout_log_and_commit` (two sessions, 0.5 + 0.25) |
| 21 | Lock taken, held, skipped under DRIVE_PASS, renewed, released | pass | `take_lock`, `release_lock` (now joins); `LockTest` |
| 22 | (respec 1) Graph failure; push, no push, failed push; timeout rerun | pass | `test_graph_failure`, `test_push`, `test_no_push`, `test_failed_push`, `test_timeout_reruns` |
| 23 | Usage limit | pass | `finish` :755-761, `run_group` :711-720; `test_usage_limit` |
| 24 | --dry-run | pass (plan accuracy: see notes) | `test_dry_run` |
| 25 | Launch flags and env; Pre-approved line; absolute report path | pass (see notes on the fallback flag values) | `command`, `session`; `test_launch_flags` |
| 26 | py_compile and the acceptance suite pass | py_compile pass (I ran `commands.lint`). Suite unverified: the implementer ran `test_run_pass.py` alone (66 OK), and review runs no acceptance tests | |
| 27 | CHANGELOG entry | pass | Reread against the diff; every clause holds |
| 28 | No INVARIANTS.md regressions | fail | Rules agree across agents (finding 2) |

## Invariants touched

- **Merging stays gated**: holds. The only `gh` call is `gh pr view`. Nothing opens, un-drafts, or
  merges a PR.
- **Rules agree across agents**: does not hold. The implementer rework line contradicts
  `agents/implementer.md` after a re-spec of started work (finding 2). The review and acceptance-test
  lines now pass only the tip, matching `agents/review.md` Delta mode and
  `agents/acceptance-test.md:45-48`. Gate order, skips, models, Rework format, cap, threshold, and
  transitions match manage.md as the ticket narrows them.
- **No owner answer is lost**: holds. An `answered` board item exits the prescan (:589-596).
- **Plugin paths stay portable**: holds. No launch prompt names a plugin file, and `PLUGIN_ROOT` is
  derived from the script path.
- **State upgrades are never skipped**: not touched. No REPO.md field or state format changes.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/run-pass.py:755` - this is the review-6 note again, and it matters more in this repo. The
  usage-limit regex runs on every session's `result` text, including successful ones. `drive-loop.sh`
  calls `limit_reset` only when `$result != ok` (`:470`). A gate's closing summary in this repo can
  quote the message: reviews of drive-loop, ENG-154, and this script all would. When it does, the
  driver throws away a valid verdict, stops the pass with `result: error` `reason: usage-limit`, and
  hands off the row. Scope 11 says "a session whose JSON `result` text matches", so the code follows
  the spec. Consider having ENG-154's spec require `is_error` or a non-zero exit before the match.
- `scripts/run-pass.py:1192-1213` (`plan`) - the plan lists implementer launches that stage 2 would
  not make: a `rework` row with a `pr`, and a Chore or Docs row the chore budget holds. Its review
  model ignores the text-only delta rule (it prints `opus` where the launch would use `sonnet`).
  Scope 1 asks for the launches the group "would make". This only matters if a later ticket reads
  the plan.
- Criterion 6 says `models: {implementer: haiku}` wins over each case, but `test_models_override`
  does not cover a non-text rework. The code returns the override before the rework rule (:275-277),
  so it holds. This gap is left for acceptance-test.
- Criterion 16: the handoff-line regex and the unique-key check run only in tests that call
  `handoff()`. Many tests write a handoff and never read it (for example `test_ready_standard_row`,
  `test_skips`, `test_models`). `write_handoff` builds every line the same way, so this holds by
  construction. `run_driver` could call `self.handoff()` after each run.
- `test_launch_flags` checks that `--plugin-dir` and `--strict-mcp-config` are present, but not the
  `--plugin-dir` value or the `--mcp-config '{"mcpServers":{}}'` pair.
- Stack drift: `eng-151-verdict-py` is now at `2e836a0`, three commits past the `980135c` this branch
  sits on. One of them makes `verdict.py` accept an empty `criterion: <n>:` text, which
  `apply_criteria` would write as `- [ ]  (rework N)`. Tech-lead's rebase picks this up. ENG-151's
  review owns the change.
- `run-pass.py:678-679` - sessions start in their own process group, so a SIGTERM to run-pass.py
  itself (for example a drive-loop timeout) leaves them running. ENG-154 should handle this when it
  wires the driver in.
- Carried over from review-6 and still open: `body.rstrip("\n")` (:1077) drops the ticket's trailing
  blank lines; `lock.sh acquire` exit 2 is reported as `lock held`; the dry run still runs `git fetch`
  in the code repo; commit `8c13289`'s subject holds the ticket id, so tech-lead's squash title must not.
- The STUB in the tests runs `git add -A` (:60) in the test's temp code checkout. The CLAUDE.md ban is
  about the sandbox's dotfile mounts in the real repo, which a temp scratch does not have, so this is
  harmless.

## Coverage

- Reviewed in full: `scripts/run-pass.py` (1357 lines), `tests/acceptance/test_run_pass.py`
  (1048 lines), and the `CHANGELOG.md` entry. Also read the delta `8c13289..d904e35`.
- Cross-read: `commands/manage.md` Files, Graph, Gate order, Rework in place, Re-spec route, Cap, Risk
  and model choice; `agents/implementer.md` Load the task; `agents/acceptance-test.md:38-48`; agent
  frontmatter models; `scripts/verdict.py` keys and cross-field rules; `scripts/lock.sh` acquire
  exits; `scripts/drive-loop.sh` `limit_reset` and its caller; `scripts/tree-record.sh`;
  `tests/acceptance/fixture.py` env.
- Mutation record: I checked every test, table row, and claimed case against
  `ENG-152-implementer-7.md` (the newest report, covering the whole file). Gaps are in finding 1.
  I ran no mutations.
- Lint: `commands.lint` run in the scratch exited 0.
- No UI (`commands.preview` is empty), so no inspection ran. There is no review bot, and LSP is not
  available.
- REPO.md Review checklist: I applied Every diff and Scripts. There is no REPO.md field or state
  format change, so no migration is needed, and the CHANGELOG entry is present. Engine prompts, Bot,
  and Hook do not apply.
- Not run: the acceptance tests (review's rule). Not verified by any run: the ticket's unverified
  assumptions about real `claude -p --agent` behavior.

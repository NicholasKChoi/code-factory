# ENG-152 review (6)

Branch `eng-152-run-pass-fast-path`, tip `8c13289cf2359fb5bdb7c05d2db327399b5becad`, reviewed as its own
commit over the ENG-151 commit `980135c` (diff `980135c..8c13289`: `scripts/run-pass.py` new,
`tests/acceptance/test_run_pass.py` new, `CHANGELOG.md` one entry). Full review (not delta).

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_run_pass.py` (whole file) - test - The implementer's mutation record has 7
   caught breaks. The checked unit is 67 added tests (plus their subtests and table rows in
   `test_side_states`, `test_bad_tip_and_other_words`, `test_models_forms`, `ModelTableTest.test_table`).
   Every other test and assertion has no failing break on record. `ENG-152-implementer-5.md` Mutation
   checks is the only implementer report. Covered: scheduler cap, in-flight error handoff, lock renewal,
   text-only bump, owner gap, stage-3 stacked check, bouncing gate's own tip. With no recorded break,
   none of these can be shown to fail: the prescan cases, stage-1 transitions, re-spec models, risk
   drift, branch naming, implementer words, the model override, the rework-on-PR and chore-budget
   handoffs, the Rework writer (byte-for-byte section, criterion edits, past-list), cap and threshold,
   the delta tips, multi-bounce, lint-after-Rework, graph failure, rerun paths, barrier, stdout/log/commit,
   launch flags, timeout, usage limit, dry run, lock held, push/no push/failed push, the models reader
   forms, the config exception, and each model-table row. Direction: run a break for each test, row, and
   assertion in a `mutate-ENG-152` scratch (common.md Tests). Where a choice is named, use the rejected
   alternative: `>=` for `>` at the cap checks, `>` for `>=` at the threshold and the chore budget,
   promoting `spec_ready` without the dependency check, the last session's cost instead of the sum.
   Record each break and the assertion that failed. Delete any assertion no break fails.

2. `tests/acceptance/test_run_pass.py:671-683` (`test_cap_and_threshold`) and `:375-377`
   (`test_rework_above_cap`) - test - Neither cap check is tested at its boundary. The `>=`-for-`>`
   inversion passes both tests:
   - `scripts/run-pass.py:1053`: changing `count + 1 > self.cfg["reworkCap"]` to `>=` still hands off
     ENG-1 (reworkCount 3, cap 3). It would also hand off every task's last allowed rework.
   - `scripts/run-pass.py:635`: changing `cnt > self.cfg["reworkCap"]` to `>=` still refuses
     reworkCount 4. It would also refuse a `rework` row at reworkCount == cap, which the manager runs.

   Direction:
   - In `test_cap_and_threshold`, add a row at `reworkCount="2"` (cap 3, no prior Rework section,
     `respecThreshold` high enough). REQUEST_CHANGES must write `## Rework 1` and set `reworkCount` 2 -> 3,
     status `rework`. It fails on the `>=` break at :1053.
   - Add a prescan row `status="rework", reworkCount="3"` (cap 3) that must not be refused (`pick: run
     (driver)` in stderr). It fails on the `>=` break at :635.

3. `tests/acceptance/test_run_pass.py:476-481` (`test_spec_ready_promoted`) - test - The criterion's
   named condition is "whose dependency is now `integrated`". No test has a `spec_ready` row outside the
   checked set whose dependency is not integrated. `test_ready_with_open_dependency_stays_spec_ready`
   only covers a row stage 1 just checked, which the promote loop skips. So dropping
   `self.deps_integrated(r, rows)` at `scripts/run-pass.py:815` passes every test. Direction: in
   `test_spec_ready_promoted`, add a second row `ENG-9` `status="spec_ready", dependsOn="ENG-2"` with
   ENG-2 `in_review`. Assert ENG-9 is `spec_ready` before and after the run, and that no `set ENG-9 ready`
   line appears. It fails when the dependency check at :815 is removed (`spec_ready` -> `ready`).

4. `tests/acceptance/test_run_pass.py:853-870` (`test_stdout_log_and_commit`) - test - The criterion
   says "`cost:` is their sum" and "`headline:` lists each moved row". The test runs one session and
   moves one row, so a cost that keeps only the last session's value, or a headline that holds only the
   last row, passes. Direction: use two `needs_review` rows, review costs `0.5` (ENG-7) and `0.25`
   (ENG-8), both REQUEST_CHANGES. Assert `cost: 0.75` and `headline: ENG-7 rework (review); ENG-8 rework
   (review)`, with one `agent:` line each. It fails if `self.cost += cost` at `scripts/run-pass.py:750`
   becomes `self.cost = cost` (0.25 or 0.5 instead of 0.75). It also fails if `headline()` at :1094-1101
   returns only the last move.

5. `tests/acceptance/test_run_pass.py:912` - test - `self.assertTrue(all(c["start"] <=
   self.calls()[0]["end"] for c in self.calls()))` cannot fail. The line above has already asserted
   that `calls()` is exactly `[ENG-2]`, so the check compares one record with itself. Direction: delete
   the assertion. The id assertion at :911 is the evidence that no launch started after the limit.

6. `scripts/run-pass.py:1182-1186` (`release_lock`) - concurrency - `renew_stop.set()` does not wait
   for the renew thread. A `lock.sh renew` already running loads the lock before `lock.sh release`
   removes it, then saves it back through `os.replace` (`scripts/lock.sh:263-271`, `save`). That
   re-creates the lock after release.
   - Owner `run-pass-<pid>`: the lock blocks every manager and drive loop until the lease lapses.
   - Owner `CLAUDE_CODE_SESSION_ID` (the driver run from a session): the hooks module renews that
     session's locks every 10 s, so the project stays locked for the rest of that session.

   Direction: after `self.renew_stop.set()`, call `self.renew_thread.join()` before `lock.sh release`.

7. `scripts/run-pass.py:1282-1297` (`_review_inputs`, `_acceptance_inputs`) - contract (Rules agree
   across agents) - The delta lines restate each agent's delta rule narrower than the agent file says.
   - Review: "check only the change since that tip" drops `agents/review.md` Delta mode's whole-branch
     test-file check and its re-check of dictated tests.
   - Text-only: "check only that each Required fix landed, in the change since that tip" drops
     "verbatim and the change touches nothing else".
   - Acceptance-test: the line drops `agents/acceptance-test.md:45-48` "or behavior that changed since
     that tip".

   A launch prompt directs the agent, so these lines would narrow the gates. Direction: pass the tip
   only and leave the rule to the agent file. Replace the three strings with:
   - `f"Delta mode: the tip you last approved is {x['delta']}."` (review, passed)
   - `f"Delta mode: the tip you bounced is {x['delta']} (a text-only rework)."` (review, bounced)
   - `f"Rework: the tip you last passed is {x['delta']}."` (acceptance-test)

   `test_impl_defect_then_delta_review` and `test_text_only_delta` match on `Delta mode: you passed tip`
   and `you bounced tip`. Update them to the new strings.

8. `scripts/run-pass.py:33-35` (header) - contract (text) - "A missing or malformed field the driver
   needs: exit 10 `reason: config <field>` (host and repo are needed only for a gh call, branchPrefix
   only to name a branch)". The code (`prepare_impl`, :911-913) does not exit with `reason: config
   branchPrefix` when branchPrefix is missing. It writes an `error` handoff item for that row (why
   `config branchPrefix`) and the pass goes on. Replace with: "A missing or malformed field the driver
   needs: exit 10 `reason: config <field>` (host and repo are needed only for a gh call; branchPrefix
   only to name a branch, and a missing one is an `error` handoff item for that row)". Facts kept:
   exit 10 `reason: config <field>`; host and repo only for a gh call; branchPrefix only to name a branch.

9. `scripts/run-pass.py:263`, `:1042`, `:1251` - convention (text) - Pointers into the ticket in shipped
   code (common.md Shipped-artifact hygiene): "Scope 6 model table.", "Driver-written Rework (Scope
   10), then rework.", "(Scope 14)".
   - :263: replace `"""Scope 6 model table. rework_text: ...` with `"""Model for one launch (manage.md
     Risk and model choice). rework_text: ...` (rest of the docstring unchanged).
   - :1042: replace with `"""Writes the Rework section from the gate's Required fixes, then sets
     rework."""`
   - :1251: replace the comment with `# noqa: BLE001 - every uncaught exception ends here`.

   Facts kept: the model-table role, Rework then rework, every uncaught exception ends here.

10. `tests/acceptance/test_run_pass.py:1` - convention (text) - The docstring holds the ticket id
    "(ENG-152)". Replace with `"""Acceptance cases for scripts/run-pass.py, on a scratch factory with a
    stub claude."""`.

11. `CHANGELOG.md` (the new run-pass entry, last sentence) - convention (text) - "Nothing calls it yet
    (M4)." puts a milestone id in a shipped file. Replace with "Nothing calls it yet." Every other fact
    in the entry stays.

12. `tests/acceptance/test_run_pass.py:332-345` - convention - `test_undrafted_pr`, `test_merged_pr`,
    and `test_failing_gh_read` differ only in the `stub_gh` arguments and the expected reason. Make them
    one table test, `test_pr_reads`, over `[({"stdout": '{"isDraft":false,"state":"OPEN"}'}, "PR #12"),
    ({"stdout": '{"isDraft":true,"state":"MERGED"}'}, "PR #12"), ({"code": 1}, "read failed")]` with
    `subTest`, setting the checkpoint once.

13. `tests/acceptance/test_run_pass.py:686-690, 701-705, 713-716, 726-730` - convention - Four tests
    repeat the same setup: `project_md(reworkCap="9", respecThreshold="9")`, `built_row()`, and
    `reply("implementer", {"report": NEEDS_REVIEW, "commit": True})`. Move it into a `ReviewStageTest`
    helper, `rework_loop_row()`, that does all three and returns the tip.

14. `tests/acceptance/test_run_pass.py:1018-1036` (`ModelTableTest.test_table`) - convention - Sixteen
    assertions that differ only in input and expected value. Make them a table: a list of `(args,
    kwargs, expected)` rows looped with `subTest`, so each row is named and mutation-checked as a row.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

| # | Criterion (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | Each prescan condition exits 10, nothing changed; empty state drained | pass (code and tests); cap boundary untested (finding 2) | `prescan` :575-638; `PrescanTest`, `EmptyTest.test_drained` |
| 2 | (respec 1) unknown status exits 10; superseded not live | pass | :626-632; `test_unknown_status`, `test_superseded_row_is_not_live` |
| 3 | draft READY -> ready; low linted; non-integrated dep spec_ready; mechanical sonnet / unmarked opus / owner handoff | pass | stage1, `respec`; `SpecStageTest` |
| 4 | (respec 1) started work -> rework; spec_ready promoted; risk drift return; review NEEDS_SPEC opus | pass in code; the promotion test cannot fail on the dependency check (finding 3) | :818-825, :814-816, :858-860 |
| 5 | (respec 3) derived branch eng-7-add-widget | pass | `prepare_impl` :914-918; `test_ready_row_builds` |
| 6 | ready -> in_progress at launch -> needs_review with tip; bad tip / bounced handoff; models and override | pass (the override is tested on high and standard, not on a rework) | `on_impl`; `test_ready_row_builds`, `test_bad_tip_and_other_words`, `test_models*` |
| 7 | (respec 1) rework with pr state line; reviewed -> acceptance only; tip mismatches return | pass | `test_rework_with_pr_and_open_dependency`, `test_reviewed_row_gets_acceptance_only`, `test_tip_mismatches` |
| 8 | APPROVE+PASS tested; skips; Rework byte-for-byte, Source, bump; text-only no bump; lint passes | pass | `bounce`; `test_request_changes_writes_rework`, `test_text_only_does_not_bump`, `test_skips` |
| 9 | (respec 1) criterion edits; 99 past list | pass | `apply_criteria`; `test_criterion_edits`, `test_criterion_past_list` |
| 10 | (respec 1) Source/passed tips; delta prompts; text-only delta | pass (prompt wording: finding 7) | `test_impl_defect_then_delta_review`, `test_text_only_delta` |
| 11 | (respec 2) multi-bounce | pass | `test_multi_bounce` |
| 12 | (respec 2) lint failure after Rework; stacked state line; BLOCKER and implementer returns; clean status | pass | `test_lint_failure_after_rework`, `test_blocker_and_stacked`, `test_bad_tip_and_other_words` |
| 13 | (respec 2) config exception -> result error, changed no, no log, free lock | pass (the lock assertion cannot fail here: config is read before the lock; note) | `test_unexpected_config_exception` |
| 14 | cap and threshold hand off, nothing written | pass in code; cap boundary untested (finding 2) | `bounce` :1052-1060 |
| 15 | non-integrated dependency handoff; chore budget | pass | `test_rework_with_pr_and_open_dependency`, `test_chore_budget` |
| 16 | rerun once with new path; second failure error line; regex; unique keys | pass | `finish`, `report_path`; `LaunchTest` |
| 17 | parallel cap 2; barrier no lost write | pass | `run_group`; `test_parallel_cap`, `test_barrier_no_lost_write` |
| 18 | (respec 1) models reader forms | pass | `parse_models`; `test_models_forms` |
| 19 | model table | pass (test form: finding 14) | `choose_model`; `ModelTableTest` |
| 20 | agent lines, cost sum, headline, log, commit message | fail (test) | the code sums, but no test can tell a sum from the last value (finding 4) |
| 21 | lock taken / held / DRIVE_PASS / renewed | pass; release race (finding 6) | `take_lock`; `LockTest` |
| 22 | (respec 1) graph failure; push / no push / failed push; timeout rerun | pass | `test_graph_failure`, `test_push`, `test_no_push`, `test_failed_push`, `test_timeout_reruns` |
| 23 | usage limit | pass (dead assertion: finding 5) | `finish` :754-760, `run_group`; `test_usage_limit` |
| 24 | --dry-run | pass | `test_dry_run` |
| 25 | launch flags and env; Pre-approved line; absolute report path | pass | `command`, `session`; `test_launch_flags` |
| 26 | py_compile and acceptance suite pass | py_compile pass (lint run here); suite unverified: the implementer's 773-OK run was before the last test was added, `test_run_pass` 67 OK; review runs no acceptance tests | |
| 27 | CHANGELOG entry | pass (hygiene fix: finding 11) | |
| 28 | No INVARIANTS.md regressions | fail | Rules agree across agents (finding 7) |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. The only `gh` call is `gh pr view`. Nothing opens,
  un-drafts, or merges a PR.
- **Rules agree across agents** (named by the ticket for the driver): does not hold. The launch-prompt
  delta lines restate review's and acceptance-test's delta rules narrower (finding 7). Gate order,
  skips, models, Rework format, cap, and transitions otherwise match manage.md as the ticket narrows
  them.
- **No owner answer is lost**: holds. An `answered` board item is a prescan exit (:588-595).
- **Plugin paths stay portable**: holds. No launch prompt names a plugin file, and the plugin root comes
  from the script path.
- **State upgrades are never skipped**: not touched (no REPO.md field or state format change).

## Bot reconciliation

No `reviewBot` block in REPO.md; section skipped.

## Non-blocking notes

- `scripts/run-pass.py:754` - the usage-limit regex runs on every session's `result` text, including a
  successful session. `drive-loop.sh:470` calls `limit_reset` only when the pass failed. A gate whose
  final message happens to say "hit your ... limit" would have its verdict discarded and stop the pass.
  Consider requiring `is_error` or a non-zero exit before the match.
- `scripts/run-pass.py:1076-1081` - `body.rstrip("\n")` drops trailing blank lines of the ticket before
  the new section. The test asserts against `before.rstrip("\n")`, so this is not caught. Harmless for
  ticket-lint-clean tickets.
- `scripts/run-pass.py:737` - the launch line is `launch <agent> <id> (<model>, REPO.md models)` on an
  override. The design's Log lines give `(<model>)`, and manage.md asks for the `(REPO.md models)`
  marker. Fine, but ENG-154/155 readers should match on the prefix.
- `scripts/run-pass.py:1236-1242` - after a usage limit the later stages are not planned, so rows that
  stage 2 or 3 would have launched get no `usage-limit` item. Their status still says what to do.
- `scripts/run-pass.py:1167-1170` - any non-zero `lock.sh acquire` exit, such as exit 2 (no owner),
  reports as `lock held: <line>`.
- `tests/acceptance/test_run_pass.py:479, 515, 536, 545` repeat the `blocked` report literal that
  `BLOCKED` (:83) already holds.
- `test_unexpected_config_exception` asserts a free lock, but the config read runs before the lock is
  taken. `test_graph_failure` is the real evidence for "free after an exception".
- `--dry-run` still runs `git fetch` in the code repo (header and implementer report both say so).
  Scope 1 says "writes nothing" of the state dir.
- Commit message `feat: ... (ENG-152)` holds a ticket id. Tech-lead's squash title replaces it, so
  that title must not carry it.

## Coverage

- Reviewed: `scripts/run-pass.py` (all 1357 lines), `tests/acceptance/test_run_pass.py` (all),
  `CHANGELOG.md` entry. Cross-read: `scripts/lock.sh` (acquire, renew, release, save), `scripts/push.sh`
  header, `scripts/verdict.py` header and WORDS at `980135c`, `bot/board.py` list, `scripts/next.sh`
  header and tag rule, `scripts/drive-loop.sh` limit_reset, `commands/manage.md` Files, Graph, Gate
  order, Rework in place, Re-spec route, Cap, Risk and model choice, `agents/acceptance-test.md` Load,
  agent frontmatter models, `design/M4.md` Log lines and Handoff file.
- Lint (`commands.lint`) run in the scratch: clean.
- No UI (`commands.preview` empty): no inspection. No review bot. LSP not available.
- REPO.md Review checklist: Every diff and Scripts sections applied. No REPO.md field or state format
  change, so no migration is needed. The CHANGELOG entry is present. Engine prompts, Bot, and Hook
  sections are not touched.
- Not run: acceptance tests (review's rule). Not verified by run: the unverified assumptions on real
  `claude -p --agent` behavior.

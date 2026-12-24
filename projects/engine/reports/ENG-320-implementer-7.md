# ENG-320 implementer report 7

- Ticket: ENG-320 (Bug, high risk), first pass
- Branch: `eng-320-rebase-awaiting-merge-failed`
- Tip: `619896b1ffbcaf181c75af22ea1801d79315aff0` (one commit on `origin/main` 37c86046)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-320-rebase-awaiting-merge-failed`
- Own-commit check: skipped. The checkout did not exist before the `checkout.py task` call.

## Files touched

- `scripts/reconcile.py`: before any write, reads `declines.latest` for each open tracked PR reading DIRTY or BEHIND (an OSError is exit 2). The `behind` selection now also takes an `awaiting_merge` row whose latest decline is `merge-failed`. Header step 0.5 updated.
- `scripts/rebase.py`: the fork-form graph check lists `branch status pr`. It passes `in_review`, or `awaiting_merge` when `merge_failed(pr)` holds: a bare PR number whose `declines.latest` class is `merge-failed`. Any exception there is a refusal. The header's step 3 fork-form statement and the refusal statement are rewritten.
- `agents/rebase.md`: in base-behind-mismatch, the refusal now names the `merge-failed` exception.
- `references/manage/merge.md`: the Accepted cost example "an `awaiting_merge` PR that stays `DIRTY`" is replaced.
- `tests/acceptance/test_reconcile.py`: `selected` gains `draft`; three new BehindTest tests.
- `tests/acceptance/test_rebase.py`: changes in ForkCase, ForkTest, CallerTest and the header test, listed below.
  - ForkCase gains `pr`, `declines`, `run_log` and `merge_failed`.
  - The ForkTest status test is renamed and gains two rows.
  - The CallerTest refusal test gains seven rows.
  - One new CallerTest test covers the push route and the conflict route.
  - The header-equality test leaves out `PORT_ONLY_STATEMENTS`.
- `tests/acceptance/models/rebase.json`: five new inputs and transitions. `fork-merge-failed` is `impls: ["py"]`; the four `refuse-awaiting-*` refusals run on both impls. The model stays total.
- `tests/acceptance/test_rebase_model.py`: `awaiting_f` helper, the five inputs, and a docstring clause.

## Tests run

- `test_reconcile.py`: 26 tests, OK. They encode the rule that an `awaiting_merge` row is selected only while its latest decline is `merge-failed`. That excludes another class, a later decline of another class, another PR's decline, a decline cleared by `(merged)` or `(closed)`, a CLEAN PR, and a PR the dedupe blocks. A row that step 3 moves to `awaiting_merge` in the same call is judged by its new status. `in_review` is selected whatever its decline; `draft` and `tested` are not.
- `test_rebase.py`: 47 tests, OK. They encode the fork-form status rule and refusals, and the push and conflict routes for a merge-failed `awaiting_merge` row.
  - Every refusal is exit 4 with `action: needs-you`, nothing pushed and `checkpoint.json` unchanged.
  - Push route: `pushed` line, `action: resync B`, head recorded.
  - Conflict route: exit 3, `action: rebase-agent one-pr B`, nothing pushed.
  - The header-equality test still compares everything except the two rewritten statements.
- `test_rebase_model.py`: 135 tests, OK, none skipped.
- Neighbouring acceptance files, run one at a time: `test_rebases.py`, `test_plugin_callers.py`, `test_automerge.py`, `test_run_pass.py`, all OK.
- I did not run the whole acceptance suite; that run belongs to acceptance-test.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK, 66 skipped (discord.py not installed; REPO.md Tooling gaps).
- I added or edited no acceptance spec beyond the `tests/acceptance` files above. `commands.acceptanceSetup` is empty, and each file ran on its own with `python3 -m unittest discover -s tests/acceptance -p <file>`.

## Pre-existing tests edited

- `test_rebase.py:ForkTest.test_only_an_in_review_row_of_any_milestone_reading_dirty_or_behind_is_pushed`
  - Renamed to `test_only_an_in_review_or_merge_failed_awaiting_merge_row_of_any_milestone_reading_dirty_or_behind_is_pushed`.
  - Gains the rows `awaiting_merge merge-failed` (pushed) and `awaiting_merge merge-failed CLEAN` (refused).
  - Existing rows are unchanged.
  - Rule: Scope Tests line, keep the no-decline case and add the merge-failed case.
- `test_rebase.py:CallerTest.test_behind_caller_sends_each_refusal_to_needs_you_and_pushes_nothing`
  - Gains seven rows: no decline, another class, merge-failed then another class, merge-failed cleared, a pr cell that is not a bare number, unreadable decline files, and `draft` with merge-failed.
  - The existing `awaiting_merge` row (empty pr cell, no decline) is unchanged.
  - Rule: Scope Tests line and criterion 4.
- `test_rebase.py:PortTest.test_the_header_is_the_shell_header_with_the_name_changed`
  - Each `PORT_ONLY_STATEMENTS` pair must appear exactly once on its side and is replaced by a placeholder on both sides. Then the full texts are compared.
  - Rule: Scope Header-equality test line, criterion 8.
- `test_reconcile.py:BehindTest.selected`: gains a `draft` keyword that defaults to the old value (True). `test_selection` is unchanged.
- `test_rebase.py:ForkCase.standalone`: gains `pr` (default `""`, as before) and `declines` (default none). Callers that pass neither behave as before.
- `models/rebase.json` / `test_rebase_model.py`: additions only. No existing transition's expected value changed.

## Doc claims

- `scripts/reconcile.py` header: "`behind #<pr> <branch>` for each open tracked PR reading DIRTY or BEHIND whose row is in_review, or is awaiting_merge with a latest decline (declines.latest, read before any write) of class merge-failed, unless the dedupe blocks it"
  - Source: `reconcile.py:run`. The `stale` and `merge_failed` sets are computed after `read_prs` and before step 1's first `graph_sh`; then comes the 0.5 selection condition.
- `scripts/reconcile.py` header: "Merge-failed comes only from Auto-merge's own merge attempt (`merge.py run`), so it marks a PR Auto-merge chose to merge"
  - Source: `scripts/merge.py:Run.declined` and `Run.main` print `declined #<pr> merge-failed`. `references/manage/prs.md:116,130` logs that class through `merge.py decline` only for exit 3 of `merge.py run`.
- `scripts/reconcile.py` header: "an awaiting_merge row with any other latest decline, none, or one a `resolved:` line cleared is not selected."
  - Source: `declines.py:latest` (a resolved line resets it to None) and the `== "merge-failed"` test.
- `scripts/reconcile.py` header: "A run log that cannot be read for that decline is exit 2 before any write."
  - Source: `except OSError: raise Usage` placed before step 1. `Usage` exits 2 in `main`.
- `scripts/rebase.py` header step 3: "`graph.py <project-dir>/TASK-GRAPH.md list branch status pr` has exactly one row whose branch is <child>, whatever its milestone (a graph that cannot be read is exit 1), and it has status `in_review`, or status `awaiting_merge` with a `pr` cell that is a bare PR number whose latest decline (declines.py latest) is class `merge-failed`, the decline only Auto-merge's own merge attempt logs (no decline, another class, one cleared by a later `resolved:` line, or decline files that cannot be read fail it)"
  - Source: `rebase.py:check_graph` and `Rebase.merge_failed`, which uses the regex `[1-9][0-9]*` and maps any exception to False.
- `scripts/rebase.py` header Stdout: "its graph rows are not exactly one row that passes the status rule of step 3 (an `awaiting_merge` row whose latest decline is not `merge-failed` included)"
  - Source: `check_graph` sets `self.refused = True` on both refusal paths.
- `agents/rebase.md`: "its graph row is neither `in_review` nor an `awaiting_merge` row whose PR's latest decline is `merge-failed` (an Auto-merge attempt that failed; any other `awaiting_merge` row is a human's, and its force push cannot be undone)"
  - Source: `rebase.py:check_graph`.
- `references/manage/merge.md`: "a `merge-failed` PR whose base-behind rebase keeps failing"
  - Source: `declines.py:prints`. `merge-failed` is outside HEADED, so the same class never logs again. `reconcile.py:blocked` keeps a failed `behind:` result from being re-selected at the same base tip, so the PR stays DIRTY.
- `tests/acceptance/test_rebase.py` comment on `PORT_ONLY_STATEMENTS`: "the fork-form status rule, which only rebase.py widens to a merge-failed awaiting_merge row, so the header-equality test leaves these statements out on both sides"
  - Source: the test loop below it.

## Pinned outputs

None. No test pins an engine-returned value.

## Bug regression at base

- Base: `origin/main` 37c8604617601759775e2c8d8e1435bf4ef5ad71, in the scratch `regress-ENG-320`, since removed.
- Command, from `tests/acceptance` with the branch's `test_reconcile.py` and `test_rebase.py` copied in: `python3 -m unittest test_reconcile.BehindTest.test_an_awaiting_merge_row_is_selected_only_while_its_latest_decline_is_merge_failed test_reconcile.BehindTest.test_a_row_moved_to_awaiting_merge_in_the_same_call_is_selected_on_a_merge_failed_decline test_rebase.CallerTest.test_behind_caller_routes_a_merge_failed_awaiting_merge_row_like_an_in_review_one test_rebase.ForkTest.test_only_an_in_review_or_merge_failed_awaiting_merge_row_of_any_milestone_reading_dirty_or_behind_is_pushed`
- Result: 6 failures.
  - `test_reconcile.py:442` `False != True` on the rows `[merge-failed DIRTY]` and `[merge-failed BEHIND]`.
  - `test_reconcile.py:446` `False is not true`.
  - `test_rebase.py:755` `4 != 0 : base-mismatch B: graph row status is 'awaiting_merge', not in_review`.
  - `test_rebase.py:533` with the same cause, for both milestones on the row `awaiting_merge merge-failed`.
- Model test at the base, with the branch's `test_rebase_model.py` and `rebase.json` copied in: `python3 -m unittest test_rebase_model.RebaseModel.test_py_fork_merge_failed` fails with `4 != 0 : exit code`.

## Mutation checks

All breaks ran in the scratch `mutate-ENG-320`, created with `checkout.py scratch "$PROJECT_DIR" mutate-ENG-320 eng-320-rebase-awaiting-merge-failed eng-320-rebase-awaiting-merge-failed` and since removed.

- Scratch contents: the task checkout had no uncommitted changes, so the scratch held exactly the branch tip and needed no copy-in commit.
- Provisioning: none needed (stdlib only, no codegen). A baseline run of BehindTest, ForkTest, CallerTest and PortTest in the scratch passed (39 tests).
- Driver: `/tmp/implementer-ENG-320/mutate.py`. It applies each break, runs the named tests, and prints the failing test-file lines. It resets with `git checkout -- <file>` and checks `git diff --exit-code` before the next break, so breaks never stack.
- `tree-record.py` on the task checkout before: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.

Break legend (file, then the change; "base" marks the break that reproduces the base's behavior):

- **Reconcile breaks**
  - R1 (base): `reconcile.py:488`, selection `row_status == "in_review"` only.
  - R2: `reconcile.py:488`, `awaiting_merge` without `n in merge_failed`.
  - Ranycls: `reconcile.py:413`, `merge_failed` = `declines.latest(...) is not None`.
  - Rnotlatest (rejected alternative "any merge-failed line ever", not the latest): `reconcile.py:413`, any log line `#<n> not auto-merged: merge-failed`.
  - Rnoresolved: `reconcile.py:413`, latest computed with no `resolved:` clearing.
  - Rnoclosed: `reconcile.py:413`, only `(merged)` clears.
  - Rnomerged: `reconcile.py:413`, only `(closed)` clears.
  - Ranypr: `reconcile.py:413`, any PR's merge-failed line counts.
  - Rdirtyonly: `reconcile.py:413`, merge_failed only for DIRTY.
  - Rclean: `reconcile.py:413` and `:488`, merge_failed over all PRs, with the merge-state filter kept only for `in_review`.
  - Rdedupe: `reconcile.py:488-489`, `not blocked` applied to `in_review` only.
  - Rprestatus (rejected alternative "the status read at the start, not after step 3"): `reconcile.py:487`, `row_status` from the original row.
  - Rnowrite: `reconcile.py:464`, step 3 `graph_sh set` dropped.
  - Rnowrite2: `reconcile.py:464`, the step 3 write runs only for a merge-failed PR.
  - Rir_nomf: `reconcile.py:488`, `in_review and n not in merge_failed`.
  - Rir_other: `reconcile.py:488`, `in_review` only with no decline or merge-failed.
  - Rir_nothing: `reconcile.py:488`, `in_review` only with some decline.
  - Rdraft: `reconcile.py:488`, `row_status in ("in_review", "draft")`.
  - Rtested: `reconcile.py:488`, `row_status in ("in_review", "tested")`.
- **Rebase breaks**
  - B1 (base): `rebase.py:426`, `if status != "in_review":`.
  - B2: `rebase.py:426`, decline check dropped (`status == "awaiting_merge"` passes).
  - Bdraft: `rebase.py:426`, any status passes with merge-failed.
  - Binreview: `rebase.py:426`, `in_review` no longer passes.
  - B3 (rejected alternative "any cell text", not a bare PR number): `rebase.py:405-406`, the bare-number check deleted.
  - B4: `rebase.py:412`, `except Exception: return True`.
  - Banycls: `rebase.py:410`, any latest decline passes.
  - B6 (rejected alternative "any merge-failed line", not the latest): `rebase.py:410`.
  - B5: `rebase.py:410`, latest computed with no `resolved:` clearing.
  - Bmilestone (rejected alternative "only standalone rows"): `rebase.py:417,425`, lists `milestone` and refuses a row whose milestone is not `none`.
  - Bdirtyonly: `rebase.py:396`, `!= "DIRTY"`.
  - Bstate: `rebase.py:396`, the merge-state check is `if False:`.
  - Bnoreplay: `rebase.py:574` and `:508`, `rebase --onto old old`, and verify returns "".
  - B757: `rebase.py:614`, the `pushed` line prints `from <head>`.
  - B758: `rebase.py:541`, `record_head` returns first.
  - B763: `rebase.py:584`, a conflict stops as `failed` with exit 1.
  - B764: `rebase.py:583`, a force push of the new parent tip to the child before the conflict stop.
  - B765: `rebase.py:584`, the conflict cause is `x`.
  - B766: `rebase.py:241`, the behind exit-3 action is `rebase-agent one-pr x`.
- **Header breaks**
  - H983: `rebase.py:45`, "with a `pr` cell" becomes "with a pr cell".
  - H985: `rebase.py:105`, "was aborted" becomes "was not aborted" (an exit-code statement outside the rewritten text).

at 619896b1ffbcaf181c75af22ea1801d79315aff0 f40070498b718791

| item | break | alternative | failed assertion |
|------|-------|-------------|------------------|
| tests/acceptance/test_rebase.py:509 | B1 rebase.py:426 | base behavior | tests/acceptance/test_rebase.py:533 |
| claim tests/acceptance/test_rebase.py:509 in_review row is pushed | Binreview rebase.py:426 | | tests/acceptance/test_rebase.py:533 |
| claim tests/acceptance/test_rebase.py:509 merge-failed awaiting_merge row is pushed | B1 rebase.py:426 | base behavior | tests/acceptance/test_rebase.py:533 |
| claim tests/acceptance/test_rebase.py:509 only (another awaiting_merge row is not) | B2 rebase.py:426 | | tests/acceptance/test_rebase.py:536 |
| claim tests/acceptance/test_rebase.py:509 of any milestone | Bmilestone rebase.py:417,425 | only standalone rows | tests/acceptance/test_rebase.py:533 |
| claim tests/acceptance/test_rebase.py:509 reading DIRTY or BEHIND | Bdirtyonly rebase.py:396 | DIRTY only | tests/acceptance/test_rebase.py:533 |
| claim tests/acceptance/test_rebase.py:509 merge state still applies to the merge-failed row (row `awaiting_merge merge-failed CLEAN`) | Bstate rebase.py:396 | | tests/acceptance/test_rebase.py:536 |
| tests/acceptance/test_rebase.py:751 | B1 rebase.py:426 | base behavior | tests/acceptance/test_rebase.py:755 |
| claim tests/acceptance/test_rebase.py:751 routes like in_review: push route | B1 rebase.py:426 | | tests/acceptance/test_rebase.py:755 |
| claim tests/acceptance/test_rebase.py:751 routes like in_review: conflict route | B763 rebase.py:584 | | tests/acceptance/test_rebase.py:763 |
| tests/acceptance/test_rebase.py:755 | B1 rebase.py:426 | base behavior | tests/acceptance/test_rebase.py:755 |
| tests/acceptance/test_rebase.py:756 | Bnoreplay rebase.py:574,508 | | tests/acceptance/test_rebase.py:756 |
| tests/acceptance/test_rebase.py:757 | B757 rebase.py:614 | | tests/acceptance/test_rebase.py:757 |
| tests/acceptance/test_rebase.py:758 | B758 rebase.py:541 | | tests/acceptance/test_rebase.py:758 |
| tests/acceptance/test_rebase.py:763 | B763 rebase.py:584 | | tests/acceptance/test_rebase.py:763 |
| tests/acceptance/test_rebase.py:764 | B764 rebase.py:583 | | tests/acceptance/test_rebase.py:764 |
| tests/acceptance/test_rebase.py:765 | B765 rebase.py:584 | | tests/acceptance/test_rebase.py:765 |
| tests/acceptance/test_rebase.py:766 | B766 rebase.py:241 | | tests/acceptance/test_rebase.py:766 |
| tests/acceptance/test_rebase.py:983 | H983 rebase.py:45 | | tests/acceptance/test_rebase.py:983 |
| tests/acceptance/test_rebase.py:985 | H985 rebase.py:105 | | tests/acceptance/test_rebase.py:985 |
| tests/acceptance/test_reconcile.py:425 | R1 reconcile.py:488 | base behavior | tests/acceptance/test_reconcile.py:442 |
| claim tests/acceptance/test_reconcile.py:425 an awaiting_merge row is selected | R1 reconcile.py:488 | base behavior | tests/acceptance/test_reconcile.py:442 |
| claim tests/acceptance/test_reconcile.py:425 only while (not without the decline) | R2 reconcile.py:488 | | tests/acceptance/test_reconcile.py:442 |
| claim tests/acceptance/test_reconcile.py:425 its latest decline | Rnotlatest reconcile.py:413 | any merge-failed line ever | tests/acceptance/test_reconcile.py:442 |
| claim tests/acceptance/test_reconcile.py:425 is merge-failed (not another class) | Ranycls reconcile.py:413 | any class | tests/acceptance/test_reconcile.py:442 |
| tests/acceptance/test_reconcile.py:441 | Rnoresolved reconcile.py:413 | resolved lines ignored | tests/acceptance/test_reconcile.py:442 |
| tests/acceptance/test_reconcile.py:442 | R2 reconcile.py:488 | | tests/acceptance/test_reconcile.py:442 |
| tests/acceptance/test_reconcile.py:444 | Rprestatus reconcile.py:487 | status before step 3 | tests/acceptance/test_reconcile.py:448 |
| claim tests/acceptance/test_reconcile.py:444 a row moved to awaiting_merge in the same call | Rnowrite reconcile.py:464 | | tests/acceptance/test_reconcile.py:447 |
| claim tests/acceptance/test_reconcile.py:444 is selected | R1 reconcile.py:488 | base behavior | tests/acceptance/test_reconcile.py:446 |
| claim tests/acceptance/test_reconcile.py:444 on a merge-failed decline (not without one) | R2 reconcile.py:488 | | tests/acceptance/test_reconcile.py:448 |
| tests/acceptance/test_reconcile.py:446 | R1 reconcile.py:488 | base behavior | tests/acceptance/test_reconcile.py:446 |
| tests/acceptance/test_reconcile.py:447 | Rnowrite reconcile.py:464 | | tests/acceptance/test_reconcile.py:447 |
| tests/acceptance/test_reconcile.py:448 | R2 reconcile.py:488 | | tests/acceptance/test_reconcile.py:448 |
| tests/acceptance/test_reconcile.py:449 | Rnowrite2 reconcile.py:464 | | tests/acceptance/test_reconcile.py:449 |
| tests/acceptance/test_reconcile.py:451 | Rir_nomf reconcile.py:488 | | tests/acceptance/test_reconcile.py:456 |
| claim tests/acceptance/test_reconcile.py:451 in_review is selected whatever its decline | Rir_nomf reconcile.py:488 | | tests/acceptance/test_reconcile.py:456 |
| claim tests/acceptance/test_reconcile.py:451 other statuses are not (draft) | Rdraft reconcile.py:488 | | tests/acceptance/test_reconcile.py:457 |
| claim tests/acceptance/test_reconcile.py:451 other statuses are not (tested) | Rtested reconcile.py:488 | | tests/acceptance/test_reconcile.py:458 |
| tests/acceptance/test_reconcile.py:455 | Rir_other reconcile.py:488 | | tests/acceptance/test_reconcile.py:456 |
| tests/acceptance/test_reconcile.py:456 | Rir_nomf reconcile.py:488 | | tests/acceptance/test_reconcile.py:456 |
| tests/acceptance/test_reconcile.py:457 | Rdraft reconcile.py:488 | | tests/acceptance/test_reconcile.py:457 |
| tests/acceptance/test_reconcile.py:458 | Rtested reconcile.py:488 | | tests/acceptance/test_reconcile.py:458 |

The table rows below are the cases `mutation-items.py` does not print: dict rows, subTest rows checked one by one, and model transitions. Each was checked by a break that fails that row's own subTest or test.

| row | break | failed assertion |
|-----|-------|------------------|
| extra test_reconcile.py:428 `merge-failed DIRTY` | R1 | test_reconcile.py:442 [merge-failed DIRTY] |
| extra test_reconcile.py:429 `merge-failed BEHIND` | Rdirtyonly | test_reconcile.py:442 [merge-failed BEHIND] |
| extra test_reconcile.py:430 `merge-failed CLEAN` | Rclean | test_reconcile.py:442 [merge-failed CLEAN] |
| extra test_reconcile.py:431 `no decline` | R2 | test_reconcile.py:442 [no decline] |
| extra test_reconcile.py:432 `another class` | Ranycls | test_reconcile.py:442 [another class] |
| extra test_reconcile.py:433 `merge-failed then another class` | Rnotlatest | test_reconcile.py:442 [merge-failed then another class] |
| extra test_reconcile.py:435 `another PR's merge-failed` | Ranypr | test_reconcile.py:442 [another PR's merge-failed] |
| extra test_reconcile.py:436 `cleared by a merge` | Rnomerged | test_reconcile.py:442 [cleared by a merge] |
| extra test_reconcile.py:437 `cleared by a close` | Rnoclosed | test_reconcile.py:442 [cleared by a close] |
| extra test_reconcile.py:438 `blocked by the dedupe` | Rdedupe | test_reconcile.py:442 [blocked by the dedupe] |
| extra test_reconcile.py:455 row `[merge-failed]` | Rir_nomf | test_reconcile.py:456 |
| extra test_reconcile.py:455 row `[checks-failed]` | Rir_other | test_reconcile.py:456 |
| extra test_reconcile.py:455 row `[nothing]` | Rir_nothing | test_reconcile.py:456 |
| extra test_rebase.py:512 `awaiting_merge merge-failed` | B1 | test_rebase.py:533 |
| extra test_rebase.py:514 `awaiting_merge merge-failed CLEAN` | Bstate | test_rebase.py:536 |
| extra test_rebase.py:790 `awaiting_merge, no decline` | B2 | test_rebase.py:816 |
| extra test_rebase.py:791 `awaiting_merge, another class` | Banycls (also B2) | test_rebase.py:816 |
| extra test_rebase.py:793 `awaiting_merge, merge-failed then another class` | B6 | test_rebase.py:816 |
| extra test_rebase.py:795 `awaiting_merge, merge-failed cleared` | B5 | test_rebase.py:816 |
| extra test_rebase.py:797 `awaiting_merge, pr cell not a bare number` | B3 | test_rebase.py:816 |
| extra test_rebase.py:799 `awaiting_merge, unreadable decline files` | B4 | test_rebase.py:816 |
| extra test_rebase.py:800 `draft, merge-failed` | Bdraft | test_rebase.py:816 |
| extra models/rebase.json `fork-merge-failed` (py) | B1 | test_py_fork_merge_failed: exit code 4 != 0 |
| extra models/rebase.json `refuse-awaiting-other-class` (py) | B2 | test_py_refuse_awaiting_other_class: exit code 0 != 4 |
| extra models/rebase.json `refuse-awaiting-cleared` (py) | B5 | test_py_refuse_awaiting_cleared: exit code 0 != 4 |
| extra models/rebase.json `refuse-awaiting-bad-pr` (py) | B3 | test_py_refuse_awaiting_bad_pr: exit code 0 != 4 |
| extra models/rebase.json `refuse-awaiting-unreadable` (py) | B4 | test_py_refuse_awaiting_unreadable: exit code 0 != 4 |

Criterion 4's named mutations:

- B2 (drops the decline check) fails the no-decline and another-class rows.
- B5 (ignores the `resolved:` line) fails the cleared row.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint` through `run-command.py`): exit 0. It covers `bash -n`, `py_compile`, shellcheck (silent: no findings), `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), and `migration-check.py`.
- `git diff --stat origin/main`: only the 8 files above. No lockfile, cache, or reformatting changes.

## Invariant check

- **Merging stays gated**: upheld. The diff adds no `gh pr create`, `ready`, or `merge` call. The new rebase path still pushes only through `push.py` with a lease, as before.
- **Rules agree across agents**: upheld.
  - The rule is stated the same way in the `reconcile.py` header, the `rebase.py` header, and `agents/rebase.md`.
  - The `merge.md` Accepted cost example is corrected.
  - A re-search of `agents/`, `commands/`, `references/`, `docs/`, `pipelines/` for `in_review` next to behind, fork, or refus found no other statement of the `in_review`-only rule. `commands/manage.md:651` names the `behind` lines without the status rule.
- **Plugin paths stay portable**: upheld. `agents/rebase.md` gains no path.
- **No INVARIANTS.md regressions.**

## Unverified assumptions added

None. The tests fake only what the ticket already lists (DIRTY or BEHIND from the `gh` stub; run-log decline lines as real files). The unreadable-log case uses a real directory named `run-*.md`, which makes `open` raise.

## Defects fixed in code this ticket adds or changes

None beyond the ticket's own fix.

## Out-of-scope findings

- Spec note, not a code defect: the ticket's Cause says a `merge-failed` decline exists "only after Auto-merge ... ran `gh pr ready` then `gh pr merge`". That is not exact.
  - `scripts/merge.py:Run.main` also returns `merge-failed` before `gh pr ready` on four paths: a `merge-message.py prepare` failure, `PR base read failed`, `no baseBranch in REPO.md`, and a PR base other than baseBranch.
  - A PR in one of those cases was un-drafted by a human, yet Auto-merge had already qualified it for merging. This branch rebases it, as the ticket's rule says.
  - I worded the headers to claim only what holds: "comes only from Auto-merge's own merge attempt (`merge.py run`)". The owner may want a narrower class if those pre-ready declines should not authorize a force push.

## Verdict
verdict: needs_review
tip: 619896b1ffbcaf181c75af22ea1801d79315aff0

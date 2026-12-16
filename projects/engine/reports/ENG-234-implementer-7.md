# ENG-234 implementer report

- Ticket: ENG-234 (Bug, risk high)
- Branch: `eng-234-merge-retry-milestone-prs`
- Tip: `ea46bb42b5cbabc0102c1481cd9f72955c3f65e2`
- Base: `origin/main` at `b191f7dbd729a7f736e675b1fb6597ae5c00c749`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-234-merge-retry-milestone-prs`. It was created new on this run, so there was no pre-call record and no own-commit check.

## Files touched

- `scripts/next.py`: adds `graph_rows`, which parses TASK-GRAPH.md, and `merge_candidates`, the one candidate helper. A candidate is a row of any milestone with status `in_review` or `awaiting_merge` and a positive-integer `pr`. A row is held back while one of its `dependsOn` ids names a graph row that is not `integrated`; an id with no row holds nothing back. `read_graph` now uses this helper. Adds the `candidates` subcommand, with exit 1 on a graph error and exit 2 on an extra argument, and updates `USAGE` and the header.
- `scripts/merge.sh`: `run` now reads the PR's `baseRefName` and REPO.md `baseBranch` after prepare and before `gh pr ready`. If the base read fails, `baseBranch` is missing or empty, or the two differ, it prints `declined #<pr> merge-failed: <detail>`, runs clean, and exits 3. The usage header is updated.
- `commands/manage.md`: these sites now cover milestone PRs:
  - Mode `next` merge bullet
  - Mode `merge` opening paragraph, step 1 (reads the candidates), step 3 (the `why:` PRs on step 1's list; rebase-agent launches of the base-behind and Auto-merge callers), and step 4 (shortened)
  - the drive paragraph
  - Open-PR pass: candidates paragraph, step 3 stack bullet, the "Launch no babysitter" line, and step 4 (Rebases' Auto-merge caller; no wait, judge, or merge this pass)
  - Auto-merge: callers, the step list, and the exit 0 bullet
  - Decline line: `merge-failed`
  - Babysitting step: the Auto-merge caller sentence

  The file went from 175139 to 175126 bytes.
- `docs/guide.md`: the two Fresh-session loop sentences.
- `pipelines/retro.md`: the Intake sentence.
- `tests/acceptance/test_load_budget.py`: `MANAGE_LIMIT` lowered from 175146 to 175126, the new size.
- `tests/acceptance/test_merge.py`: the `MergeRunTest` fake `gh` answers `baseRefName`, setUp writes a REPO.md, and `calls_args` leaves out the base read. Two new tests.
- `tests/acceptance/test_next.py`: milestone dimension added to three tables, the `needs_spec` row, the usage row, and six new `MergePickTest` tests.
- `tests/acceptance/test_next_property.py`: the model's `firing` no longer requires `ms == "none"`, and a new plain `NextModelExampleTest` runs without hypothesis.

## Tests run

- `test_next`: 64 run, all pass. Invariants it encodes:
  - milestone rows fire exactly as standalone rows do, in both directions (firing table, non-firing table, and `then:` table, each run for milestone `none` and `M1`, plain and lean);
  - a non-candidate status or pr cell never fires;
  - a child is held back while a `dependsOn` row is open, and named once that row is `integrated`;
  - a missing `dependsOn` id holds nothing back;
  - `candidates` prints in row order, includes rows of every milestone and a final-declined row, and reads no `maxMergeRisk`;
  - `candidates` exits 1 or 2 with empty stdout on errors;
  - the merge rule's `why:` set equals the `candidates` set on unconsidered states.
- `test_merge` and `test_merge_message`: 22 in `test_merge`, all pass. Every existing `MergeRunTest` assertion is unchanged.
- `test_next_property`: 1 run and 2 skipped. The skip is permitted: REPO.md Tooling gaps says hypothesis is not installed in the sandbox, and here neither pip nor ensurepip is available. CI runs these.
- `test_load_budget`: passes.
- Other related files, run one at a time: `test_next_chat`, `test_allow`, `test_control`, `test_stale_body`, `test_run_pass` (180 pass) and `test_drive_loop` (62 pass).
- `commands.unit` (`bot/tests`): 158 run, 61 skipped (discord.py is absent, as Tooling gaps states), and no failures.
- Acceptance spec files I added or edited:
  - `tests/acceptance/test_next.py`: `python3 -m unittest test_next` from `tests/acceptance` passes. `commands.acceptanceSetup` is empty.
  - `tests/acceptance/test_merge.py`: `python3 -m unittest test_merge` passes.
  - `tests/acceptance/test_next_property.py`: `python3 -m unittest test_next_property` passes, with the 2 hypothesis cases skipped as permitted by Tooling gaps.
  - `tests/acceptance/test_load_budget.py`: `python3 -m unittest test_load_budget` passes.

## Pre-existing tests edited

- `tests/acceptance/test_next.py`, `MergePickTest.test_declines_that_cannot_change_on_a_retry_keep_the_base_pick`: the "milestone row" row was removed, a "needs_spec row" was added, and the table now runs for milestone `none` and `M1`. Allowed by the ticket's Scope Tests bullet ("the milestone row row of the non-firing table becomes a firing case").
- `tests/acceptance/test_next.py`, `MergePickTest.test_retryable_and_new_head_declines_pick_merge` and `test_then_is_the_pick_with_the_rule_off`: both now also run for milestone `M1`. Allowed by Scope ("add milestone rows to the firing table") and criterion 3 (lean form).
- `tests/acceptance/test_next.py`, `NextTest.test_usage_errors_exit_2_with_empty_stdout`: gains the row "extra argument to candidates". Allowed by Scope (respec 2).
- `tests/acceptance/test_next.py`, the `MergePickTest` docstring: "an open standalone PR" became "an open PR of any milestone".
- `tests/acceptance/test_next_property.py`, `oracle`: `firing` no longer checks `ms == "none"`. Allowed by Scope.
- `tests/acceptance/test_merge.py`, `MergeRunTest.setUp`, `stub`, and `calls_args`: these gain the base read and a REPO.md. `calls_args` drops the `baseRefName` call so that every existing assertion stays unchanged; the new tests check that call through `all_calls_args`. Allowed by Scope ("its fake gh and its setup gain the base read and a REPO.md").
- `tests/acceptance/test_load_budget.py`, `MANAGE_LIMIT`: lowered to the new size, as Scope's byte-budget bullet requires.

## Doc claims

- next.py header: "Its candidates are TASK-GRAPH.md rows of any milestone with status `in_review` or `awaiting_merge` and a `pr` cell that is a positive integer, except a row whose `dependsOn` cell (ids split on commas and whitespace) names a graph row whose status is not `integrated`; an id with no graph row, or no `dependsOn` column, holds no row back. So no two candidates stack on each other." Source: `scripts/next.py:merge_candidates`. "Stack" here means a `dependsOn` link between two open rows.
- next.py header, `candidates`: "prints `#<pr>` for each merge candidate above, one per line in graph row order, and nothing when there is none. It reads only TASK-GRAPH.md (no run log, checkpoint, or REPO.md), so a candidate whose latest decline cannot change is printed too." Source: `scripts/next.py:main`, the `candidates` branch, which calls only `graph_rows` and `merge_candidates`.
- next.py `merge_candidates` docstring and `graph_rows` docstring: these restate the code above.
- merge.sh header `run`: "reads the PR's base branch (`gh pr view --json baseRefName`) and REPO.md `baseBranch` (<project-dir>/../../REPO.md, its column-0 frontmatter line, quotes and a ` #` comment dropped), and goes on only when both are non-empty and equal". Source: `scripts/merge.sh`, the base block. It uses `next.frontmatter_value` and `next.unquote`.
- merge.sh header `<detail>` forms: "`PR base read failed`, `no baseBranch in REPO.md`, or `PR base <base> is not baseBranch <baseBranch>`". Source: the three `declined` calls in `scripts/merge.sh`.
- merge.sh comment: "A stacked child still based on its parent's branch would merge into that branch, which a revert on the base branch does not undo." Source: ticket Context, Cause, last bullet.
- manage.md: every edited sentence is listed in the manage.md entry under Files touched. Each was read against the code:
  - "a `next.sh candidates` row (any milestone)": `merge_candidates`.
  - "refuses a PR not based on `baseBranch`": `merge.sh`.
  - "base check" in `merge-failed`: the `declined` calls.
  - Open-PR pass "over the list read once after step 1 ... before any merge": a prose rule; it follows from `candidates` reading only the graph.
  - Step 4 "Open PRs above it get Rebases' Auto-merge caller ... not waited on, judged, or merged this pass": prose rule from Scope respec 2.
  - The Mode `next` bullet's list of later picks was replaced by "(its header lists them)", to stay within the byte budget. The `next.py` header does list them: "comes after the forced standalone ... and before every later pick (...)".
- docs/guide.md: "An open PR, of any milestone and with every PR below it merged, whose auto-merge decline a retry can change ..." means a `dependsOn` row that is `integrated` (`merge_candidates`). Also: "after merging the open PRs that qualify for auto-merge (a PR above one merged in that pass waits for a later pass)" (manage.md Open-PR pass candidates paragraph).
- pipelines/retro.md: "in a drive with open PRs of any milestone" (manage.md Open-PR pass).

## Pinned outputs

None.

## Bug regression at base

Scratch `regress-ENG-234` at base `b191f7dbd729a7f736e675b1fb6597ae5c00c749`, with the two test files copied in. Command, from `tests/acceptance`: `python3 -m unittest test_next.MergePickTest.test_unconsidered_milestone_row_fires_only_with_max_merge_risk_set test_merge.MergeRunTest.test_a_pr_not_based_on_base_branch_is_declined_before_ready`.

- `test_next.py:811` (`assert_merge` -> `:539`): `('continue', 'no') != ('merge', 'no')`. At base, the milestone row gives `continue`.
- `test_merge.py:138` failed for every row with `0 != 3 : merged #12 at aaaa...`. At base, `merge.sh` merges the PR.

The scratch was removed.

## Mutation checks

Table built from `at b2d46b4db2e78358cc01152510273073373629a7 53c7a29b05a04d72`. At the final tip, `mutation-items.sh` prints `at ea46bb42b5cbabc0102c1481cd9f72955c3f65e2 d97f1b7d0eb18bc9`. Two follow-up commits changed only `test_next.py:856` and after:
- `95336bf` renamed the test to `test_merge_rule_and_candidates_select_the_same_rows`.
- `ea46bb4` deleted the old 875 assertion (`got["pick"] == "merge"`). No break could fail it on its own, because the merge rule and `candidates` share one helper, and the set comparison already fails when the pick is not `merge` (an empty `why:` set against a non-empty list).
That moved the set comparison from 876 to 875. The breaks for 856, 873, and 875 were re-run at `ea46bb4` in a fresh `mutate-ENG-234` scratch; the rows below carry those results.

| item | break (file:line, change) | rejected alternative | failing assertion |
|---|---|---|---|
| test_merge.py:117 test | merge.sh base block: comparison replaced by `true` | no base check (base behavior) | test_merge.py:138 |
| claim row, test_merge.py:117 "not based on base branch is declined" | same as above | no base check | test_merge.py:138 |
| claim row, test_merge.py:117 "before ready" | base block moved below `gh pr ready` | check after ready | test_merge.py:140 |
| test_merge.py:129 row "based on its parent's branch" | comparison replaced by `true` | merge whatever PR is given | test_merge.py:138 |
| test_merge.py:129 row "base read fails" | `|| base=""` changed to `|| base="main"` | failed read taken as main | test_merge.py:138 |
| test_merge.py:129 row "no baseBranch line" | reader `or ""` changed to `or "main"` | default base main | test_merge.py:138 |
| test_merge.py:129 row "empty baseBranch" | reader keeps quotes (raw regex, no unquote) | raw value, not unquoted | test_merge.py:139 |
| test_merge.py:129 row "baseBranch indented" | reader regex `^\s*baseBranch:` | any indentation, not column 0 | test_merge.py:138 |
| test_merge.py:129 row "no REPO.md" | missing REPO.md read as `baseBranch: main` | | test_merge.py:138 |
| test_merge.py:138 | no base check | | test_merge.py:138 |
| test_merge.py:139 | detail changed to `PR base $base differs` | detail names one branch | test_merge.py:139 |
| test_merge.py:140 | base block moved after `gh pr ready` | | test_merge.py:140 |
| test_merge.py:141 | mismatch path echoes and exits 3 without `declined`/clean | | test_merge.py:141 |
| test_merge.py:143 test | reader keeps quotes | raw value | test_merge.py:147 |
| claim row, test_merge.py:143 "quoted base branch" | reader keeps quotes | raw value | test_merge.py:147 |
| claim row, test_merge.py:143 "read before ready" | base block moved after ready | | test_merge.py:151 |
| claim row, test_merge.py:143 "merges" | reader keeps quotes (PR declined) | | test_merge.py:147 |
| test_merge.py:147 | reader keeps quotes | | test_merge.py:147 |
| test_merge.py:148 | extra `echo "base $base"` before the merged line | | test_merge.py:148 |
| test_merge.py:151 | base block moved after ready | | test_merge.py:151 |
| test_next.py:564 row (firing table x milestone) | next.py `merge_candidates`: adds `milestone == "none"` filter | base none-only rule | test_next.py:567 (via :539), every M1 row |
| test_next.py:600 row (non-firing table x milestone) | next.py `read_graph`: milestone rows always fire as unconsidered | milestone treated differently | test_next.py:604, M1 rows |
| test_next.py:600 row "needs_spec row" (new) | `merge_candidates`: status filter dropped | | test_next.py:604, both milestones |
| test_next.py:600 rows "pr cell ..." x M1 | `merge_candidates`: pr regex replaced by non-empty | | test_next.py:604, both milestones |
| test_next.py usage row "extra argument to candidates" (`NextTest.test_usage_errors...`) | `check_args` counts `candidates: (2, 3)` | | test_next.py:479 |
| test_next.py:730 row (then table x milestone) | `merge_candidates` none-only | base rule | test_next.py:737 (via :539), every M1 row incl. lean |
| test_next.py:805 | `candidates` returns 1 after printing | | test_next.py:805 (from :833) |
| test_next.py:808 test | `merge_candidates` none-only | base rule | test_next.py:811 |
| claim row, test_next.py:808 "unconsidered milestone row fires" | none-only | | test_next.py:811 |
| claim row, test_next.py:808 "only with maxMergeRisk set" | `read_graph`: `state.retry = []` replaced by `pass` | | test_next.py:814 |
| test_next.py:811 | none-only | | test_next.py:811 |
| test_next.py:812 | label `unconsidered` changed to `new` | | test_next.py:812 |
| test_next.py:814 | maxMergeRisk gate dropped | | test_next.py:814 |
| test_next.py:816 test | `dependsOn` check dropped | | test_next.py:821 |
| claim row, test_next.py:816 "holds a child back" | `dependsOn` check dropped | | test_next.py:821 |
| claim row, test_next.py:816 "until its parent row is integrated" | any existing `dependsOn` row holds back (`d not in status`) | held regardless of status | test_next.py:827 |
| test_next.py:820 | inverted: a row an open row depends on is held | inverted check | test_next.py:820 (via :541) |
| test_next.py:821 | `dependsOn` check dropped | | test_next.py:821 |
| test_next.py:824 | child held only while its parent is in this pass's firing list | hold-back by firing, not by status | test_next.py:824 |
| test_next.py:827 | `d not in status` | | test_next.py:827 |
| test_next.py:828 | label changed | | test_next.py:828 |
| test_next.py:830 test | missing id holds back (`status.get(d, "")`) | missing id blocks | test_next.py:832 |
| claim row, test_next.py:830 "id with no graph row holds nothing back" | same | | test_next.py:832 |
| test_next.py:832 | same | | test_next.py:832 |
| test_next.py:833 | `candidates` prints without `#` | | test_next.py:833 |
| test_next.py:835 test | status filter dropped | | test_next.py:840 |
| claim row, test_next.py:835 "open PRs" | status filter dropped | | test_next.py:840 |
| claim row, test_next.py:835 "of every milestone" | none-only | | test_next.py:844 |
| claim row, test_next.py:835 "in row order" | `reversed(prs)` | | test_next.py:844 |
| test_next.py:840 | status filter dropped | | test_next.py:840 |
| test_next.py:844 | `dependsOn` dropped | | test_next.py:844 |
| test_next.py:846 | `d not in status` | | test_next.py:846 |
| test_next.py:848 test | graph error returns 0 | | test_next.py:853 |
| claim row, test_next.py:848 "exits 1" | graph error returns 0 | | test_next.py:853 |
| claim row, test_next.py:848 "with empty stdout" | error message printed to stdout | | test_next.py:853 |
| test_next.py:853 | graph error returns 0 | | test_next.py:853 |
| test_next.py:854 | stderr message replaced with `graph unreadable` | | test_next.py:854 |
| test_next.py:856 test `test_merge_rule_and_candidates_select_the_same_rows` | `read_graph` calls `merge_candidates` with `dependsOn` hidden; `candidates` keeps it | two row sets | test_next.py:875 |
| claim row, test_next.py:856 "merge rule and candidates select the same rows" | same | | test_next.py:875 |
| test_next.py:873 | none-only (milestone-only states list nothing) | | test_next.py:873 |
| test_next.py:875 | merge rule hides `dependsOn` | | test_next.py:875 |
| test_next_property.py:115 test | `merge_candidates` none-only | base rule | test_next_property.py:122 |
| claim row, test_next_property.py:115 "a milestone PR row fires" | none-only | | test_next_property.py:122 |
| claim row, test_next_property.py:115 "and so moves a blocked record" | oracle `firing` restored to `ms == "none"` | old model | test_next_property.py:121 |
| test_next_property.py:120 | oracle `blocked`: waiting check inverted | | test_next_property.py:120 |
| test_next_property.py:121 | oracle none-only | | test_next_property.py:121 |
| test_next_property.py:122 | `merge_candidates` none-only | | test_next_property.py:122 |

All breaks ran in a scratch named `mutate-ENG-234`, created with `checkout.sh scratch ... mutate-ENG-234 <branch> <branch>`. It was created twice: at `b2d46b4` (with `test_next.py` from `95336bf` copied in and committed there), and again at `ea46bb4` for the re-run. The task checkout was clean each time, so nothing else needed copying. No provisioning was needed: the code is stdlib only and there is no codegen. Every break was followed by `git checkout -- <file>` and `git diff --exit-code`. The runner was `/tmp/implementer-ENG-234/mutate.py`.

tree-record was taken before and after each scratch. Every record was an empty listing with `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, so they all match. One thing to note: between the first pair of records, I committed `95336bf` in the task checkout, and I committed `ea46bb4` before the second pair. All the records are of a clean tree.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, with shellcheck present): passes. The final run printed `LINT-OK`.
- unit: passes, as listed above.
- No acceptance spec was blocked.

## Invariant check

- Merging stays gated: upheld. `merge.sh` adds only a read (`gh pr view`) and a refusal. No path newly calls `ready` or `merge`, and the open-PR pass still merges only through Auto-merge.
- Rules agree across agents: every manage.md, guide, and retro site Scope lists was edited. A grep of `README.md`, `agents/`, `references/`, `commands/`, `docs/`, `pipelines/`, and the `next.sh`, `drive-loop.sh`, and `run-pass.py` headers finds no remaining claim that milestone PRs are never candidates. The base-behind statements stay limited to `milestone=none`, as Scope requires: manage.md Behind PRs, 0.5, line 985, Rebases base-behind, the Babysitting base-behind clause, and `agents/rebase.md`.
- Plugin paths stay portable: the new call is written as `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" candidates`.

## Unverified assumptions added

None. The ticket already lists the `gh pr view --json baseRefName` assumption, and the `MergeRunTest` fake `gh` stands in for it (it echoes the base, or exits 1).

## Defects fixed in code this ticket changes

None beyond the ticket's scope.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: ea46bb42b5cbabc0102c1481cd9f72955c3f65e2

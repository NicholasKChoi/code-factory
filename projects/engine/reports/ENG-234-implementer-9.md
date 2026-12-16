# ENG-234 implementer report (Rework 1)

- Ticket: ENG-234 (Bug, risk high). This is a corrective pass for `## Rework 1` (review-8).
- Branch: `eng-234-merge-retry-milestone-prs`
- Tip: `cd96fba44606fa0e2944340d6214654203639359`. The parent is `ea46bb42b5cbabc0102c1481cd9f72955c3f65e2`.
- Base: `origin/main` at `b191f7dbd729a7f736e675b1fb6597ae5c00c749`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-234-merge-retry-milestone-prs`. It was reused at `ea46bb4`.
- Own-commit check: skipped. Before the call the checkout had no `origin/eng-234-merge-retry-milestone-prs` ref (the pre-call tip was `ea46bb4`), so this falls under the common.md skip. The tip did not change after the call.

## Required fixes (both ticked in the ticket)

- [x] `commands/manage.md:1485`: replaced the line with the given text, word for word: "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass."
- [x] `tests/acceptance/test_load_budget.py:8`: `MANAGE_LIMIT` changed from 175126 to 175132. That is the new size from `wc -c commands/manage.md`. The base size is 175139, so the new size is under it.

## Files touched (this pass)

- `commands/manage.md`: the one line in the Open-PR pass, step 3.
- `tests/acceptance/test_load_budget.py`: the `MANAGE_LIMIT` constant.

The rest of the branch is unchanged from implementer-7.

## Tests run

- `test_load_budget`: 4 run, all pass. The invariant it encodes: `manage.md` is no larger than `MANAGE_LIMIT`, which is at or under the base size.
- `commands.lint`: passes. This includes `bash -n`, `py_compile`, shellcheck, `test_allow_coverage` (19 pass), and `migration-check.sh`.
- `commands.unit`: 158 run, 61 skipped, 0 failures. The skips are because discord.py is absent, which Tooling gaps states.
- No acceptance spec file was added or edited in this pass apart from `test_load_budget.py`, and I ran that one alone as shown above.

## Pre-existing tests edited

- `tests/acceptance/test_load_budget.py`, `MANAGE_LIMIT`: changed from 175126 to 175132. Two rules allow this:
  - the Rework 1 Required fixes item 2;
  - the ticket's byte-budget bullet: the value equals the file size and stays under the base size of 175139.

## Doc claims

- `commands/manage.md` Open-PR pass: "Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass."
  - Step 1 is the reconcile, run `0.1` to `0.5`. Its Behind-PRs step can launch the rebase agent.
  - Step 4 is the Rebases Auto-merge caller, which launches rebase agents.
  - The pass starts no babysitter and no gate.

## Pinned outputs

None.

## Bug regression at base

There is no new regression test in this pass. The regression record from implementer-7 still stands, at base `b191f7d`:
- `test_next.py:811`: `('continue', 'no') != ('merge', 'no')`
- `test_merge.py:138`: `0 != 3`

## Mutation checks

`mutation-items.sh` at the final tip prints `at cd96fba44606fa0e2944340d6214654203639359 7e17fbd279a38af5`.

This hash differs from the `at ea46bb4... d97f1b7d0eb18bc9` that implementer-7's table was checked against. The cause is the edit to `test_load_budget.py`.
- `git diff ea46bb4 HEAD` shows that the only test change is the `MANAGE_LIMIT` constant line, and that line is not a mutation item.
- The listed items (test_merge.py:117 to 151, test_next.py:564 to 875, test_next_property.py:115 to 122) have the same lines and text as at `ea46bb4`.
- So no item's line or text changed, and no break needed re-running.

This pass created no `mutate-ENG-234` scratch and ran no tree-record pair. The table below is implementer-7's, checked at `ea46bb4` in the `mutate-ENG-234` scratch. Those tree-records were both an empty listing with hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, and they matched. That run needed no provisioning: the code is stdlib only and there is no codegen.

| item | break (file:line, change) | rejected alternative | failing assertion |
|---|---|---|---|
| test_merge.py:117 test | merge.sh base block: comparison replaced by `true` | no base check (base behavior) | test_merge.py:138 |
| claim row, test_merge.py:117 "not based on base branch is declined" | same as above | no base check | test_merge.py:138 |
| claim row, test_merge.py:117 "before ready" | base block moved below `gh pr ready` | check after ready | test_merge.py:140 |
| test_merge.py:129 row "based on its parent's branch" | comparison replaced by `true` | merge whatever PR is given | test_merge.py:138 |
| test_merge.py:129 row "base read fails" | `\|\| base=""` changed to `\|\| base="main"` | failed read taken as main | test_merge.py:138 |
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
| test_next.py:600 row "needs_spec row" | `merge_candidates`: status filter dropped | | test_next.py:604, both milestones |
| test_next.py:600 rows "pr cell ..." x M1 | `merge_candidates`: pr regex replaced by non-empty | | test_next.py:604, both milestones |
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

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint: passes.
- unit: passes.
- No acceptance spec was blocked.
- `git status` is clean after the commit. The `diff --stat` against the base lists only files the ticket names.

## Invariant check

- Merging stays gated: upheld. No code path changed in this pass.
- Rules agree across agents: upheld. The changed line now agrees with step 1, whose reconcile can launch the rebase agent, and with step 4, the Rebases caller.
- Plugin paths stay portable: upheld. This pass adds no paths.

## Unverified assumptions added

None.

## Defects fixed in code this ticket changes

The contradiction review-8 found in `manage.md:1485`, fixed with the text the review gave.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: cd96fba44606fa0e2944340d6214654203639359

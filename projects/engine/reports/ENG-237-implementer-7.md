# ENG-237 implementer report

- Ticket: ENG-237 (Bug, risk high), Rebase a milestone PR that fell behind or conflicts with the base
- Branch: `eng-237-rebase-conflicting-milestone-prs`
- Tip: `4a360804353aa734ebd0da4734e9427e2f14bbfc` (two commits on `origin/main` f0f3f89)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-237-rebase-conflicting-milestone-prs`
- Base: `origin/main` at f0f3f8999136cfa79d710e14ca5d253ca4ddb023. ENG-234, ENG-236, and ENG-238 are `integrated` in TASK-GRAPH, so they are in the base.
- Pre-call record: none was needed, because the task checkout did not exist before `checkout.sh task` created it.

## Files touched

- `scripts/rebase.sh`: the fork-form graph-row check no longer reads or checks the milestone. It still needs exactly one row and status `in_review`. The header's opening sentence and its step 3 fork-form line now say any milestone.
- `tests/acceptance/test_rebase.py`: the ForkTest cases now run for milestones `none` and `M1`. The milestone refusal row is gone, and DIRTY was added as an accepted row.
- `commands/manage.md`: 11 sites now include milestone PRs: the context-check list, the `(rebase)` rework kind, `next`'s `Otherwise: run`, step 0.4 UNKNOWN, step 0.5 selection, Mode `merge` step 1, the retro-pending paragraph, the Rebases opening, the base-behind caller refusal, the aborted base-behind sentence, and the Babysitting step.
- `agents/rebase.md`: description, base-behind conflict bullet, base-behind merge bullet.
- `docs/guide.md`: PR row of the file table (two phrases) and the `rebase` agent row.
- `README.md`: the rebase script sentence.
- `commands/init.md`: the `--with-prs` `rebase.sh` permission sentence.
- `commands/upgrade.md`: the `--with-prs` sentence and the `rebase.sh` denial bullet.
- `scripts/allow.sh`: the header line for `rebase.sh`.
- `scripts/pass-context.sh`: the header's Rebases-step list.

ENG-236's `merge.sh refresh` text in step 0.5 and in the `docs/guide.md` PR row ("checks-failed standalone PR") was not changed, as Scope says. Searching `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and the `scripts/drive-loop.sh` comments for a standalone-only base-behind claim finds nothing else.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_rebase.py`: 24 tests, OK (final tip).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 158 ran, OK, 61 skipped. The skips are the discord.py tests, which `## Tooling gaps` lists as unavailable in the sandbox.
- `test_load_budget.py`: 4 tests, OK. `commands/manage.md` is 176502 bytes against `MANAGE_LIMIT` 180000, and the diff does not touch `tests/acceptance/test_load_budget.py`.

Invariants the tests encode:
- The fork form pushes an `in_review` row of milestone `none` and of a named milestone alike when the PR reads DIRTY or BEHIND. The branch lands on the new base with its own commits.
- For both milestone values, these push nothing and exit 4 with the same cause: `awaiting_merge` status, CLEAN/UNKNOWN/DRAFT merge state, two graph rows, or an open PR stacked above. A missing row ("no row") also exits 4 but runs only once, since a branch with no row has no milestone.
- A conflict exits 3 with the same `conflict B: ...` line for both milestone values, pushes nothing, and removes the scratch.

Acceptance spec edited: `tests/acceptance/test_rebase.py`.
- Single-file command: `bash scripts/run.sh <checkout> "timeout 600 python3 -m unittest discover -s tests/acceptance -p test_rebase.py"`. `commands.acceptanceSetup` is empty.
- Result: 24 tests OK, no skips.

## Pre-existing tests edited

All are in `tests/acceptance/test_rebase.py` ForkTest. Scope's Tests bullet allows each change: the `milestone` refusal row becomes an accepted case, and the other refusal rows keep their expectations while now also running for a milestone row.
- `test_behind_pr_lands_its_own_commits_on_the_new_base` is now `test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base`. Same assertions, run for milestones `none` and `M1`.
- `test_only_an_in_review_standalone_row_reading_dirty_or_behind_is_pushed` is now `test_only_an_in_review_row_of_any_milestone_reading_dirty_or_behind_is_pushed`:
  - The `milestone` refusal row (it expected `graph row milestone is 'M1'`) is removed.
  - Every other row now runs for both milestones; "no row" runs once.
  - A DIRTY accepted row was added.
  - The refusal expectations are unchanged.
- `test_conflict_aborts_pushes_nothing_and_removes_the_scratch` is now `test_conflict_of_any_milestone_is_reported_pushes_nothing_and_removes_the_scratch`. Same assertions, run for both milestones. "aborts" was dropped from the name because no break could fail it (see Mutation checks).
- `test_two_graph_rows_for_the_branch_are_a_mismatch` is now `test_two_graph_rows_of_any_milestone_for_the_branch_are_a_mismatch`. Same assertions, both rows carry the looped milestone.
- `test_a_pr_stacked_above_the_child_is_a_mismatch` is now `test_a_pr_stacked_above_the_child_of_any_milestone_is_a_mismatch`. Same assertions, run for both milestones.
- The ForkTest docstring changed from "one standalone PR on main that fell behind main" to "one PR on main, with no PR below or above it, that fell behind main".

## Doc claims

- `scripts/rebase.sh` header: "or one open PR with no PR below or above it, standalone or milestone, onto the base it fell behind". Backed by the graph-row block (`list branch status`, no milestone read) and the stack check in the python block (the unlisted-PR rule, plus the lowest child's base must be `<parent>`).
- `scripts/rebase.sh` header step 3: "and it has status `in_review`, whatever its milestone". Backed by `rebase.sh` `[[ $row_status == in_review ]]`, which is the only row-cell check.
- `commands/manage.md`:
  - "a PR of any milestone behind the base" (context-check list).
  - "a base-behind conflict the rebase agent aborted on a PR of any milestone".
  - "rebases `in_review` PRs of any milestone behind the base".
  - "for an open PR whose row is `in_review` (any milestone)" (0.4).
  - "whose row is `in_review` (any milestone), run the" (0.5).
  - "row `in_review` of any milestone" (merge step 1).
  - "open PRs are reconciled by every `run` and `merge` pick".
  - "when a PR of any milestone with no open PR above it falls behind or conflicts with".
  - "graph row is not `in_review` (its milestone is not checked)".
  - "PR of any milestone it aborted on a base-behind conflict goes to a `(rebase)` rework".
  - "nor does base-behind, whose PR the open-PR pass re-checks". The Open-PR pass candidates come from `next.sh candidates` "(any milestone)" (manage.md Open-PR pass).
  - These match the script: no milestone check, and the stack check refuses a PR with one above it.
- `agents/rebase.md`: "a mechanical base-behind conflict of a PR with no stack, of any milestone", "(a single PR of any milestone, exit 3", "(a single PR of any milestone whose branch holds a merge commit". These follow from the manage.md base-behind caller, which now selects any milestone.
- `docs/guide.md`: "a PR of any milestone that fell behind the base", "for a base-behind conflict of a PR of any milestone it resolves when mechanical", "resolves a mechanical base-behind conflict of a PR of any milestone". Same basis.
- `README.md`: "keeps PR stacks and lone PRs, standalone or milestone, current with their base", "on a lone PR's conflict with its base when mechanical". Same basis.
- `commands/init.md`, `commands/upgrade.md` (x2), `scripts/allow.sh`: "a standalone or milestone PR that fell behind the base" / "a standalone or milestone PR behind the base" / "one standalone or milestone PR branch that fell behind the base". Backed by the `rebase.sh` fork form, which pushes either kind.
- `scripts/pass-context.sh`: "a PR of any milestone behind the base". Same basis as manage.md.

## Pinned outputs

None.

## Bug regression

- Test: `tests/acceptance/test_rebase.py` `ForkTest.test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base`.
- Base: `origin/main` f0f3f8999136cfa79d710e14ca5d253ca4ddb023, in scratch `regress-ENG-237` (removed afterwards).
- Command: `timeout 300 python3 -m unittest test_rebase.ForkTest.test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base`, run from the scratch's `tests/acceptance`.
- Result: subtest `[M1]` failed at line 410 `assertEqual(done.returncode, OK)` with `4 != 0 : base-mismatch B: graph row milestone is 'M1', not none; unprocessed above: none`. Subtest `none` passed.

## Mutation checks

Table built from the first run of `mutation-items.sh`:
`at 0f15c868c2ef0b5aa35ef7464c6d32da294c2a50 c895d02cf06b8407`

At the final tip:
`at 4a360804353aa734ebd0da4734e9427e2f14bbfc 2663a8e90b9bdaa4`

The hash changed because I renamed the conflict test (item :465). That item's breaks were re-run against the renamed test at the final tip; their failing lines are the same as before. No other item's line or text changed.

Breaks, all in `scripts/rebase.sh`. Line numbers are at the task tip.
- **B-ms**: graph-row block (lines 216-223). Read `list branch milestone status` and add `[[ $row_milestone == none ]] || stop base-mismatch 4 ...`. This is the base's behavior, the rejected alternative.
- **B-sa**: same block, add `[[ $row_milestone != none ]] || stop base-mismatch 4 ...`. Refuses a standalone row, the reverse direction.
- **B-mst**: same block, status check becomes `[[ $row_milestone != none || $row_status == in_review ]]`. A milestone row skips the status check, the other direction.
- **B-st**: delete the status check (line 223).
- **B-norow**: line 220 `[[ -n $rows && ... ]]` becomes `[[ $rows != *$'\n'* ]]`. Accepts an empty match.
- **B-many**: line 220 becomes `[[ -n $rows ]]`. Accepts more than one row.
- **B-state**: python merge-state check (line 204) becomes `if False:`.
- **B-dirty**: line 204 tuple becomes `("BEHIND",)`.
- **B-behind**: line 204 tuple becomes `("DIRTY",)`.
- **B-oldtip**: push line 330 pushes `${tips[i]}` instead of `HEAD`.
- **B-baseonly**: push line 330 pushes `$new` instead of `HEAD`.
- **B-confail**: line 323 `stop conflict 3` becomes `stop failed 1`.
- **B-conpush**: line 323 gets a `push.sh ... "$new:refs/heads/$c"` before the stop.
- **B-keep**: in `cleanup()`, `return 0` after the abort (line 151), so the scratch is never removed.
- **B-unlisted**: python unlisted-PR check (line 202) becomes `if False:`.

| Item | Kind | Break | Alternative substituted | Failing assertion |
|------|------|-------|-------------------------|-------------------|
| test_rebase.py:404 | test | B-ms | refuse milestone rows (base behavior) | test_rebase.py:410 ([M1]) |
| test_rebase.py:404 "of any milestone" (milestone) | claim row | B-ms | refuse milestone rows | test_rebase.py:410 ([M1]) |
| test_rebase.py:404 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:410 ([none]) |
| test_rebase.py:404 "lands ... on the new base" | claim row | B-oldtip | push the unrebased tip | test_rebase.py:411 |
| test_rebase.py:404 "its own commits" | claim row | B-baseonly | push the base without the branch's commits | test_rebase.py:411 |
| test_rebase.py:406 row `none` | row | B-sa | | test_rebase.py:410 |
| test_rebase.py:406 row `M1` | row | B-ms | | test_rebase.py:410 |
| test_rebase.py:414 | test | B-ms | refuse milestone rows | test_rebase.py:434 (M1, DIRTY) |
| test_rebase.py:414 "only an in_review row" | claim row | B-st | no status check | test_rebase.py:437 (none and M1, awaiting_merge) |
| test_rebase.py:414 "of any milestone" (either direction) | claim row | B-mst | milestone rows skip the status check | test_rebase.py:437 (M1, awaiting_merge) |
| test_rebase.py:414 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:434 (none, DIRTY) |
| test_rebase.py:414 "reading dirty or behind" | claim row | B-state | any merge state accepted | test_rebase.py:437 (CLEAN/UNKNOWN/DRAFT x both) |
| test_rebase.py:414 "is pushed" | claim row | B-oldtip | push the unrebased tip | test_rebase.py:435 (DIRTY/BEHIND x both) |
| test_rebase.py:428 row none/awaiting_merge | row | B-st | | test_rebase.py:437 |
| test_rebase.py:428 row M1/awaiting_merge | row | B-mst | | test_rebase.py:437 |
| test_rebase.py:428 row none/no row | row | B-norow | | test_rebase.py:439 (cause became "graph row status is ''") |
| test_rebase.py:428 row none/CLEAN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row none/UNKNOWN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row none/DRAFT | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row M1/CLEAN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row M1/UNKNOWN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row M1/DRAFT | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row none/DIRTY | row | B-dirty | | test_rebase.py:434 |
| test_rebase.py:428 row M1/DIRTY | row | B-ms | refuse milestone rows | test_rebase.py:434 |
| test_rebase.py:428 row none/BEHIND | row | B-behind | | test_rebase.py:434 |
| test_rebase.py:428 row M1/BEHIND | row | B-behind (also B-ms) | | test_rebase.py:434 |
| test_rebase.py:465 | test | B-ms | refuse milestone rows | test_rebase.py:473 ([M1]) |
| test_rebase.py:465 "of any milestone" (milestone) | claim row | B-ms | refuse milestone rows | test_rebase.py:473 ([M1]) |
| test_rebase.py:465 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:473 ([none]) |
| test_rebase.py:465 "is reported" | claim row | B-confail | report a conflict as `failed`, exit 1 | test_rebase.py:473 |
| test_rebase.py:465 "pushes nothing" | claim row | B-conpush | push before stopping | test_rebase.py:472 |
| test_rebase.py:465 "removes the scratch" | claim row | B-keep | | test_rebase.py:475 |
| test_rebase.py:467 row `none` | row | B-sa | | test_rebase.py:473 |
| test_rebase.py:467 row `M1` | row | B-ms | | test_rebase.py:473 |
| test_rebase.py:514 | test | B-many | | test_rebase.py:522 (both) |
| test_rebase.py:514 "two graph rows ... mismatch" | claim row | B-many | | test_rebase.py:522 |
| test_rebase.py:514 "of any milestone" | claim row | B-many | | test_rebase.py:522 ([none] and [M1]) |
| test_rebase.py:516 row `none` | row | B-many | | test_rebase.py:522 |
| test_rebase.py:516 row `M1` | row | B-many | | test_rebase.py:522 |
| test_rebase.py:526 | test | B-unlisted | | test_rebase.py:541 (both) |
| test_rebase.py:526 "a PR stacked above ... mismatch" | claim row | B-unlisted | | test_rebase.py:541 |
| test_rebase.py:526 "of any milestone" | claim row | B-unlisted | | test_rebase.py:541 ([none] and [M1]) |
| test_rebase.py:528 row `none` | row | B-unlisted | | test_rebase.py:541 |
| test_rebase.py:528 row `M1` | row | B-unlisted | | test_rebase.py:541 |

The first test name claimed "aborts". Its break was deleting `git rebase --abort` from `cleanup()`, and the test still passed, so the claim was removed from the name and the test renamed (item :465).

How the checks ran:
- Scratch: `mutate-ENG-237`, created with `checkout.sh scratch ... mutate-ENG-237 eng-237-... eng-237-...`. For the re-run after the rename, the scratch was moved to the new task tip by fetching the branch into it. Nothing was written to the task checkout.
- Provisioning: none needed. The suite is stdlib Python, there is no lockfile, and `commands.codegen` is empty.
- Each break was applied by `/tmp/claude/implementer-ENG-237/breaks.py`, then reset with `git checkout -- scripts/rebase.sh` and `git diff --exit-code`.
- `tree-record.sh` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before and after, with an empty status listing both times, so the two match. The rename commit made between them is my own committed change; the working tree was clean at both records.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint`, the full chain): passed. That covers `bash -n`, `py_compile`, `shellcheck -S warning` (installed), allow coverage, load budget, and migration-check.
- No acceptance spec was left unrun.

## Invariant check

- Rules agree across agents: every base-behind selection, refusal, and agent statement now says any milestone, and the script agrees. The `awaiting_merge` exclusion and the stack refusal are unchanged everywhere.
- Merging stays gated: no new gh create, ready, or merge call. The force push is still gated by the `in_review` row, the DIRTY/BEHIND state, the `--expect` lease, and the stack check.
- Plugin paths stay portable: no plugin paths were added.

## Unverified assumptions added

None.

## Defects fixed in changed code

The fork-form milestone refusal in `scripts/rebase.sh`. Covered by the regression test above.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 4a360804353aa734ebd0da4734e9427e2f14bbfc

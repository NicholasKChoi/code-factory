# ENG-237 implementer report 12 (Re-spec 3)

- Ticket: ENG-237, Rebase a milestone PR that fell behind or conflicts with the base (Bug, risk high)
- Branch: eng-237-rebase-conflicting-milestone-prs
- Tip: 9dc08d92c0227cab6e6a1126ac442f5b2fd1409b
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-237-rebase-conflicting-milestone-prs

Re-spec 3 changed only the tests scope and criterion 2. The earlier branch work stands. This pass adds one commit, 9dc08d9, on top of 0f98626. It undoes the simplify commit's test narrowing, and `tests/acceptance/test_rebase.py` is now byte-identical to 4a36080 (`git diff 4a36080 --stat` is empty).

Checkout: `checkout.sh task` reused the checkout at 0f98626. There was no `origin/<branch>` ref before the call, so the pre-call record and the own-commit check were skipped (common.md Skips). The post-call tip was unchanged.

## Files touched

- tests/acceptance/test_rebase.py: `ForkTest`:
  - The refusal table skips only `no row` for `M1`. Every other case now runs for `none` and `M1`.
  - The two-rows and stacked-above tests loop over `MILESTONES` again. They are renamed back to `..._of_any_milestone_...`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_rebase.py` (single-file, through run.sh): 24 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 158 tests, OK, 61 skipped. The skips are the discord.py gap that REPO.md Tooling gaps names.
- Invariants these tests encode:
  - The fork form pushes only a branch with exactly one graph row that is `in_review`, whose PR reads `DIRTY` or `BEHIND`, and that has no PR stacked above it.
  - The milestone does not matter: every refusal returns exit 4 with refs unchanged and the same `base-mismatch B:` cause for `none` and `M1`.
  - A conflict exits 3 the same way for both milestones.

Acceptance spec edited: tests/acceptance/test_rebase.py. Command: `bash scripts/run.sh <checkout> "timeout 600 python3 -m unittest discover -s tests/acceptance -p test_rebase.py"` (`acceptanceSetup` is empty). Result: 24 tests OK.

## Pre-existing tests edited

None beyond this branch's own earlier tests.

## Doc claims

None added or changed in this pass.

## Pinned outputs

None.

## Bug regression

- Regression tests: `ForkTest.test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base [M1]` and the `M1/DIRTY` and `M1/BEHIND` rows of `test_only_an_in_review_row_of_any_milestone_reading_dirty_or_behind_is_pushed`.
- Base: b56e3a0b73637e4117d95c06e563a3d7c800c648 (origin/main in the `regress-ENG-237` scratch).
- Command: `timeout 600 python3 -m unittest discover -s tests/acceptance -p test_rebase.py`, run with the branch's test file copied in.
- Result: 5 failures. Each failure names the bug:
  - test_rebase.py:410 `[M1]`: `4 != 0 : base-mismatch B: graph row milestone is 'M1', not none`
  - test_rebase.py:434 for `M1/DIRTY` and `M1/BEHIND`: same message
  - test_rebase.py:473 conflict `[M1]`: `4 != 3`
  - test_rebase.py:439 `M1/awaiting_merge`: the cause was the milestone refusal, not the status
- The scratch was removed.

## Mutation checks

Table built from `at 9dc08d92c0227cab6e6a1126ac442f5b2fd1409b 2663a8e90b9bdaa4`. The final-tip run printed the same line, so no rebuild was needed.

Every break ran in the `mutate-ENG-237` scratch, created with `checkout.sh scratch ... mutate-ENG-237 <branch> <branch>` at 9dc08d9.
- The task checkout was clean and committed, so nothing was copied in.
- Provisioning: none. The tests use only stdlib Python and git, and `codegen` is empty.
- `tree-record.sh` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before and after. The two records match.
- A driver script (/tmp/implementer-ENG-237/mutate.py) applied each break to `scripts/rebase.sh`, ran `test_rebase.py`, then ran `git checkout -- scripts/rebase.sh && git diff --exit-code`.

Breaks (line numbers are in `scripts/rebase.sh` at the tip):
- **B-ms** (the base behavior and the rejected alternative): lines 217-222 read `list branch milestone status` and refuse `row_milestone != none`.
- **B-sa**: the same block, but it refuses `row_milestone == none`.
- **B-mst**: line 223 becomes `[[ $row_milestone != none || $row_status == in_review ]]`, so a milestone row skips the status check.
- **B-st**: delete line 223, the status check.
- **B-norow**: line 220 becomes `[[ $rows != *$'\n'* ]]`, which accepts zero rows.
- **B-many**: line 220 becomes `[[ -n $rows ]]`, which accepts two or more rows; the first row's status is read.
- **B-manyms**: line 220 accepts more than one row when the first row's milestone is not `none`, so the row-count check is skipped for milestone rows only.
- **B-state**: line 204, the merge-state check, becomes `if False:`.
- **B-statems**: the merge-state check at line 204 runs only when the branch's graph milestone, looked up before the Python block, is `none`. This skips it for milestone rows only.
- **B-dirty**: the line 204 tuple becomes `("BEHIND",)`.
- **B-behind**: the line 204 tuple becomes `("DIRTY",)`.
- **B-unlisted**: line 202, the stacked-above check, becomes `if False:`.
- **B-unlistedms**: the line 202 check runs only when the graph milestone is `none`. This skips it for milestone rows only.
- **B-oldtip**: the push on line 330 pushes `${tips[i]}` instead of `HEAD`.
- **B-baseonly**: the push on line 330 pushes `$new` instead of `HEAD`.
- **B-confail**: line 323 `stop conflict 3` becomes `stop failed 1`.
- **B-conpush**: a `push.sh ... "$new:refs/heads/$c"` is added before the conflict stop on line 323.
- **B-keep**: `return 0` is added after the abort in `cleanup()` (line 151), so the scratch is kept.

| Item | Kind | Break | Alternative substituted | Failing assertion |
|------|------|-------|-------------------------|-------------------|
| test_rebase.py:404 | test | B-ms | refuse milestone rows (base) | test_rebase.py:410 [M1] |
| test_rebase.py:404 "of any milestone" (milestone) | claim row | B-ms | refuse milestone rows | test_rebase.py:410 [M1] |
| test_rebase.py:404 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:410 [none] |
| test_rebase.py:404 "lands ... on the new base" | claim row | B-oldtip | push the unrebased tip | test_rebase.py:411 |
| test_rebase.py:404 "its own commits" | claim row | B-baseonly | push the base without the branch's commits | test_rebase.py:411 |
| test_rebase.py:406 row none | row | B-sa | | test_rebase.py:410 |
| test_rebase.py:406 row M1 | row | B-ms | | test_rebase.py:410 |
| test_rebase.py:414 | test | B-ms | refuse milestone rows | test_rebase.py:434 (M1, DIRTY) |
| test_rebase.py:414 "only an in_review row" | claim row | B-st | no status check | test_rebase.py:437 (none and M1, awaiting_merge) |
| test_rebase.py:414 "of any milestone" (status for milestone rows) | claim row | B-mst | milestone rows skip the status check | test_rebase.py:437 (M1, awaiting_merge) |
| test_rebase.py:414 "of any milestone" (merge state for milestone rows) | claim row | B-statems | milestone rows skip the merge-state check | test_rebase.py:437 (M1: CLEAN, UNKNOWN, DRAFT) |
| test_rebase.py:414 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:434 (none, DIRTY) |
| test_rebase.py:414 "reading dirty or behind" | claim row | B-state | any merge state accepted | test_rebase.py:437 (CLEAN/UNKNOWN/DRAFT x both) |
| test_rebase.py:414 "is pushed" | claim row | B-oldtip | push the unrebased tip | test_rebase.py:435 (DIRTY/BEHIND x both) |
| test_rebase.py:428 row none/awaiting_merge | row | B-st | | test_rebase.py:437 |
| test_rebase.py:428 row M1/awaiting_merge | row | B-mst | | test_rebase.py:437 |
| test_rebase.py:428 row none/no row | row | B-norow | | test_rebase.py:439 |
| test_rebase.py:428 row none/CLEAN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row none/UNKNOWN | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row none/DRAFT | row | B-state | | test_rebase.py:437 |
| test_rebase.py:428 row M1/CLEAN | row | B-statems | | test_rebase.py:437 |
| test_rebase.py:428 row M1/UNKNOWN | row | B-statems | | test_rebase.py:437 |
| test_rebase.py:428 row M1/DRAFT | row | B-statems | | test_rebase.py:437 |
| test_rebase.py:428 row none/DIRTY | row | B-dirty | | test_rebase.py:434 |
| test_rebase.py:428 row M1/DIRTY | row | B-ms | refuse milestone rows | test_rebase.py:434 |
| test_rebase.py:428 row none/BEHIND | row | B-behind | | test_rebase.py:434 |
| test_rebase.py:428 row M1/BEHIND | row | B-behind | | test_rebase.py:434 |
| test_rebase.py:465 | test | B-ms | refuse milestone rows | test_rebase.py:473 [M1] |
| test_rebase.py:465 "of any milestone" (milestone) | claim row | B-ms | refuse milestone rows | test_rebase.py:473 [M1] |
| test_rebase.py:465 "of any milestone" (standalone) | claim row | B-sa | refuse standalone rows | test_rebase.py:473 [none] |
| test_rebase.py:465 "is reported" | claim row | B-confail | report a conflict as `failed`, exit 1 | test_rebase.py:473 |
| test_rebase.py:465 "pushes nothing" | claim row | B-conpush | push before stopping | test_rebase.py:472 |
| test_rebase.py:465 "removes the scratch" | claim row | B-keep | | test_rebase.py:475 |
| test_rebase.py:514 | test | B-manyms | row-count check skipped for milestone rows only | test_rebase.py:522 [M1] |
| test_rebase.py:514 "two graph rows ... are a mismatch" | claim row | B-many | accept more than one row | test_rebase.py:522 [none and M1] |
| test_rebase.py:514 "of any milestone" (milestone) | claim row | B-manyms | row-count check skipped for milestone rows only | test_rebase.py:522 [M1] |
| test_rebase.py:514 "of any milestone" (standalone) | claim row | B-many | accept more than one row | test_rebase.py:522 [none] |
| test_rebase.py:516 row none | row | B-many | | test_rebase.py:522 |
| test_rebase.py:516 row M1 | row | B-manyms | | test_rebase.py:522 |
| test_rebase.py:526 | test | B-unlistedms | stack check skipped for milestone rows only | test_rebase.py:541 [M1] |
| test_rebase.py:526 "a PR stacked above ... is a mismatch" | claim row | B-unlisted | no stacked-above check | test_rebase.py:541 [none and M1] |
| test_rebase.py:526 "of any milestone" (milestone) | claim row | B-unlistedms | stack check skipped for milestone rows only | test_rebase.py:541 [M1] |
| test_rebase.py:526 "of any milestone" (standalone) | claim row | B-unlisted | no stacked-above check | test_rebase.py:541 [none] |
| test_rebase.py:528 row none | row | B-unlisted | | test_rebase.py:541 |
| test_rebase.py:528 row M1 | row | B-unlistedms | | test_rebase.py:541 |

The breaks that skip a check for milestone rows only are B-mst, B-statems, B-manyms, and B-unlistedms. Each one fails only on its `M1` subtest, which is the gap that Re-spec 3 names.

## Codegen, build, lint

- codegen: not set.
- build: not set.
- lint (`commands.lint`, with shellcheck present at /usr/bin/shellcheck): passes. That includes `bash -n`, `py_compile`, shellcheck, test_allow_coverage (19 OK), test_load_budget (4 OK), and migration-check.
- `git status` is clean. The diff against the base holds only the ticket's files.

## Invariant check

- Rules agree across agents: no prompt changed in this pass. The earlier branch prose stands.
- Merging stays gated: unchanged. The script still pushes only an `in_review` row, and the tests now prove that for milestone rows too.
- Plugin paths stay portable: no command or agent path was touched.

## Unverified assumptions added

None.

## Defects fixed in code this ticket changes

- tests/acceptance/test_rebase.py: commit 0f98626 had dropped the milestone refusal cases. They are restored, and the `M1` subtests of the four milestone-only breaks now fail.

## Out-of-scope findings

None.

## Notes

- The task checkout's `origin/main` has moved past the branch's merge-base b56e3a0. The ticket did not ask for a merge, so the branch was not updated to it.

## Verdict

verdict: needs_review
tip: 9dc08d92c0227cab6e6a1126ac442f5b2fd1409b

# Tech-lead: batch ENG-237-ENG-237

## Decision

OPENED. No blockers and no untested hotspots. The hotspot from report 3 is closed: commit 9dc08d9 runs every fork-form refusal case for an `M1` row as well, and I confirmed by mutation that the test now catches the break.

- https://github.com/NicholasKChoi/code-factory/pull/328 - base `main` - new - head `9dc08d92c0227cab6e6a1126ac442f5b2fd1409b`

### Merge risk
**high** - an allow-listed script now force-pushes a wider set of PRs (milestone PRs), and reverting this does not undo pushes it already made.

### Review focus
- [`scripts/rebase.sh:214-224`](https://github.com/NicholasKChoi/code-factory/pull/328/files#diff-f5410281afaafce8468ac3b84a6bb200a4e1e334f659a4422c07066780a1d0aaR214-R224) - with the milestone check gone, this graph-row check is all that keeps a force push off a milestone PR the owner is reviewing or merging (`awaiting_merge`). If the row count or status check broke, that PR would be rewritten under them - check that the awk match on the branch column and the status read still use the right columns now that `milestone` is not listed - pinned by [`tests/acceptance/test_rebase.py`: test_only_an_in_review_row_of_any_milestone_reading_dirty_or_behind_is_pushed](https://github.com/NicholasKChoi/code-factory/pull/328/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR414-R439) and [`tests/acceptance/test_rebase.py`: test_two_graph_rows_of_any_milestone_for_the_branch_are_a_mismatch](https://github.com/NicholasKChoi/code-factory/pull/328/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR514-R524)

## Reviewed

- Range `f0f3f89..9dc08d9` (0f15c86 fix, 4a36080 test, 0f98626 test, 9dc08d9 test). Base `origin/main`. The merge base is f0f3f89; origin/main is now at b56e3a0, one commit ahead (drive-end footer: docs/guide.md, hooks, drive-end.py). `git merge-tree` of origin/main and the branch merges cleanly, so the PR opened against `main` as it is.
- 10 files. Hand-written: +32/-33 (scripts/rebase.sh +7/-8, the rest prose). Tests: tests/acceptance/test_rebase.py +68/-50.
- Invariants:
  - Merging stays gated: no new create, ready, or merge path. The force push is still gated by a single `in_review` row, a `DIRTY`/`BEHIND` merge state, a PR based on the base branch, and no PR stacked above.
  - Rules agree across agents: a search of agents/, commands/, pipelines/, references/, docs/, README, and drive-loop.sh finds no remaining claim that base-behind rebasing is standalone-only. `merge.sh refresh` stays `milestone=none`, which the ticket puts out of scope.
  - Plugin paths stay portable: holds.
- Open questions: none.
- Hotspot pin:
  - ForkTest ran at the tip: 13 tests OK.
  - Mutation in the scratch, reset afterwards: the status check was skipped for rows whose milestone is not `none`. Result: test_only_an_in_review_row_of_any_milestone... failed on (milestone='M1', case='awaiting_merge').
- Stack check: one member, based on `main`, and its diff holds only ENG-237 commits. No PR existed before this run, so I pushed with push.sh, ran `pr.sh create` (#328), and set the body with `pr.sh body`.

## Non-blocking notes

- Step 0.5 now also selects the bottom PR of a milestone stack (or a mid-stack PR) when it reads `DIRTY`/`BEHIND`. `rebase.sh` refuses it with exit 4 (stack check), so the base-behind caller lists it under Needs you and logs `behind: failed`. That repeats once per base move. The ticket accepts this: stacked milestone PRs stay a base mismatch. It does mean more owner handoff items while a milestone stack conflicts with the base. Before this change, such a PR got no signal at all.

## Verdict

verdict: OPENED
pr: ENG-237 328 9dc08d92c0227cab6e6a1126ac442f5b2fd1409b new

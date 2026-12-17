# ENG-237 acceptance-test report

Branch eng-237-rebase-conflicting-milestone-prs, tip 4a360804353aa734ebd0da4734e9427e2f14bbfc.

## Tests written

None. The implementer's `ForkTest` changes in `tests/acceptance/test_rebase.py` already cover every
criterion observable through the `rebase.sh` boundary, so I added nothing.

- Milestone `none` and `M1` rows are pushed when behind (`test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base`).
- Refusal table runs for both milestones: awaiting_merge, no row, CLEAN, UNKNOWN, DRAFT refuse; DIRTY and BEHIND push.
- Two graph rows and a PR stacked above are mismatches for either milestone.
- A conflict (exit 3) is reported the same for either milestone, with nothing pushed and the scratch removed.

## Run

One `run.sh` command in the task checkout (`commands.acceptanceSetup` is empty):
`test_rebase.py` ran 24 tests, all OK, and `test_load_budget.py` ran 4 tests, all OK. The diff does not touch
`test_load_budget.py` or `MANAGE_LIMIT`. Commit: none made; tip unchanged. Lint: `py_compile` of the spec is OK.
The full `commands.lint` was not run because I changed no files.

## Skipped tests

None.

## Mutation checks

All ran in the `mutate-eng-237` scratch, with `scripts/rebase.sh` reset after each break (`git diff --exit-code`
clean). No provisioning was needed, since the harness is stdlib Python and bash. The task checkout's
`tree-record.sh` output was an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`,
both before and after, so the two match.

- `rebase.sh:222` (fork-form row check), alternative: refuse a milestone other than `none`, as the base did.
  M1 fails on its own check in the push test, the conflict test, and the refusal table rows awaiting_merge, DIRTY and BEHIND.
- `rebase.sh:223`, alternative: skip the status check for milestone rows only. Fails on
  `milestone='M1', case='awaiting_merge'`.
- `rebase.sh:205` merge-state tuple, add `CLEAN`: fails on the CLEAN rows for both milestones.
- Same tuple, add `UNKNOWN` and `DRAFT`: fails on those rows for both milestones.
- Same tuple, drop `DIRTY`: fails on the DIRTY rows. The break also caused unrelated failures, but the DIRTY rows
  failed on their own check.
- `rebase.sh:219` (rows count), accept more than one row: fails on the two-rows test for both milestones.
- `rebase.sh:201` (unlisted PR based on it), disabled: fails on the stacked-above test for both milestones.
- `rebase.sh:323` (conflict exit), 3 changed to 1: fails on the conflict test for both milestones.

The `no row` row is none-only (it skips M1 because a milestone row needs a row). It failed under the
two-rows and drop-DIRTY breaks.

## Failures

None.

## Criteria not expressed in this harness

Criteria 4 (prose in docs, prompts, and header comments) is review's, and a wording test is barred by CLAUDE.md.
Criterion 5 is covered by the existing `test_load_budget.py`, which passed.

## Verdict

verdict: PASS
tip: 4a360804353aa734ebd0da4734e9427e2f14bbfc

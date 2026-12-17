# Tech-lead: batch ENG-237-ENG-237

## Decision

NEEDS_SPEC (no PRs opened). Nothing pushed. The branch has no blockers, but it has one untested hotspot:
the change that lets a force push reach milestone PRs has no test showing that a milestone row in a
refused state still pushes nothing.

## Reviewed

- Batch: ENG-237, branch `eng-237-rebase-conflicting-milestone-prs`, tip `0f98626728c8a4c94e5bdf870930e947118a6548`,
  base `origin/main` (merge base `f0f3f8999136cfa79d710e14ca5d253ca4ddb023`). New task, standalone, risk high.
- Commits: `f0f3f89..0f98626` (0f15c86 fix, 4a36080 test, 0f98626 test, the last one from simplify).
- Files: 10. +76/-65 in total. The hand-written logic is `scripts/rebase.sh` (+6/-7: the fork-form graph
  check no longer reads `milestone`, and the header changes). The rest is prose in `commands/manage.md`, `agents/rebase.md`,
  `docs/guide.md`, `README.md`, `commands/init.md`, `commands/upgrade.md`, and the `scripts/allow.sh` and
  `scripts/pass-context.sh` headers, plus `tests/acceptance/test_rebase.py`.
- Checked:
  - INVARIANTS: Rules agree across agents. A search of agents/commands/pipelines/references/docs/scripts
    finds no standalone-only base-behind claim left. `merge.sh refresh` keeps `milestone none`, which the ticket puts out of scope.
  - Merging stays gated: no new create, ready, or merge path.
  - Plugin paths stay portable.
  - `commands/manage.md` is 176502 bytes, under `MANAGE_LIMIT` 180000, and `MANAGE_LIMIT` is unchanged.
  - Open questions: none.

## Blockers

None.

## Untested hotspot

The Review focus entry I would write for this `high` PR (it widens which PRs an allow-listed script
force-pushes, and a revert does not undo force pushes already made) is
`scripts/rebase.sh:216-224`, the fork-form graph-row check. After this change it is the only thing that
stops a force push onto a milestone PR that is `awaiting_merge`. How it could break: a milestone PR whose
owner is reviewing or merging it is rewritten under them.

Today that check is pinned only for `milestone=none` rows. Simplify's commit 0f98626 added
`if cause is not None and milestone != "none": continue` at `tests/acceptance/test_rebase.py:426`. It also
took the milestone loop out of `test_two_graph_rows_for_the_branch_are_a_mismatch` (line 514) and
`test_a_pr_stacked_above_the_child_is_a_mismatch` (line 523). As a result:
- No `M1` row runs the `awaiting_merge`, `CLEAN`, `UNKNOWN`, `DRAFT`, two-rows, or stacked-above refusal.
- Acceptance-test had mutation-proven these cases at 4a36080 (report ENG-237-acceptance-test-9: "skip the
  status check for milestone rows only. Fails on milestone='M1', case='awaiting_merge'"). That mutation now
  passes.
- Ticket criterion 2 and its Scope ("Add a case that a milestone row whose status is `awaiting_merge`,
  whose merge state is `CLEAN`, or whose PR has another open PR based on it still pushes nothing") are no
  longer met at the tip.

## Non-blocking notes

- The script code itself is milestone-agnostic and correct. The gap is test coverage only. Restoring the
  pre-simplify test shape at 4a36080 for these three tests (run every refusal row for both milestones,
  except `no row` for `M1`) closes it.
- Merge risk when opened: high. The factor is that an allow-listed script now force-pushes milestone PRs,
  and a revert does not undo pushes already made.

## Spec gaps

- ENG-237 - scripts/rebase.sh:216-224 - a milestone (`M1`) row that is `awaiting_merge`, or whose PR reads `CLEAN`, or has a second graph row or an open PR stacked above, could be force-pushed with no test failing, because the refusal cases now run only for `milestone=none` - in tests/acceptance/test_rebase.py ForkTest, drop the `milestone != "none"` skip at line 426 (keep skipping only `no row` for `M1`) and run `test_two_graph_rows_for_the_branch_are_a_mismatch` and `test_a_pr_stacked_above_the_child_is_a_mismatch` for both `none` and `M1`. Input: `standalone(milestone="M1", status="awaiting_merge")`, `standalone(milestone="M1", state="CLEAN")`, and the two-rows and stacked-above setups with an `M1` row. Expected: exit 4, refs unchanged, the same `base-mismatch B:` cause as the `none` row. The break it must catch: the status, merge-state, or stack check skipped for milestone rows only (the mutation acceptance-test proved at 4a36080) [mechanical]

## Verdict

verdict: NEEDS_SPEC

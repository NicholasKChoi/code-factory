# Tech-lead report: batch ENG-185-ENG-185

Decision: no blockers, no untested hotspots. Opened one draft PR.

## PR
- https://github.com/NicholasKChoi/code-factory/pull/254, base main, new, head 163485c005b3b6916cfbd19e638ef4447df119ca

## Merge risk
**medium** - changes the exit-code contract of `pr.sh create` (new exit 2 refusal and a graph read before `gh`), backward-compatible for valid bases; a revert undoes it.

## Review focus
- `scripts/pr.sh:122-146` - a graph parse that misreads a row (header or column drift) would wrongly refuse a valid PR or let a stacked one through - check the `| id |` header lookup and the `milestone` and `branch` column indexing - pinned by `tests/acceptance/test_pr.py`: test_standalone_pr_on_another_rows_branch_is_refused, test_batch_with_one_standalone_id_refuses_the_stacked_base, test_base_branch_and_milestone_ids_still_open (lines 94-120; assertions on exit code, stderr base name, and gh calls read)

## Reviewed
Range origin/main...eng-185-standalone-pr-base-check: 5 files, +78/-5 (scripts/pr.sh, tests/acceptance/test_pr.py, agents/tech-lead.md, commands/manage.md, docs/guide.md). Stack check passed (single task, base main). No ticket names a GitHub issue, so no Fixes line.

## Notes
- `pr.sh` runs the graph read for every `create`, so a missing or malformed TASK-GRAPH.md now fails `create` with exit 1 (`failed:` line); acceptable, since `title` already reads it.

## Verdict
verdict: OPENED
pr: ENG-185 254 163485c005b3b6916cfbd19e638ef4447df119ca new

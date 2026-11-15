# Tech-lead report: ENG-009 (Drive log totals the per-pass cost)

Decision: **no blockers, no untested hotspots - opened 1 draft PR**

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/32 - base `main`, head `eng-009-drive-log-cost-totals` at c3b7a2a33eb90b2b7f1e61748d667a6f865526b9, draft

### Merge risk
**low** - a revert fully undoes it; the log file has no parser, the change touches no public surface and no `criticalPaths` file, and acceptance tests pin the sums, the rounding, and the exit paths.

### Review focus
- [`scripts/drive-loop.sh:178-179`](https://github.com/NicholasKChoi/code-factory/pull/32/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R178-R179) - the script runs under `set -e`, so a cost token `add_cost` cannot parse makes `read` fail and kills the loop mid-drive with no stop or `ended` line, leaving the owner's answers unhandled - check that `summarize` (lines 130-132) only ever emits a finite number or `-` - pinned by [`tests/acceptance/test_drive_loop.py`: test_cost_totals, row "passes without a numeric cost add nothing"](https://github.com/NicholasKChoi/code-factory/pull/32/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR45-R51) (boolean, null, absent, and string costs; dropping the boolean check crashes the loop and fails the row)

## What I reviewed

- Range: origin/main (118c181)...c3b7a2a, 4 commits (51aa6af, 33d756d, cd89ba8, c3b7a2a).
- Files: scripts/drive-loop.sh (+31/-7), commands/manage.md (+2/-2), docs/guide.md (+2/-2), CHANGELOG.md (+3/-0), tests/acceptance/test_drive_loop.py (+123, new). Reviewable +38/-11 excluding the test.
- Read the full drive-loop.sh at the tip: every exit path that writes `ended` (no-change break, failed-pass break, pass cap) passes line 217 `total cost:` first; loop control lines are unchanged.
- Invariants: Rules agree across agents - the log format is stated consistently in the usage header, manage.md:677-678, guide.md:307; grep of agents/commands/pipelines/references/scripts/bot/hooks found no reader or parser of `reports/drive-*.md`. Merging stays gated - no `gh` in the diff. State upgrades - no REPO.md field, template, or state format change (the drive log is not parsed state), so no migration needed. No security, concurrency, or irreversibility concerns.
- Hotspot pinning: acceptance-test-1 mutation evidence shows removing the bool check crashes the loop and fails the row; removing quantize fails the 4-decimal row; resetting the sum fails the per-pass totals.

## Process notes

- The branch existed only locally (not on origin); I pushed it (`git push -u origin eng-009-drive-log-cost-totals`, no new commits).
- `gh pr edit --body-file` fails with the Projects (classic) GraphQL deprecation error; the body was set with `gh api -X PATCH repos/NicholasKChoi/code-factory/pulls/32 -F body=@<file>` instead.
- Stack marker used: `<!-- cf-stack -->` (as on PR 30).

## Non-blocking notes

- add_cost uses default Decimal context: a total of 1e24 or more makes `quantize` raise and, under `set -e`, ends the loop without `ended`. Unrealistic for USD pass costs (review-2 noted the same).
- The per-pass `cost=` field now prints `-` instead of raw `None`/`True` for non-numeric costs; disclosed, harmless since nothing parses the log.
- Out of scope (from suite report): REPO.md `commands.unit` comment says "71 tests"; runs report 67.

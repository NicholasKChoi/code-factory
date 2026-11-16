## Summary
The Final summary now runs the run-log sweep for stale-body items whose file the owner deleted, after the closing board check and before Needs you is built. Previously the sweep ran only at check points, so a file deleted after the session's last check point left its `needs-you:` line open and the Final summary listed an item the owner had already handled. The Final summary runs only that sweep: it retries no PATCH, deletes no file, and logs no `needs-you:` line. Non-goals: retry and head-moved behavior, the once-per-file rule, Batch gate and Auto-merge check points, Auto-merge qualification.

## Merge risk
**low** - prose-only change to `commands/manage.md` and the changelog; a revert undoes it and no script, schema, or critical path is touched.

## Review focus
No hotspots: prose-only change to one command file; no test can read manage.md, so the base reading of the Stale PR body and Final summary sections is the check.

## Reviewer guide
Reviewable change: +7/-5 LoC (`commands/manage.md`; the CHANGELOG entry excluded)
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/96/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - the Stale PR body sweep paragraph gains the Final summary as a second place it runs, the Final summary step list runs it after the closing board check, and the head-moved line names the Final summary as a place its `resolved:` line is logged. Verify the three statements agree and that Auto-merge text is untouched.

## Invariants and scope
Invariants touched: rules agree across agents (the check-point list now reads the same in the Stale PR body, head-moved, and Final summary text); merging stays gated (no gh pr step is added). Does not change Auto-merge qualification.

<!-- cf-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #96

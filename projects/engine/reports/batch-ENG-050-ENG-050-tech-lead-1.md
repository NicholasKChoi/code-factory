# Tech-lead gate: batch ENG-050-ENG-050

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/97, base main, new, head 4982c175d9f9a3d645486089f47633b7442e1ff8 (pushed via push.sh, plain push, new branch).

## Merge risk
**medium** - changes the stdout of a public script subcommand (`checkout.sh clean`, which the manager parses) by adding a line kind; backward-compatible, a revert undoes it, and no `criticalPaths` symbol (`read_rows`, `judge_checkout`, `clear_scratch_path`) changes.

## Review focus
- `scripts/checkout.sh:767-784` - miscount of stale admin dirs (relative gitdir, locked dir, empty file) - pinned by test_checkout.py StaleAdminDirTest.test_stale_dirs_are_counted_and_live_locked_ones_are_not
- `scripts/checkout.sh:792` - report runs before the root early return and any removal - pinned by StaleAdminDirTest.test_line_prints_on_every_path_and_leaves_the_admin_dirs_alone

## Reviewed
`git diff origin/main...eng-050-...`: 9 files, +196/-12 (scripts/checkout.sh, scripts/discovery.sh, commands/manage.md, agents/spec-gate.md, agents/ticket.md, CHANGELOG, 3 acceptance test files). I read the scripts and manage.md diffs in full. I did not read the agents and CHANGELOG diffs (4 lines each of fetch wording) because the shell tool kept failing; the review gates covered them.
Merge check: `git merge-tree --write-tree origin/main HEAD` was clean, so no conflict with ENG-048's change to manage.md; no rebase done.
Invariants: none violated (no REPO.md field or state format change, so no migration needed; no gh pr calls added to scripts; no absolute plugin paths).

## Non-blocking notes
- Q57 (print the prune line every pass vs once) is unanswered; the default (every pass) is implemented and documented in manage.md and the checkout.sh header.
- Three Preview checks (git >= 2.29 accepts --no-auto-maintenance; relative gitdir under git 2.48+; prune matches the count) are in the PR body.
- A failure to read the git dir in `report_stale_admin_dirs` exits 1 from `clean` before any removal; acceptable, before destructive steps.
- reports/pr97-body.md is a scratch input for the PR body.

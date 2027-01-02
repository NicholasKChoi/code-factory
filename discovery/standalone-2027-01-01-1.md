# Discovery report: standalone, 2027-01-01

Window: after base SHA 7eca17bf, watermarks ci=51434685647, issue=398, alerts=none.

## Checked
- CI on main: last 30 runs. One failure (53171184519, sha 1327961f), followed by later successes on main, so fixed. No item.
- Issues: `discovery.py uncovered` printed 410 only. Read it (below).
- Dependencies: Dependabot alerts disabled (403). Outdated check skipped (no direct-dependency signal).
- New debt and lint drift: not run (time-boxed; no PROJECT checkout created).

## Items
1. GitHub issue #410: Run the manager in a Claude Code cloud session
   - Pipeline: milestone, Priority medium, confidence standard.
   - Evidence: issue #410 (observed 2026-12-26/27: `gh pr` GraphQL 403 in cloud sessions, no state dir, local-only manager lock, branch delete refused). The scripts reconcile.py, pr.py, merge.py, automerge.py call `gh pr`. Done-when list and a design (global lock on a `code-factory-lock` branch) are in the issue.
   - Why: it adds visible behavior and needs design, and the lock piece protects two local machines too. The issue says to build the lock first as its own ticket.
   - Judgment remains on whether the owner wants it now, so it is not high.

## Not work
None.

## Watermarks
ci=53223963292
issue=410
alerts=none

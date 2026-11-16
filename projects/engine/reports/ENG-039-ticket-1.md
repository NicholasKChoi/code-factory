# ENG-039 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-039-stale-body-head-and-pass-change.md (lint clean)

Summary: one Chore ticket (component commands, about 40 LOC, no dependencies, Risk high, Priority low) covering both backlog items. The stale-body feature is integrated at origin/main.
- Drive loop: `fingerprint()` in scripts/drive-loop.sh gains `reports/pr-*-stale-body-*.md`, plus a test_drive_loop.py case for create-only and delete-only passes. The manage.md Fresh-session loop sentence lists only three of the inputs the script hashes, so the ticket fixes that too.
- Head SHA: tech-lead saves the file with the pushed head SHA in a first-line HTML comment. The manager PATCHes only when it equals `gh pr view --json headRefOid`. On a mismatch, or a file with no SHA, there is no PATCH. The file stays, so Auto-merge stays blocked, and a `needs-you:` line goes to the owner.
- Closing needs-you: the run log is append-only, so a successful retry or other closure appends a resolving line naming the PR. A resolved line is not listed under Needs you and does not count as open for Auto-merge.

Diagram: one flowchart (read, act, record) of the retry path and the loop's change check.

Open questions: none in the file. Two judgment calls the owner may want to change:
1. On a moved head the ticket keeps the file and blocks Auto-merge until the owner acts. Step 1 of the Batch gate skips a task once its head is recorded, so no automatic tech-lead rewrite follows. An alternative, re-running tech-lead for such a PR, is listed as out of scope.
2. The type is Chore as the manager set. The head-SHA rule changes an edge-path behavior of the mechanism, so Feature or Bug might fit better. Scope says the normal paths do not change.

Overlap: none found in open tickets. ENG-034 is integrated (#81), so there is no dependency.

Checks: ticket-lint passes. The mutation criterion was not run, because the new test does not exist yet. No scratch checkout was made.

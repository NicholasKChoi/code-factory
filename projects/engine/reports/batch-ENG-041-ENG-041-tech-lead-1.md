# Tech-lead: batch ENG-041-ENG-041

## Decision

PASS - draft PR opened.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/91 - base `main` - new - head cdb41d03a30e73a12254c0901188e205193c489b (branch eng-041-stale-body-retry-failed-log-once)

  ## Merge risk
  **low** - prompt prose only; a revert fully undoes it, and it touches no public surface and no `criticalPaths` symbol

  ## Review focus
  No hotspots: a two-bullet prose change to how often one log line is written. The stale-body file, not the log line, keeps blocking Auto-merge, so a misread of the new rule can at worst duplicate or omit a Needs you line.

## Reviewed

- Commit range: origin/main...cdb41d0 (d28c18b, 204c6cc, cdb41d0)
- Files: commands/manage.md (+10/-5), CHANGELOG.md (+4)
- LoC: +14/-5
- Checked: the new Once-per-file rule against the Open rule (manage.md:950-954), the Final summary (manage.md:230-231), the Auto-merge conditions (manage.md:969-971), and tech-lead.md:95-104. All agree. A grep of agents/, commands/, pipelines/, references/, and docs/ for `retry failed`, `body retry`, `head moved after`, and `once-per-file` finds no other statement. Rework 1's fix (a resolved line closes every earlier line, never a later one) is present in substance.
- Invariants: Rules agree across agents and Merging stays gated both hold. The file still blocks Auto-merge, and no new merge path was added. No state format change, so no migration is needed.

## Non-blocking notes

- none

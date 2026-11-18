# ENG-086 ticket 7 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-086-stale-body-path-by-script.md

Folded in spec-gate 6: Scope now says that at each Stale PR body check point (Batch gate entry included, with or without a stale-body file) the manager reads `gh pr view <n> --json state` for each PR with an open `unsaved` line and closes it `merged` or `closed` without a PATCH. The Final summary sweep stays read-only. Added a `## Batch gate` required-text row for the read, a (respec 2) scenario criterion, and named the `TECH_LEAD_REQUIRED` failed-call row as the pin. Appended `## Re-spec 2`. Lint passes. No diagrams changed, no open questions, no overlap.

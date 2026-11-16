# Tech-lead report: batch ENG-043-ENG-043

Decision: no blockers, no untested hotspots. Draft PR opened.

- https://github.com/NicholasKChoi/code-factory/pull/90 (base main), new, head 375ad21120c1734c136f87b979d9bdb2eebbbb7d

## Merge risk
**low** - prompt wording only; a revert fully undoes it, no public surface or critical path is touched.

## Review focus
No hotspots: documentation wording in two agent prompts plus a changelog entry.

## Reviewed
origin/main...eng-043-stackmarker-source: agents/tech-lead.md, agents/rebase.md, CHANGELOG.md; +7/-2. Checked that common.md (PROJECT.md skipped for rebase) agrees with rebase's single-field read, that PROJECT.md and templates/PROJECT.md carry `stackMarker`, and that no other agent or command text calls it a REPO.md value. Invariants (rules agree across agents, state upgrades, plugin paths) not violated.

## Non-blocking notes
- The rebase.md step 2 line is slightly over the wrap width.
- The body's stack footer marker uses the project's value `cf-stack`.

# Tech-lead gate: batch ENG-067-ENG-067

## Decision

PASS - draft PR opened. No blockers, no untested hotspots.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/117 - base `main` - new - head 29499afaad08fdc00c79260b7081770c1d65c2e8 (branch eng-067-standalone-ticket-stage-same-file-serial)

### Merge risk
**low** - prose-only change to the ticket stage's launch order; a revert restores parallel launch, and it touches no public surface, schema, script, or `criticalPaths` symbol

### Review focus
No hotspots: prose-only launch-order rule with no code path; the only new state it produces is a `dependsOn` between two standalone rows, which the existing standalone delivery rule (ready only when every `dependsOn` is integrated) already handles.

## Reviewed

- Range: 17d7a1f1276e4574a6d685f4cb191f80b0d18700...29499afaad08fdc00c79260b7081770c1d65c2e8 (2 commits: d343a1e, 29499af)
- Files: CHANGELOG.md, agents/ticket.md, commands/manage.md, pipelines/docs.md, pipelines/standalone.md
- LoC: +57/-9 total; +50/-9 reviewable (CHANGELOG excluded)
- Checked: Rules-agree invariant (launch order identical in both pipeline files; manage.md step 0 and the parallel-launch rule defer to them; ticket.md sibling read agrees; no remaining "in parallel" statement for tagged items in commands/, pipelines/, agents/, references/, docs/); standalone and docs delivery already gate on `dependsOn` integrated; no relaunch or dangling-`dependsOn` prose remains; Merging stays gated untouched; no secrets, scripts, migrations, or criticalPaths.
- Issue line: only ENG-067 names `GitHub issue #115` among tickets; body carries `Fixes #115`.
- Stack footer: standalone PR, no open PR in its dependency chain (ENG-068 depends on it but has no PR); footer lists #117 only.

## Non-blocking notes

- commands/manage.md:165 says "except the ticket stage" without qualifying standalone/docs; the milestone pipeline also has a ticket stage with its own wave rule (pipelines/milestone.md:124). The sentence names the standalone/docs files, so the reading is recoverable, but "the standalone and docs ticket stages" would be unambiguous.
- The PR body ends with a Claude Code attribution line after the stack footer; a later footer regeneration will drop it, which is harmless.

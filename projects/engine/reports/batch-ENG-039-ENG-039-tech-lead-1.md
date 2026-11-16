# Tech-lead: batch ENG-039-ENG-039

## Decision
APPROVED - draft PR opened.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/83 - base `main` - new - head f3e0d777da987d0edce1eeda2dc5d478283a763c

### Merge risk
**medium** - changes when the `drive-loop.sh` CLI stops and adds a condition to the Auto-merge rule; both stay backward-compatible (the new rule only blocks more), and a revert undoes them.

### Review focus
No hotspots: the only code change is one added glob in `fingerprint()` ([`scripts/drive-loop.sh:85-86`](https://github.com/NicholasKChoi/code-factory/pull/83/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R85-R86)). The create-only, delete-only, and untouched cases in `tests/acceptance/test_drive_loop.py` (`test_stale_body_file_counts_as_change`) pin it. The rest is manager prose, and each misreading of it fails safe: the file stays and Auto-merge stays blocked.

## Reviewed
- Range `origin/main` (59930c4)...f3e0d77, 2 commits (2934e49, f3e0d77), stack check OK (single task on main).
- Files: CHANGELOG.md, agents/tech-lead.md, commands/manage.md, scripts/drive-loop.sh, tests/acceptance/test_drive_loop.py; +97/-21 total, reviewable +54/-18 (excludes tests and CHANGELOG).
- Invariants checked: Merging stays gated (no new gh pr create/ready/merge; Auto-merge only gains a block), Rules agree across agents (tech-lead.md and manage.md use the same `<!-- stale-body head: <SHA> -->` form and the same file path; no other agent, pipeline, reference, or doc names the stale-body file or the drive-loop input list), Plugin paths stay portable (no new paths). No criticalPaths symbol touched. No concurrency, security, or irreversibility concerns. No open questions in PROJECT.md.
- No Issue line: the ticket Source names no `GitHub issue #<n>`.

## Non-blocking notes
- The stale-body file format changed (new first-line SHA comment) with no migration. Files saved before this change get the head-moved owner route instead of being applied. The ticket scopes this deliberately, the feature is still Unreleased, and the files are transient reports, not a REPO.md field or a state layout.
- The acceptance stub writes `<!-- head: N -->` rather than the real `<!-- stale-body head: ... -->` form. This is harmless because the fingerprint hashes bytes only.
- The PR body file used for the PATCH was written in the scratch checkout and is removed along with it.

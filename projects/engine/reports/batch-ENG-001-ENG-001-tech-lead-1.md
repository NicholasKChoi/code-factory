# Tech-lead: batch ENG-001 (tech-lead-1)

**Decision: PASS - draft PR opened**

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/30 - base `main`, head `eng-001-acceptance-harness-fixture` at 57840cb6498b852970325e25103357529acea6e6 (draft)

### Merge risk
**low** - test and docs only; a revert fully undoes it, no public surface or critical path is touched, and the fixture's own behavior is pinned by `test_fixture.py`.

### Review focus
No hotspots: the change adds test code only, with no production code path. The fixture's isolation (env scrubbing, stub `gh`, private git config, cleanup) is pinned by `test_fixture.py`.

## What I reviewed

- Range: `origin/main` (d0b15a2) ... 57840cb, 4 commits (3b63bfa, 025c756, 19fa5e5, 57840cb), all ENG-001. Single-branch stack; stack check trivially clean.
- Files: `.gitignore`, `CHANGELOG.md`, `CLAUDE.md`, `tests/acceptance/fixture.py`, `test_fixture.py`, `test_init_state.py`, `test_locate.py`. +415/-1 total; reviewable +147/-1 excluding the test cases (+268).
- Loaded: REPO.md, INVARIANTS.md, LESSONS.md (empty), PROJECT.md (Open questions: none), MILESTONES.md M1 Safety and contracts, ticket ENG-001, review-2, simplify-1, suite-1.
- Blocker checks: no invariant paths touched (agents/commands/pipelines/references/templates/migrations/scripts/bot untouched); no irreversibility; no concurrency; security: `gh` is stubbed first on PATH, origin is a local bare repo, git config is private, so tests cannot reach GitHub or the user's git identity; no criticalPaths symbol touched; no open question answered; no contract change.
- Ticket `Unverified assumptions: none`, so no Preview checks section.

## Process notes

- The branch was not on origin (simplify committed 57840cb without pushing). I pushed it with `git push -u origin eng-001-acceptance-harness-fixture`; no new commits.
- `gh pr edit --body-file` fails on this repo with the Projects (classic) GraphQL deprecation error. I set the body via `gh api --method PATCH repos/NicholasKChoi/code-factory/pulls/30 -F body=@<file>` instead. Later tech-lead runs will hit the same error.
- Ticket `On merge` items (state REPO.md `acceptanceHarness`, `commands.acceptance`, `commands.lint` adding `tests/acceptance/*.py`, Scripts checklist line) are for the manager after merge. Until then, `CLAUDE.md` names `commands.acceptance` with a value that REPO.md does not yet hold (suite-1 also flagged it).

## Non-blocking notes

- `fixture.py` copies `os.environ` without removing `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`. If the suite is ever run from a git hook, which sets these, the fixture's `git commit`/`worktree add` calls would act on the real repo. Nothing runs it from a hook today. Review 1 also noted this. Worth scrubbing these in a follow-up ticket before any hook runs the suite.
- Review 1 noted that the two legacy-dir tests in `test_locate.py` could be one table test.

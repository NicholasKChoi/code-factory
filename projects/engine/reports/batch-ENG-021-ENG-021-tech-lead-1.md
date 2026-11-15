# Tech-lead batch ENG-021-ENG-021

## Decision
OPENED. No blockers, no untested hotspots.

## PRs (bottom to top)
- https://github.com/NicholasKChoi/code-factory/pull/62 - base `main` - new - head ba88db8d4f7bc9b8330f02935dd5bd1efa7b2ced (draft)

### Merge risk
**high** - security-relevant code: the HTTPS retry hands the `gh` CLI token to git as a credential helper for a URL derived from origin.

### Review focus
- [`scripts/push.sh:68-71`](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-4edb140bea30e1088dabf5a430f202a090c73a12f5221758299ad87801bec06fR68-R71) - the retry requests the `gh` token for the host in the derived HTTPS URL and pushes as the `gh` identity; pushing to the URL instead of the `origin` remote would make every rebase lease push fail as stale info - check the override is `pushInsteadOf` scoped to this command and the remote stays `origin` - pinned by [`tests/acceptance/test_push.py`: test_unreachable_ssh_retries_over_https_and_lands](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-6c02e2e72b3b7a312d3d340fa6c40ec1da76b527bb6f0d5bff892c7c37db890eR110-R124) and [test_bare_lease_push_lands_on_https_retry](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-6c02e2e72b3b7a312d3d340fa6c40ec1da76b527bb6f0d5bff892c7c37db890eR184-R198)
- [`scripts/push.sh:58-60`](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-4edb140bea30e1088dabf5a430f202a090c73a12f5221758299ad87801bec06fR58-R60) - a retry on exit 1 would rerun a rejected push and blur the non-fast-forward and lease-failure signals tech-lead and rebase stop on; dropping 124/137 would leave a hung SSH push failing with no fallback - check only 124, 137, and 128 trigger the retry - pinned by [`tests/acceptance/test_push.py`: test_remote_rejection_exits_1_and_is_never_retried](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-6c02e2e72b3b7a312d3d340fa6c40ec1da76b527bb6f0d5bff892c7c37db890eR159-R182) and [test_hanging_transport_is_killed_and_retried](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-6c02e2e72b3b7a312d3d340fa6c40ec1da76b527bb6f0d5bff892c7c37db890eR200-R214)
- [`scripts/push.sh:37-43`](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-4edb140bea30e1088dabf5a430f202a090c73a12f5221758299ad87801bec06fR37-R43) - a wrong host or a kept port in the HTTPS form sends the retry (and the credential request) to the wrong endpoint - check the host is origin's and the port and `.git` suffix are handled - pinned by [`tests/acceptance/test_push.py`: test_https_conversion_forms](https://github.com/NicholasKChoi/code-factory/pull/62/files#diff-6c02e2e72b3b7a312d3d340fa6c40ec1da76b527bb6f0d5bff892c7c37db890eR126-R145)

## What I reviewed
- Range origin/main (2060a3a)..ba88db8, 3 commits: d6f65ad, ec53492, ba88db8.
- Files: scripts/push.sh (+82), tests/acceptance/test_push.py (+218), agents/tech-lead.md, agents/rebase.md, agents/babysitter.md, agents/debugger.md, pipelines/debug.md, docs/guide.md, CHANGELOG.md. Total +311/-7; reviewable +93/-7 excluding tests.
- Invariants checked: Rules agree across agents (`git grep "git push"` in agents/commands/pipelines/references/docs finds no remaining bare code-branch push; tech-lead's non-fast-forward stop still holds because exit 1 is never retried), Merging stays gated (script pushes or deletes only), Plugin paths stay portable (all calls use `${CLAUDE_PLUGIN_ROOT}/scripts/push.sh`). No criticalPaths symbol touched; no REPO.md or state format change.
- `bash -n` and `shellcheck -S warning` on scripts/push.sh: clean. Acceptance run not repeated (acceptance-test report: 9/9 pass with mutation kills).
- Stack check: single branch on main, diff contains only this task.

## Non-blocking notes
- Retry after a timeout whose first push actually landed: for a rebase `--force-with-lease=<child>` push, git was killed before updating `origin/<child>`, so the retry's lease is stale and exits 1 even though the remote holds the new tip. It fails loud (rebase reports it), not silently; a manager seeing a lease failure after "retrying over HTTPS" should re-fetch before treating it as a real conflict. Same for `--delete debug/<id>` (retry reports a missing ref).
- An exit 128 caused by SSH permission denial (key lacks write access) now retries as the `gh` identity, which may have access the SSH key lacks. Intended by the ticket; worth knowing for repos with deploy keys.
- `gh pr edit` failed with the GitHub Projects (classic) GraphQL deprecation error; I set the body with `gh api -X PATCH repos/.../pulls/62` instead. Other agents using `gh pr edit` (rebase footer bookkeeping) will hit the same error on this gh version.
- Preview checks in the PR are manual sandbox checks (the repo has no preview deploy), one per ticket Unverified assumption.

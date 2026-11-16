# Tech-lead: batch ENG-056-ENG-056

## Decision

OPENED. No blockers, no untested hotspots.

## PRs (bottom to top)

- ENG-056: https://github.com/NicholasKChoi/code-factory/pull/106, base `main`, new, draft, head pushed `1fb16d6846edd5493150f4360fe7e17d3836b1e1`. The body was set with `gh api` PATCH and returned that head.

  ## Merge risk
  **medium** - changes the factory's merge command and adds a class to the run-log decline-line vocabulary that the repeat rule and Final summary read; backward-compatible, and a revert undoes it.

  ## Review focus
  No hotspots: prose-only change in which every new path fails closed; a pin that does not match the PR head makes GitHub refuse the merge, and a refused merge is not retried and leaves the PR open.

## Reviewed

- Range `a19f696..1fb16d6`: 2 commits, merge-base with `origin/main` a19f696, which already contains ENG-054's decline-line prose.
- Files: `commands/manage.md` (+46/-12), `CHANGELOG.md` (+6).
- Checked against the invariants:
  - Merging stays gated: no new merge or un-draft path. The existing Auto-merge path only gains a head precondition.
  - Rules agree across agents: Batch gate step 5, babysit GREEN, and open-PR pass step 3 each point at Auto-merge Head pin. Grep of `gh pr merge` and the decline classes across agents/, commands/, pipelines/, references/, and scripts/ found no stale statement. The `allow.sh` rule `Bash(gh pr merge *)` already covers the new flag.
  - State upgrades: none needed. Run-log lines are not a template or state-file structure, and the new class reads as a different class under the repeat rule.
- Commit messages carry no ticket ids or PR numbers.
- The PR body has no issue line: the ticket's Source names no `GitHub issue #<n>`.
- Preview checks: one entry, from the ticket's unverified assumption that `--match-head-commit` refuses a merge, also together with `--admin`.

## Non-blocking notes

- The open-PR pass pin is parsed from the `checks-evidence.sh` line `qualified at <sha>`. `tests/acceptance/test_checks_evidence.py` asserts that the head appears in stdout, but not the `qualified at` wording. If that wording changes, the parse drifts silently. Consider adding an assertion on the wording (follow-up, out of scope).
- ENG-051 (`eng-051-auto-upgrade-state-in-manager-pass`) also edits `commands/manage.md`. Expect a rebase or conflict for whichever merges second.
- The manager should record `openPRs.106.headSha = 1fb16d6846edd5493150f4360fe7e17d3836b1e1`.

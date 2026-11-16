# Tech-lead gate: batch ENG-049-ENG-049 (run 2)

## Decision

**APPROVE - draft PR opened.** I found no blockers. The run-1 untested hotspot (the checks-evidence prose) is now `scripts/checks-evidence.sh`, and the acceptance tests pin it. I ran `test_checks_evidence.py` in the scratch: 7 tests, OK.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/98 - base `main` - **new** - head aad37f4b6bfd40028ba41dc5f13134295d4fbcc3 (draft)

### Merge risk
**high** - security-relevant: it adds an unattended path into `gh pr ready` and `gh pr merge --admin` (past branch protection) for PRs opened in earlier passes, and a revert does not undo merges already made under it.

### Review focus
- [`scripts/checks-evidence.sh:32-62`](https://github.com/NicholasKChoi/code-factory/pull/98/files#diff-46870f8dc3e1f8e913483f29004ae543fb3c281dd95bf7828bd4cf296fda1b88R32-R62) - this exit code is the only checks evidence before an `--admin` merge. If it accepts a GREEN logged at an older head, a GREEN logged for another PR, or a stale recorded head, or if it maps a `ci-wait.sh` failure to 0, a head whose checks never passed merges into `main` - check that the GREEN grep is anchored on both the PR number and the full current SHA, and that every path other than the two qualified ones exits non-zero - pinned by [`tests/acceptance/test_checks_evidence.py`: test_decisions](https://github.com/NicholasKChoi/code-factory/pull/98/files#diff-f9aec50053ae97b984410d720f2f193a1626090a091295e576a2c447550ca9eaR61-R98)

The PR body source is at /home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/batch-ENG-049-ENG-049-pr-body.md. It carries `Fixes #71` because ENG-049 is the only ticket that names GitHub issue #71. It has five Preview checks, one per ticket Unverified assumption.

## Blockers

None.

- Invariants:
  - Merging stays gated holds. The pass merges only through Auto-merge, whose conditions and sequence are unchanged. `checks-evidence.sh` is read-only: it calls only `gh pr view` and `ci-wait.sh`.
  - Rules agree across agents holds. The GREEN line writer (manage.md:1083) and the script's reader agree.
  - State upgrades holds: no REPO.md field or state format changed.
  - Plugin paths holds: manage.md calls `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.
- The script fails closed in every branch I traced:
  - A failed or non-hex `gh pr view` exits 1.
  - A grep read error counts as no match.
  - With `babysit` false it exits 3.
  - `ci-wait.sh`'s exit passes through unchanged, so a non-zero stays non-zero.
  - A wrong recorded head can only narrow the evidence, because a GREEN must equal the current head from GitHub either way.
- Security: the new `allow.sh` rule allows only a read-only script. There are no secrets.
- There is no new concurrency beyond the same-session babysit skip, and no irreversibility in the diff itself.
- No open question was answered: PROJECT.md Open questions is "None yet".

## Reviewed

- Range: origin/main..aad37f4, 6 commits (86f9467, 06cc700, 1d9efc9, a006e40, 6086b19, aad37f4).
- Files and line counts:
  - `commands/manage.md` +82/-14
  - `scripts/checks-evidence.sh` +62
  - `tests/acceptance/test_checks_evidence.py` +166
  - `CHANGELOG.md` +14
  - `scripts/allow.sh` +3/-2
  - `pipelines/retro.md` +4/-1
  - `docs/guide.md` +2/-1
- Total: +333/-18. Reviewable: +167/-18, excluding the test file.
- What I read: the full rework diff since a006e40, `scripts/ci-wait.sh`, and the manage.md sections Open-PR pass, Auto-merge, Mode `babysit`, and the intake and `next` hunks.

## Non-blocking notes

1. Commit aad37f4's subject contains a ticket id ("ENG-049 rework 4"), which breaks shipped-artifact hygiene. With squash merges, GitHub's default squash message lists the commit subjects, so trim it at merge time or reword it in a later rebase.
2. The run-1 notes still stand:
   - Auto-merge's `gh pr merge` has no `--match-head-commit`, so a push that lands between the evidence and the merge goes in unchecked. This is pre-existing and affects all callers. It is a backlog candidate.
   - With `maxMergeRisk` empty, step 3 can still spend up to 5 minutes of `ci-wait.sh` per candidate.
3. `test_7_..._leave_no_process` checks only elapsed time, not that the `gh` child is gone after `timeout` kills `ci-wait.sh`. The name claims more than the test asserts.
4. The tests leave files unclosed (`open(...).read()`), which raises ResourceWarnings only.
5. I wrote the PR body input file to reports/batch-ENG-049-ENG-049-pr-body.md. It is not a report and can be deleted.

# Tech-lead: batch ENG-250-ENG-250

## Decision

No blockers and no untested hotspots. I opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/343 - base `main` - new - head `3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43`

## Merge risk
**medium** - it changes the manager's Batch gate step 1 contract (which tasks get pushed and on which base), but the change is backward-compatible and a revert undoes it (the sync record is a transient, gitignored file).

## Review focus
- [`scripts/batch.py:387-393`](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-955a3d9e5acf3474220b5f9d9f02e2db03168ee803c7058911585cfa238ea3a9R387-R393) - if the own-commit check passes wrongly, a task whose sync rewrote or dropped one of its commits is pushed to its PR - check the skip conditions (record tip, recorded head) and that an `error` record fails - pinned by [`tests/acceptance/test_batch.py`: test_own_commit_check](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-44f70e2b7e3ff1195ee2b55f04ddb64a9b3baed677230cdff709baf586c44a01R343-R363)
- [`scripts/batch.py:455-464`](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-955a3d9e5acf3474220b5f9d9f02e2db03168ee803c7058911585cfa238ea3a9R455-R464) - if an update accepts a moved dependency as base-only, or prints the wrong `<base>`, the PR stacks on the wrong branch or carries another task's commits - check the order of dependency reasons and the base pick - pinned by [`tests/acceptance/test_batch.py`: test_decision_table](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-44f70e2b7e3ff1195ee2b55f04ddb64a9b3baed677230cdff709baf586c44a01R207-R256)
- [`scripts/batch.py:329-353`](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-955a3d9e5acf3474220b5f9d9f02e2db03168ee803c7058911585cfa238ea3a9R329-R353) - if the head fill overwrites a present head or records a merged PR's head, an update looks like a same-head task and is skipped without being pushed - check that only absent heads of OPEN PRs are written and that other checkpoint keys are kept - pinned by [`tests/acceptance/test_batch.py`: test_fills_only_absent_open_heads_of_candidates_and_their_dependencies](https://github.com/NicholasKChoi/code-factory/pull/343/files#diff-44f70e2b7e3ff1195ee2b55f04ddb64a9b3baed677230cdff709baf586c44a01R114-R140)

## Reviewed

- Commit range: `3ddccee5..3c2564a0`, 2 commits (`96434936` feat, `3c2564a0` test).
- Files:
  - `scripts/batch.py` +519
  - `tests/acceptance/test_batch.py` +427
  - `commands/manage.md` +45/-80
  - `agents/tech-lead.md` +1/-1
  - `commands/upgrade.md` +1
  - `docs/guide.md` +1/-1
- Reviewable LoC: about +567/-82, tests excluded.
- Checked against these invariants:
  - Merging stays gated: the script runs only `gh pr view` and git `rev-parse`, `log`, and `patch-id`. It never pushes.
  - Plugin paths stay portable: both new calls use `${CLAUDE_PLUGIN_ROOT}`.
  - Rules agree across agents: the tech-lead.md, step 2 and step 4 pointers, Recorded PR head, the upgrade.md list, and the guide.md BATCH row all agree with the script header.
  - State upgrades: no state format changes. The sync record is a transient file under the gitignored `worktreeRoot`.
- Checked against the M6 Safety and contracts section: every rule that left the prose is stated in the script header. The calls fit the existing `Bash(python3 $scripts/batch.py *)` allow rule (`scripts/allow.sh:88`).
- I ran `tests/acceptance/test_batch.py` in the scratch: 13 tests OK.
- Base drift: `main` moved to `6c0bbb62` (it also edits `commands/manage.md`) after the branch was cut. `git merge-tree --write-tree origin/main <branch>` merges cleanly with no conflict, so no rebase is needed now. GitHub may still mark the PR behind its base.

## Non-blocking notes

- Two hand-offs stay in prose, as the ticket intended:
  - The manager must run each sync between `order` and `members`. A missed sync is caught by the step 4 re-check and by the non-fast-forward rejection of tech-lead's plain push.
  - The manager must re-read `checkpoint.json` after `order`.

  Neither is a Review focus entry: the harm a slip can do is bounded, and no test of the script can see either one.
- `order` skips the `gh` fill whenever a `headSha` key is present, even if its value is malformed. `state.recorded_head` then reads it as absent, so the task becomes an `update` and is never wrongly skipped. This is fail-safe.
- Test hygiene: `test_decision_table` and the other subTest loops call `self.setUp()` again without tearing down the earlier scratch. This may leave temp dirs behind and is not a correctness issue.
- The PR body file was written into the scratch checkout, which is removed below.

## Verdict
verdict: OPENED
pr: ENG-250 343 3c2564a0dbc1fe39b2fcfc5b463820e76d0bde43 new

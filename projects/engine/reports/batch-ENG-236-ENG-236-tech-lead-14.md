# Tech-lead batch-ENG-236-ENG-236

## Decision

No blockers and no untested hotspots. I pushed the branch and opened one draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/326
  - Base: `main`
  - new
  - Head pushed: `df1047d816d3b0e610f7cc7b21b090d45544770d`

### Merge risk
**high** - a revert does not undo the base-merge commits `merge.sh refresh` has already pushed into open PR branches through GitHub's update-branch (an external side effect), and the change alters the manager's merge-retry pick.

### Review focus
- [`scripts/refresh.py:143-188`](https://github.com/NicholasKChoi/code-factory/pull/326/files#diff-70a825297605762372c8ad2acc03e4fd430ba68e2a9e8e41aa023495e637eae6R143-R188) - this writes to a live PR branch. A wrong selection or pin would merge the base into a PR it should not touch, or send the PUT again every pass. Check three things: the PUT is sent once and pinned to the head just read, a failure is never retried at the same base tip, and the head that results is recorded only after it is seen. Pinned by [`tests/acceptance/test_merge.py`: MergeRefreshTest.test_a_behind_head_gets_one_update_branch_put_and_the_new_head_is_recorded and test_a_failed_refresh_at_the_same_base_tip_blocks_only_that_tip](https://github.com/NicholasKChoi/code-factory/pull/326/files#diff-cd9e05b14e121aabd1d3382a974508c7a7e3ad27997866cd1cdaa81e427b4a86R383-R472)
- [`scripts/declines.py:84-98`](https://github.com/NicholasKChoi/code-factory/pull/326/files#diff-c34ab1480ef2c1909053a983477580eec078f2eb080d72b355831ce88e1b8ee6R84-R98) - an inverted or dropped head comparison would make a genuinely red PR fire a merge retry, with a `checks-evidence.sh` wait, on every pass, or would never retry it. Check that `fires` needs both a carried head and a recorded head, and that the two are different commits. Pinned by [`tests/acceptance/test_next.py`: MergePickTest.test_retryable_and_new_head_declines_pick_merge and test_declines_that_cannot_change_on_a_retry_keep_the_base_pick](https://github.com/NicholasKChoi/code-factory/pull/326/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R543-R605)

## Reviewed

- Range: `ace800b..df1047d` (merge base = `origin/main`), 4 commits.
- 10 files: +616/-47 in total, of which +297/-29 is outside tests.
- The new file is `scripts/refresh.py`. The other edited scripts are `declines.py`, `merge.sh`, and `allow.sh`. The edited docs and prompts are `commands/manage.md`, `init.md`, and `upgrade.md`, plus `docs/guide.md`. The edited tests are `tests/acceptance/test_merge.py` and `test_next.py`.
- Single-task batch. The stack check is trivial: base `main`, and the diff holds only this task's work. ENG-234 and ENG-238 are integrated, so no other PR is open in the stack.

Invariants checked:
- **Merging stays gated:** holds. The only GitHub calls are `pr view`, `api compare`, and `api -X PUT .../update-branch`. The script never readies or merges a PR.
- **Rules agree across agents:** holds. The decline-class statements in manage.md, the merge.sh header, the declines.py header, and the guide all agree.
- **Plugin paths stay portable:** holds. manage.md calls `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`.
- **State upgrades are never skipped:** not touched. `openPRs.<PR>.headSha` already exists.

Interaction check: a PR branch that now holds an update-branch merge commit is handled by the existing Rebases base-behind "Merge form". It runs `checkout.sh task`, then `rev-list --merges` (manage.md:2010-2017), so `rebase.sh` never linearizes the merge away.

## Non-blocking notes

- **Bash timeout:** `commands/manage.md:1255` gives the `merge.sh refresh` call no Bash tool timeout. The push path can run past the default 2 minutes: 12 reads x 5 s, plus gh calls of up to 120 s each.
  - If the call is killed after the PUT, nothing is logged for that PR that pass. The next pass recovers through the `recorded` path.
  - Consider "with a Bash tool timeout of 600000 ms".
- **Concurrent checkpoint writes:** `scripts/refresh.py:79-92` rewrites `checkpoint.json` while the manager may hold the read it made in step 0.4. The Edit/Write freshness check makes a lost write unlikely. Nothing in manage.md asks for a re-read after step 0.5.
- **Permission scope:** the existing `--with-merge` allow rule now also covers a push to PR branches (a base merge through update-branch). This is documented in `allow.sh`, `init.md`, and `upgrade.md`, and the ticket scopes it.
- **Ungated merge commit:** the base-merge commit that update-branch creates is not seen by review or acceptance gates. CI on the new head qualifies it, as with a babysitter fix.
- **Unverified GitHub behavior:** the ticket's Unverified assumptions about GitHub (update-branch semantics, whether a token-made push triggers `pull_request` workflows, and `behind_by` for forks) are listed as Preview checks in the PR body.

## Verdict
verdict: OPENED
pr: ENG-236 326 df1047d816d3b0e610f7cc7b21b090d45544770d new

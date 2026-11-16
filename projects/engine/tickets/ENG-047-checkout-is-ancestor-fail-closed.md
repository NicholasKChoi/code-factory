# ENG-047: Make checkout.sh decide_reconcile fail closed when an ancestor check errors

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: `git merge-base --is-ancestor` exits 0 for an ancestor, 1 for not an ancestor, and another status (128 on a bad object or repo error) for a failure
- **LOC estimate**: 15 (scripts/checkout.sh decide_reconcile; at most one small helper shared with guard_replay)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "scripts/checkout.sh:379-386: the two `merge-base --is-ancestor` checks read a failed git as not an ancestor" (found by review of ENG-036)

## Context

`decide_reconcile` in `scripts/checkout.sh` decides whether a task checkout meets `origin/<branch>` with no move, a fast-forward, a reset, or a replay. Its two `git merge-base --is-ancestor` calls are used as plain `if` conditions, so a status other than 0 or 1 (a git failure) reads as "not an ancestor". The failure then falls through to the cherry check and can pick `reset` or `replay`, which move the branch, instead of exiting 1 before any move. `guard_replay` in the same file already separates the statuses (`rc=$?`, 1 is "no", anything else is `die 1 "git merge-base failed in $ck"`).

### Cause

`decide_reconcile`: `if [[ $local_sha == "$remote_sha" ]] || git_p ... merge-base --is-ancestor "$remote_sha" "$local_sha"` and `if git_p ... merge-base --is-ancestor "$local_sha" "$remote_sha"` treat every non-zero status as "no".

### Evidence

The acceptance test `test_failing_merge_base_probe_still_leads_to_the_cherry_check` in `tests/acceptance/test_checkout.py` pins this behavior as intended. Its fake git (`noisy_git`) fails with exit 1, which is the same status as a genuine "not an ancestor", so the test cannot tell a failure from an answer. `test_failing_guard_reads_exit_1_leaving_the_branch` shows the fake that does work: it exits 128 and asserts the script exits 1 with the branch untouched, but only for the `guard_replay` call.

### Ruled out

Other `--is-ancestor` calls: `scripts/checkout.sh` has only these two plus `guard_replay` (already fail-closed); no other script, migration, bot, or hook file calls it.

## Scope

- `scripts/checkout.sh` `decide_reconcile`: both ancestor checks treat status 1 as "not an ancestor" and any status other than 0 or 1 as a git failure, exiting 1 with a message naming the failed merge-base in the checkout, before `action` is set to anything that moves the branch. A shared helper with `guard_replay`'s probe is welcome if it keeps the existing `guard_replay` message and behavior.
- `tests/acceptance/test_checkout.py`: replace `test_failing_merge_base_probe_still_leads_to_the_cherry_check`, whose premise (a failure that reads as "no") is the defect. A failure of either probe must be simulated with a status other than 0 or 1.

**Out of scope:** `guard_replay` logic, the cherry step, the replay and undo paths, the other BACKLOG items about `checkout.sh`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] When the first ancestor check (is origin an ancestor of the branch) fails with a status other than 0 or 1, `checkout.sh task` exits 1 with a message naming the failed merge-base, and the branch, HEAD, index, and tree are unchanged. A test fails if the failure falls through to the cherry check.
- [ ] The same holds when the second ancestor check (is the branch an ancestor of origin) fails. The test makes the first check answer "no" with a real exit 1 and the second fail, so a script that ignores the second status fails it.
- [ ] A genuine "not an ancestor" (exit 1) on a diverged branch still reaches the cherry check and still replays or resets as before; pre-existing tests of those paths keep their assertions.
- [ ] No test simulates a git failure with exit 1 for a `--is-ancestor` probe, since exit 1 is a valid answer.
- [ ] `git`'s stderr stays prefixed with `checkout.sh:` on this path, like the existing failing-read tests assert.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-15 (review)

Findings: tests/acceptance/test_checkout.py:912-920: the `--is-ancestor` row of `test_failing_guard_reads_exit_1_leaving_the_branch` can no longer fail on a `guard_replay` regression (its fake git exits 128 on every `--is-ancestor`, so the first decide_reconcile probe dies first); and :538-545 duplicates `noisy_git` (179-187). Details in reports/ENG-047-review-1.md. Tip reviewed: e26ff985e2de11f1d79d087dd017a68a96485192.

### Required fixes
- [ ] Extend `noisy_git(pattern, nth=None, code=1, earlier=None)` and use it in both places; delete the near-copy at 538-545.
- [ ] In the guard row keep the assertions but change setup: only the third `--is-ancestor` call exits 128; the first two go to real git (answers 1 on the diverged branch). Verify by mutation: deleting `(( rc == 0 )) || die 1 ...` at scripts/checkout.sh:417 must fail that row.

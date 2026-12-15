# ENG-236: Give a checks-failed PR a fresh CI run once its base moved or its head changed

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: GitHub's `PUT repos/<o>/<r>/pulls/<n>/update-branch` with `expected_head_sha` merges the base into the PR branch, answers 202 before the new head is visible, and answers 422 on a conflict or a moved head; `gh api repos/<o>/<r>/compare/<base>...<head>` reports `behind_by`; a push made by update-branch under the owner's `gh` token starts the PR's `pull_request` workflows, so the new head gets a fresh run against the fixed base (a `gh run rerun` of the old run would reuse the old merge commit, which is why the fix pushes a new head); tests fake `gh` and cannot show any of these
- **LOC estimate**: ~90 (scripts/declines.py class sets and header; scripts/merge.sh `refresh` subcommand and `decline` header; the rest is manage.md and docs prose plus test rows)
- **Depends on**: ENG-234
- **On merge**: none
- **Source**: BACKLOG.md (standalone bug) "A checks-failed Auto-merge decline never retries ... and nothing reruns CI when the failure was inherited from a red base that is now fixed" (owner via session, 2026-12-15)

## Context

A PR declined `checks-failed` because its CI was red from a red base stays red forever after the base is fixed: `scripts/declines.py` `fires` returns False for `checks-failed` whatever changes, so `next.sh` never picks `merge` for it, and the failed run on its unchanged head is what `checks-evidence.sh` would read again anyway. #316 and #317 kept the `manage.md` budget failure after #318 turned main green, and the babysitter's ESCALATE (inherited) ended in "surface it to the user".

### Cause

- `scripts/declines.py` `fires` and `prints`: `checks-failed` is outside `FINAL` and `RETRYABLE`, so it never fires and, by the repeat rule, a same-class decline never prints again, whatever head the PR has. Retrying on a timer would cost a `checks-evidence.sh` wait (up to its 300 s bound) per pass for a PR that is genuinely red, which is why it was excluded.
- Nothing refreshes the PR's head when only the base changed: `commands/manage.md` Mode `run` step 0.5 (Behind PRs) selects only PRs GitHub reports `DIRTY` or `BEHIND`, and a PR with a red required check reads `UNSTABLE` or `BLOCKED`, not `BEHIND`, unless the repo requires up-to-date branches. A rerun of the failed run does not help: a `pull_request` run reuses its original merge commit, so only a new head gets a run against the fixed base.
- Not caught: `tests/acceptance/test_next.py` `MergePickTest` pins `checks-failed` as non-firing (the "checks-failed" row, whatever the heads), and `tests/acceptance/test_merge.py` `MergeDeclineHeadTest.test_repeat_rule_compares_heads_for_final_classes_only` pins the head-blind repeat rule for it, so the tests encode the defect.

Same defect elsewhere: every statement that `checks-failed` never fires or is head-blind (listed in Scope). `no-head` stays as is: it records a failed read, not a judged head.

Docs: `docs/guide.md` Fresh-session loop (the paragraph on `pick: merge` and which declines a retry can change), `commands/manage.md` Auto-merge (Decline line)

## Scope

- `scripts/declines.py`: make `checks-failed` head-sensitive exactly as the final classes `risk`, `gate`, and `stale-body` are, in `fires` and `prints`. `fires` is true when the latest decline is `checks-failed`, carries a head, and the recorded head is a different commit; it stays false with no recorded head or a carried head that is the same commit. `prints` logs a same-class `checks-failed` decline when it is given a head and the latest line carries none or a different commit, so a PR that fails again at a new head is logged once at that head and stops firing. Update the module header (it lists `checks-failed` as never firing and `prints` as never printing non-final classes' repeats). Keep `no-head` non-firing.
- `scripts/merge.sh`: update the header text for `decline` (the repeat rule sentence lists `checks-failed` among the head-blind classes) and `CLASSES` stays. Add a subcommand `merge.sh refresh <host/owner/repo> <pr> <project-dir>` that does the whole decision, so the manager only calls it:
  - It reads the PR's latest decline with `declines.latest`. When it is not `checks-failed` (none, resolved, or another class), it makes no `gh` call and prints `refresh #<pr> skipped: <why>`.
  - Otherwise it reads the PR's state, head, and base with `gh pr view`; a PR that is not open prints `skipped` as above. With the head and base, it reads `behind_by` from `gh api repos/<o>/<r>/compare/<base>...<head>`; `0` prints `refresh #<pr> current` and sends nothing.
  - Behind: `gh api -X PUT repos/<o>/<r>/pulls/<pr>/update-branch` with `expected_head_sha` the head just read (each value one argument), then reads the head until it differs from the expected one or a bound passes. Prints `refresh #<pr> refreshed <new head>` (exit 0) when it moved; prints `refresh #<pr> failed: <first stderr line or reason>` (exit 1) for a rejected PUT (a conflict, a moved head) or a head that did not move within the bound, and never retries. A failed read prints the same `failed` form.
  - It never merges, readies, un-drafts, or force-pushes, and changes no row or checkpoint. Usage errors (argument count, non-numeric pr, missing project dir) exit 2 with a stderr message and no `gh` call, like the other subcommands. Add the usage text and header contract.
- `commands/manage.md`: (1) Mode `run` step 0.5 gets a further call under the same condition as Behind PRs (the batched read ran this pass): for each tracked PR whose row is `milestone=none` and `in_review` or `awaiting_merge` with a numeric `pr` cell, run `merge.sh refresh`, except a PR whose babysitting started this session and has not returned. Log a `refreshed` or `failed` result as `refresh: #<n> <result> at <base tip>`; a PR whose latest `refresh:` line is `failed` at the current base tip is not called again, so a PR the call could not update is tried again only after the base moves; `skipped` and `current` log nothing. Record a `refreshed` head as `openPRs.<PR>.headSha` before any other step, so `next.sh` sees a recorded head that differs from the declined head and picks `merge` on the next pass. Mode `merge` step 1 inherits this through 0.5 (state that its selection of Behind PRs is unchanged and that this call runs there too). (2) Auto-merge Decline line: fix the repeat-rule sentence that lists `checks-failed` among the classes whose head is ignored, and the Accepted cost paragraph (a final-class decline converges at a new head; `checks-failed` now does too). (3) The `checks-failed` class bullet and the babysitter ESCALATE bullet ("stop and surface it to the user") stay as they are: a failure inherited from the base is still escalated, then refreshed by this call. `manage.md` is under a byte budget (`tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`, never raised, headroom is small and ENG-234 also edits the file): replace sentences rather than append, and lower the constant if the file shrinks.
- `docs/guide.md`: the Fresh-session loop sentence that lists the declines a retry can change (checks still pending, a failed merge, an unmerged PR below, a risk, gate, or stale-body decline after a new push) gets the checks-failed case. Search `README.md`, `docs/`, `agents/`, `commands/`, `pipelines/`, `references/`, and the comments of `scripts/next.py`, `scripts/next.sh`, `scripts/drive-loop.sh`, `scripts/checks-evidence.sh` for the claim that `checks-failed` never retries or that a declined PR with unchanged head cannot change, and fix each hit.
- `scripts/allow.sh`: `merge.sh` is already allow-listed under `--with-merge`; check that `tests/acceptance/test_allow_coverage.py` still passes with the new subcommand and edit only if it does not.
- Tests: `tests/acceptance/test_next.py` `MergePickTest` and any `tests/acceptance/test_next_property.py` model row for `checks-failed`: a `checks-failed` row with a carried head and a different recorded head becomes firing, and the rows where heads are equal, the recorded head is absent, or the carried head is absent stay non-firing; any other test pinning `checks-failed` as head-blind gets the new expectation, and tests of unrelated behavior keep their assertions (examples: `test_merge.py` `MergeDeclineHeadTest.test_repeat_rule_compares_heads_for_final_classes_only`, the `no-head` and `checks-failed` loop in `test_next.py`). New cases for `merge.sh refresh` go in `tests/acceptance/test_merge.py` on its fake `gh`.

**Out of scope:** milestone PRs (ENG-234 makes them merge candidates; they stack, so refreshing one by update-branch is a separate decision, and this ticket's `refresh` selection stays `milestone=none`); resolving a conflict `update-branch` rejects (the PR stays `checks-failed`, a human or the rebase agent's existing paths handle it); babysitter wording (ENG-235) and having the babysitter itself refresh a PR; a `gh run rerun` path; changing `checks-evidence.sh`, `ci-wait.sh`, or `rebase.sh`; `no-head` and the retryable classes.

## Diagrams

Changes a core control loop (reconcile and the `next.py` merge pick). Read, act, record:

```mermaid
flowchart LR
  subgraph read
    L[run logs: latest decline is checks-failed with head X] --> R[merge.sh refresh: PR open and behind_by > 0 on GitHub]
  end
  subgraph act
    R -->|update-branch, wait for new head Y| N[new head Y triggers CI against the fixed base]
  end
  subgraph record
    N --> H[manager records openPRs.PR.headSha = Y and a refresh: line]
    H --> P[next.sh: recorded Y differs from carried X, fires, pick merge]
    P --> A[Auto-merge: checks-evidence.sh at Y; green merges, red logs checks-failed head Y once]
  end
```

## Acceptance criteria

- [ ] A PR whose latest decline is `checks-failed` carrying head X, with `openPRs.<PR>.headSha` recorded as a different commit, makes `next.sh` print `pick: merge` with `why:` naming the PR and `checks-failed` when `maxMergeRisk` is set. Regression test in `tests/acceptance/test_next.py`; it fails at the base, where `checks-failed` never fires.
- [ ] A `checks-failed` decline does not fire when the recorded head is the same commit as the carried head (including one a prefix of the other), when no head is recorded, or when the decline carries no head. A test fails if the head comparison is dropped (always fires) or inverted.
- [ ] `merge.sh decline` for class `checks-failed` given a head prints a new line when the latest `checks-failed` line carries no head or a different commit, and prints nothing for the same commit or for no head given; the other head-blind classes (`stack`, `no-head`, `checks-pending`, `merge-failed`) still never print a same-class repeat. A test covers the new `checks-failed` rows and one retained head-blind class.
- [ ] After a PR's `checks-failed` decline at head X and a head change to Y, a second `checks-failed` decline given Y prints once and then `fires` is false at recorded head Y: the PR is retried once per head, not every pass. A test over `declines` (or the two scripts) fails if the second decline does not print or the PR still fires at Y.
- [ ] `merge.sh refresh` with a fake `gh`: latest decline absent, resolved, or another class makes no `gh` call and prints `skipped`; a closed or merged PR prints `skipped`; `behind_by` 0 prints `current` and sends no PUT; `behind_by` above 0 sends exactly one update-branch PUT carrying the head it just read as `expected_head_sha` and prints `refreshed <new head>` with exit 0 once the head differs; a rejected PUT and a head that never moves print `failed` with exit 1 and make no second PUT; usage errors exit 2 with no `gh` call. A test fails if the decline class is not checked first (a `checks-pending` PR gets a PUT), or if the PUT sends no expected head.
- [ ] `merge.sh refresh` never calls `gh pr merge`, `gh pr ready`, or a force push (a test over the fake `gh` log asserts no such call in any case above).
- [ ] The edited `commands/manage.md` has Mode `run` step 0.5 call `merge.sh refresh` for the `milestone=none` `in_review` or `awaiting_merge` rows, record the `refreshed` head as `openPRs.<PR>.headSha`, log `refresh:` lines with the `failed`-at-the-base-tip dedupe, and no `manage.md`, `docs/guide.md`, or script header says a `checks-failed` decline never retries (review reads the prose; no match count).
- [ ] `tests/acceptance/test_load_budget.py` passes (`manage.md` at or under `MANAGE_LIMIT`).
- [ ] No INVARIANTS.md regressions

## Open questions

none

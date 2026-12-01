# ENG-198 review 17

Delta review of text-only rework 1, `53cb715..3c635bb` (tip 3c635bbd5a9752b6904a40c99ceb7839f1327344). The tip I bounced was 53cb715 (review 14).

## Blocking findings

None.

## Delta check

The delta touches only `commands/manage.md`, in the Lean Rows paragraph (about 1073-1081). It replaces the sentence that said reconcile's "only agent launch" is the base-behind caller's. The new text is review 14's Required fix verbatim:

- "Its agent launches are the Rebases rebase agent's, from the reconcile caller (`run` step 0.2) and the base-behind caller (step 0.5)."
- "A lean pass makes the base-behind caller's launch for any row when that agent's model resolves to `sonnet` or `haiku`."

Every fact the fix had to keep survived:

- Reconcile runs over every row and PR.
- The base-behind launch is made for any row on `sonnet` or `haiku`.
- On `opus` the launch is deferred, logged as in Report, and the `behind:` line gets result `deferred`.
- The next pass without `lean` calls the PR again at the same base tip.
- A non-`low` row set to `rework` keeps that status and waits for a full pass.

The change touches nothing else, and the wrong "only agent launch" claim is gone.

## Acceptance criteria

All criteria keep their review 14 verdicts. Criterion 12 (no INVARIANTS.md regression) now passes, because the Rules-agree-across-agents defect is fixed. The delta touches no test file, no rework criterion is tagged, and `mutation-items.sh` is unchanged in scope (prose-only diff).

## Non-blocking notes

The review 14 notes stand and are unchanged.

## Coverage

Delta only (`git diff 53cb715..3c635bb`). No lint, bot, or UI inspection was needed for a prose-only change.

## Verdict
verdict: APPROVE
tip: 3c635bbd5a9752b6904a40c99ceb7839f1327344

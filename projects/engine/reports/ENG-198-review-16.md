# ENG-198 review 16 (delta, text-only rework 1)

Reviewed `git diff 53cb715..HEAD` at tip 3c635bbd5a9752b6904a40c99ceb7839f1327344. The only change is commands/manage.md:1073-1082.

## Blocking findings
None.

## Required fix from review-14, checked
- The replacement text landed verbatim, apart from line wrapping.
- Every fact the old text stated survived:
  - lean reconcile still runs over every row and PR;
  - the base-behind launch is made for `sonnet` or `haiku`;
  - an `opus` launch is deferred, logged as in Report, with the `behind:` result `deferred`, and the next non-lean pass calls again at the same tip;
  - a non-`low` `(rebase)` rework row keeps its status and waits for a full pass.
- The new claim that the agent launches come from the reconcile caller (`run` step 0.2) and the base-behind caller (step 0.5) matches the Rebases callers at manage.md:1938 and 1950.
- The diff touches nothing else.

## Acceptance criteria and invariants
Unchanged from review-14. Every criterion except the one blocking finding passed there, and a text-only change moves none of them.

## Non-blocking notes
None.

## Coverage
Delta only. No lint, bot, or UI inspection was needed for a prose-only change.

verdict: APPROVE
tip: 3c635bbd5a9752b6904a40c99ceb7839f1327344

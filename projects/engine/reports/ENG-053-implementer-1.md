# ENG-053 implementer report 1

Status: needs_review
Branch: eng-053-auto-merge-not-qualified-ready-pr-wording, tip fdca080d59cf3f55f08a8cd0cf2913add2ce4762
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-053-auto-merge-not-qualified-ready-pr-wording
Base: main f774eafb4949727b376ff1990f361b0b3dd87bbb

## Files
- commands/manage.md: Auto-merge sentence and Open-PR pass step 5 reworded.
- CHANGELOG.md: Unreleased entry.

## Base reading (prose-only Bug)
Scenario: an `awaiting_merge` row, PR ready for review under `humanReviewSignal: undraft`, fails a qualification condition.
- Base commands/manage.md (f774eaf) Auto-merge: "A PR that does not qualify stays draft; list it under Needs you with the reason." Wrong: the PR is not a draft.
- Base step 5: "a candidate that does not qualify stays as it is (a draft stays draft)". Wrong in the same way.
- Changed Auto-merge: "A PR that does not qualify keeps its current state (a draft stays a draft, a PR already ready for review stays ready); list it under Needs you with the reason."
- Changed step 5: "a candidate that does not qualify keeps its current state (a draft stays a draft, a ready PR stays ready) and goes under Needs you ..."

## Other statements
grep of `stays draft|stay draft|stays a draft|declin|not qualif|does not qualify` over commands/, agents/, pipelines/, references/ found no other statement that a declined PR is or becomes a draft. The Chore budget line (~411) only counts non-qualifying PRs. No other text changed.

## Doc claims
Both reworded sentences are quoted above. The changelog entry says "leaves it in its current state" and "Qualification conditions are unchanged"; the diff touches no condition.

## Checks
No tests, codegen, build, or lint apply (prose only). No scripts changed.
The commit touched only the two files above.

## Unverified assumptions added
none

## Out-of-scope findings
none

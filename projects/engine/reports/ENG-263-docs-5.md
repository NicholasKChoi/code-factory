# ENG-263 docs report 5 (rework 1, text)

- Ticket: ENG-263; branch: eng-263-guide-load-budget-caps; tip: a533fe788e7a477f7a5c8ef3deb697bbcc96becf
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-263-guide-load-budget-caps
- Checkout reused, tip unchanged by checkout.sh (own-commit check: no origin/<branch> ref, skipped).

## Docs touched
- docs/guide.md (Load budget): replaced the headroom sentence with the exact text the Required-fixes item gave.

## Doc claims
- "Each cap is a round figure above its file's or sum's size when it was set, not the exact size, so ordinary edits fit under it: about 10% above for a file cap, and less for `TOTAL_LIMIT` and `DRIVE_PASS_LIMIT`." Wording supplied verbatim by the review (ENG-263-review-4.md); I did not re-derive the percentages from tests/acceptance/test_load_budget.py.

## Removed claims
- "about 10% above its file's (or sum's) size": it overstated the headroom for the two sum caps, per review.

## CONTEXT.md Design docs rows
None.

## Checks
- No lint, codegen, or link command was run. The change is one sentence with no links added.
- The ticket's Rework 1 checkbox is ticked.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: a533fe788e7a477f7a5c8ef3deb697bbcc96becf

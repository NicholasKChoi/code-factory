# ENG-213 implementer report 3

- Branch: eng-213-mutation-record-one-break-per-claim, tip 4dfa812e65c031cf70876d949215e42acc213759
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-213-mutation-record-one-break-per-claim

## Files touched
- agents/implementer.md: mutation paragraph now has the implementer split each `test` item's name into claims before building the table, each claim its own item and break; a claim no break can fail means rename the test or add an assertion. Report back Mutation checks bullet requires one claim row per claim (item `file:line`, claim's words, own break, failing assertion `file:line`).
- agents/review.md: the "Every item of the checked unit" paragraph makes a missing claim row, or a claim row whose failing assertion does not check the claim, a blocking `test` finding, with no mutation run by review; the "name claims a check" bullet points at the claim rows.

## Tests
None run or changed: prose-only ticket, no script, test, or mutation-items.sh change. Codegen, build, lint: none apply to prose (no commands run).

## Doc claims
Prose added in the two files above; each states the rule identically (claim = condition, value, order, or state the name states). It does not contradict common.md Tests ("each case a test's name claims").

## Mutation checks
Not applicable: no tests added or changed (`git diff --stat` shows only the two agents files).

## Invariant check
Rules agree across agents: both files state the claim-row rule the same way. Portable paths: none added. Merging gated: no PR step touched.

## Unverified assumptions added
none

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 4dfa812e65c031cf70876d949215e42acc213759

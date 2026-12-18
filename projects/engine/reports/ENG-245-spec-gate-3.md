# ENG-245 spec-gate (3)

Base origin/main. ticket-lint: no errors; one review-only warning on criterion 2.

Checked:
- Grounded scope: `agents/review.md` Bar exists (line 187), and the paragraph "A defect you reproduce" is at line 193. The `criterion: new:` fix direction, the production-reachable-input condition, and the "suspicion you could not reproduce" note are all in it.
- Reproduce-rule search: a grep of agents, commands, pipelines, references, docs, and README for "reproduc" finds no other statement of the rule. The implementer.md, ticket.md, and debugger.md hits are different uses. The ticket's search claim holds.
- Criteria: the review-only warning is acceptable because the text is prompt prose that no test can run. Criteria 1 and 3 are checkable.
- Risk: standard is right. review.md is not in criticalPaths and no strongModelTrigger applies.
- Item 17: the edit widens "reproduced" and adds no exception clause to a rule stated elsewhere.
- Items 5, 9, 11, 12, 14, 15, and 16 are not triggered. Invariants are listed, On merge is `none`, and no code is added.

## Notes
- Criterion 2 says "review checks the text against the issue's three cases", which points at GitHub issue #335. Context already names the three defects (ENG-236-review-10, ENG-239-review-8 note 2, ENG-226-review-12). Naming them in the criterion would make it self-contained. This does not block.

## Verdict
verdict: READY

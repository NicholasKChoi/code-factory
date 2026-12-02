# ENG-221 implementer report

- Ticket ENG-221, branch eng-221-review-bar-reachable-input, tip 4009c6957e2919e28726f399b525ebd0d30b7083
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-221-review-bar-reachable-input

## Files touched
- agents/review.md: Bar paragraph on reproduced defects now requires an input production code can reach; an unreachable-input reproduction is a non-blocking note.

## Tests
None run or added: prose-only Chore, no script, test, or code changed (the ticket forbids wording tests).

## Doc claims
- "The input must be one production code can reach (a caller or data source reachable in production, as the tech-lead's producer rule defines it); a defect you reproduce only with an input no production code can produce is a non-blocking note." Matches agents/tech-lead.md "A correctness-bug blocker must name a producer of the claimed bad input" (lines 58-63).
- "A non-blocking note is also for code the diff does not touch, or a suspicion you could not reproduce." Keeps the original two cases.

## Mutation checks
Not applicable: no tests added or changed (mutation-items.sh not run; no test items).

## Codegen, build, lint
Not applicable: no code changed. No commands.* run.

## Invariant check
Rules agree across agents: review now agrees with tech-lead's producer rule. Merging stays gated and Plugin paths stay portable: untouched; no absolute paths added.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 4009c6957e2919e28726f399b525ebd0d30b7083

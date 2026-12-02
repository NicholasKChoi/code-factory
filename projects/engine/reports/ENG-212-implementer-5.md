# ENG-212 implementer report 5 (Rework 1)

- Ticket: ENG-212; branch eng-212-resume-unparsed-report; tip 82b6dd176e6e9029aa3d1460e4ef15f2f2411227
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-212-resume-unparsed-report

## Files touched
- references/common.md: Verdict block bullet reworded per the Rework 1 required fix (text-only, 3 lines changed).

## Rework 1 checklist
- [x] references/common.md:297 replacement applied, reflowed to the bullet's two-space indentation.

## Tests
None run: prose-only change, no script or test touched.

## Doc claims
- common.md Verdict block bullet: "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise, or when the continued agent's report is still unparsed, treats it like a missing report (rerun once; manage.md Rules)." Text given verbatim by the review fix.

## Pinned outputs
none

## Mutation checks
None: no test, row, or assertion added or changed (prose only).

## Codegen, build, lint
Not run (prose-only, no code; the diff is one markdown file).

## Invariant check
Rules agree across agents: the common.md sentence now covers the still-unparsed-after-resume case that manage.md Rules states. No absolute path added. No PR step touched.

## Unverified assumptions added
none

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 82b6dd176e6e9029aa3d1460e4ef15f2f2411227

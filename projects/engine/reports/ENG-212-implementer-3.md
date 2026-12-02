# ENG-212 implementer report

- Ticket ENG-212, branch eng-212-resume-unparsed-report, tip 7d28fcf2f6026e866b0253db14ac54cf76e30a49
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-212-resume-unparsed-report

## Files touched
- agents/{spec-gate,ticket,implementer,docs,review,acceptance-test,suite,tech-lead}.md: one identical resume statement after the self-check line in Report back.
- commands/manage.md: Rules bullet now resumes via SendMessage on `no ## Verdict heading` from an agent this session launched; rerun-once kept for other exit 3 reasons, agents not launched this session, and a still-unparsed resumed agent; exit 2 and failed call stay under Needs you; resume logged as `issue:` and does not use the rerun.
- references/common.md: Verdict block bullet states both recoveries.

## Tests
Prose only; no script or test changed. `commands.unit` ran: 155 tests OK (61 skipped, discord.py absent). Lint/build/codegen: lint only checks scripts/py, none touched; build and codegen unset. No new tests, so no mutation checks (`mutation-items.sh` not run; nothing to list).

## Doc claims
- manage.md Rules: the resume sentence matches `scripts/verdict.py`'s existing reason string `no ## Verdict heading`.
- common.md: "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise treats it like a missing report (rerun once; manage.md Rules)" agrees with manage.md.
- Agent statement: "When continued with an unparsed-report message, rewrite only the report's closing block (add or repair the `## Verdict` block), redo no work, change no code, ticket, branch, or tip, then run the self-check again."

## Invariant check
Rules agree across agents (same sentence in all eight, manage.md and common.md aligned); no absolute paths added; no PR/merge step touched.

## Unverified assumptions
Already on the ticket (SendMessage resumes a finished subagent); none added.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 7d28fcf2f6026e866b0253db14ac54cf76e30a49

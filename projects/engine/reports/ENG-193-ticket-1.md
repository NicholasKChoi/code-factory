# ENG-193 ticket report

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-193-no-env-skip-in-acceptance-specs.md

Title: Forbid env-var skips and branches in acceptance specs, and count skips as not-passed. Component agents, Chore (as launched, kept), Milestone none, Risk standard, about 30 lines of prose, no dependencies, 0 open questions.

Scope: one rule in `references/common.md` Tests (no skip or branch on anything `commands.acceptanceSetup` or `shellSetup` can provide). `agents/acceptance-test.md` and `agents/implementer.md` apply it, and a skipped spec is not a pass (BLOCKER or `blocked`). `agents/suite.md` always runs `acceptanceSetup` when set and lists skips with their cause. Prose only: the criteria are review-checked, so ticket-lint prints four `review-only` warnings, which stand because no test can run prompt text (CLAUDE.md forbids wording tests).

Notes:
- The discovery report `discovery/standalone-2026-11-29-2.md` was not found under the project dir. I scoped from the BACKLOG item and the agent files at origin/main. The scope may miss details from that report.
- I read the Chore as prompt text only, with no owner-visible output change. It is borderline, because the verdicts of acceptance-test and suite do change.
- ticket-lint passes with no errors.
- No diagrams. No overlap with other tickets was checked beyond the BACKLOG.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-193-no-env-skip-in-acceptance-specs.md
risk: standard
questions: 0

# ENG-329 ticket

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-329-verdict-py-headless-block.md`

**Accept a trailing verdict block that has no `## Verdict` heading** (Bug, scripts, standalone, medium priority, standard risk, about 25 lines, no dependencies, GitHub issue #301). `parse_text` in `scripts/verdict.py` will take the report's last paragraph as the block when there is no heading, apply every existing rule to it, and have the CLI warn on stderr. `references/common.md` and the script header change with it. No diagrams. Open questions: none. No overlap with other tickets found (the graph lint printed no `sibling-overlap`).

## Choice made beyond the issue

A headless block that breaks a rule still exits 3 with `no ## Verdict heading`, not the rule's reason. `commands/manage.md` continues an agent only on that reason and reruns on any other, so a new reason would turn today's cheap continue into a rerun. The agent that adds the heading then sees the rule's own reason.

## Checked against the evidence

With a heading added, 8 of the 9 cited reports that I checked parse. `ENG-203-ticket-3.md` still fails because it has `risk: unchanged`, so this fix does not rescue it. The issue counts 10 reports but names 9.

## Lint

One warning stands: `review-only` on the criterion about the text of `references/common.md` and the script header. No test can run that text.

## Out-of-scope findings

- A re-spec ticket report wrote `risk: unchanged`, which `rule_ticket` in `scripts/verdict.py` rejects (evidence: `reports/ENG-203-ticket-3.md`; the wording it should follow is in `agents/ticket.md`, Report back).

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-329-verdict-py-headless-block.md
risk: standard
questions: 0

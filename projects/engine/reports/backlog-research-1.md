# Backlog triage research (frame depth): stacked PRs, drive-loop spend

Sources: BACKLOG.md last two bullets; discovery/milestone-2026-11-14-1.md (items 1 and 2). No new facts gathered.

## Question 1: Native stacked PRs

- Options: A standalone bug | B standalone chore | C debug | D milestone | E docs | F drop.
- Facts: docs/guide.md:219 says rebase repairs "native stack links", but no agent, command, pipeline or template uses native stacks (scanner grep). GitHub stacks are in preview; `gh stack` needs gh 2.90+. Stacks are built by hand today (cf-stack footer, rebase agent).
- Option notes: A/C do not fit, nothing is broken in a reproducible way. B too big (touches rebase, tech-lead, pipelines). D: later milestone, M1 is already scoped. E: only if the guide sentence is simply wrong; a separate small fix, not this item. F: leaves the most fragile part hand-built.
- Recommendation: D. Preview status is the owner's call.
- Unknown: whether the preview is stable enough; unverified beyond scanner (dates conflict between sources).

## Question 2: Drive-loop spend visibility and cap

- Facts: scripts/drive-loop.sh `summarize()` logs total_cost_usd per pass; nothing totals or caps it. Loop caps at 20 passes. Claude Code has `--max-budget-usd` (https://code.claude.com/docs/en/costs.md).
- Two halves: totals in the drive log (small, one script) and a dollar cap (changes loop stop behavior, needs design: per pass vs per run).
- Options: B (chore for totals, Priority medium; cap later as a milestone), D (both in a later milestone), others as listed.
- Recommendation: B for totals; D if both at once.

## Board items

## Q?: Stacked PRs: plan GitHub's built-in stacked PRs as a later milestone?
kind: decision
blocks: backlog
options: A) Standalone bug: fix a defect now | B) Standalone chore: one small ticket now | C) Debug: cause unknown | D) Later milestone: planned after the current one | E) Docs only: fix the guide sentence | F) Drop: stay with hand-built stacks
recommendation: D: touches rebase, merge and several agents, too big for one ticket
research: reports/backlog-research-1.md

You decide whether to bet on a GitHub feature still in preview; nothing else waits on this.
- Today the factory builds PR stacks by hand and repairs them when a lower PR merges; GitHub's built-in stacks would do the retargeting for you.
- The guide claims the factory already handles GitHub's stack links, but nothing in it does.
- Risk: GitHub calls the feature a preview, and it needs GitHub CLI 2.90 or newer.

### Answer

## Q?: Drive-loop spend: add cost totals to the drive log as a small chore?
kind: decision
blocks: backlog
options: A) Standalone bug: fix a defect now | B) Small chore, medium priority: add totals to the log; the dollar cap waits | C) Debug: cause unknown | D) Later milestone: totals and dollar cap together | E) Docs only | F) Drop: keep logs as they are
recommendation: B: totals are one small change; the cap changes when loops stop and needs design
research: reports/backlog-research-1.md

You decide how much to spend on cost control for unattended runs; nothing else waits on this.
- Today the drive log shows each pass's cost but never a running or final total; the loop stops only at 20 passes, with no dollar limit.
- Totals let retros see cost per ticket. A dollar cap is the real brake and would be a later milestone.
- Choose D to do both together.

### Answer

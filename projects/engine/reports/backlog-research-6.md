# Backlog triage research 6: three owner-surface items (BACKLOG.md lines 21-23)

Depth: frame. Source: discovery/milestone-2026-11-28-3.md (sections 4 and Items 2, 3, 5). Nothing new gathered.

## Question

Three backlog items, each triaged as: standalone bug, standalone chore, debug (cause unknown), milestone, docs, or drop.

## Options (same for all three)

- A standalone bug - a defect fix; fits none of the three, since each adds behavior.
- B standalone chore - no owner-visible change; fits none, since each adds owner-visible behavior.
- C debug: cause unknown - fits none, since the cause is known (a missing feature).
- D milestone - needs design and several tickets; costs a design pass first.
- E docs - only item 2 partly fits (a guide section on Remote Control); it would not wire anything.
- F drop - nothing changes; the owner keeps the terminal-only path.

## Recommendation

D for all three, as the manager asked. Each adds owner-visible behavior and has an open design choice.

Notes for the manager:
- The template allows priority `high | standard | low` only. The discovery report's `medium` is filed as `standard`. Item 3 is `low`.
- Item 3 and BACKLOG.md line 10 (session cost in the footer) are distinct. Line 10 adds cost numbers. Item 3 adds "what waits on you". They touch the same file (`hooks/register.ts`), so the same milestone could carry both; the item body says so.
- Item 2 may fit E (docs only) as a cheaper first step. The body offers it as option E, so the owner can pick it.

## Unknowns

- Whether stop-after-pass (the existing `lock.sh` request) is enough, or kill is also wanted. The owner decides inside the milestone design, and the item body says so.
- Remote Control behavior was read from the docs only. It was not tried here. Verify before the milestone commits to it.
- Whether the footer can read `QUESTIONS.md` cheaply. The discovery report says it does not today.

## Sources

- discovery/milestone-2026-11-28-3.md (Gaps and openings; Items 2, 3, 5)
- BACKLOG.md:10, 21-23
- docs/guide.md:296-299 (stop-after-pass takeover), docs/guide.md:333-338 (design handoff)
- https://code.claude.com/docs/en/remote-control.md
- https://docs.devin.ai/integrations/slack
- https://docs.cursor.com/slack

## Board items (filing order; each is `board.py add` ready)

No permalinks, since every cited line was copied from the discovery report without checking it at origin/main.

### Item 1

question: Backlog: let the owner stop a running drive from Discord? Yes: milestone, you answer one open choice
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: stop from Discord, one design pass first | E) Docs only: write up the terminal way | F) Drop: stopping a drive stays terminal-only
recommendation: D: it adds a new Discord command and has a design choice (stop after pass vs kill)
research: ../../discovery/milestone-2026-11-28-3.md
priority: standard

body:
You decide whether this is worth a milestone; nothing else waits on it.
- Today Discord has only /bug, /chore, /docs, /drive, /status. The only way to stop a running drive is a terminal.
- A "stop after the current pass" request already exists but only a terminal session can send it.
- Devin and Cursor both let you stop a run from chat.
- Open choice for the design, if you pick D: stop after the current pass (safe, can take a while) or kill now (immediate, may leave a half-done pass).

### Item 2

question: Backlog: let the owner run design and other terminal-only handoffs from the phone? Yes: milestone
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: phone path via Claude Code Remote Control, one design pass first | E) Docs only: describe Remote Control in the guide, no wiring | F) Drop: design stays at the terminal
recommendation: D: milestone design stalls until you reach the machine; Remote Control could remove that, but is untried here
research: ../../discovery/milestone-2026-11-28-3.md
priority: standard

body:
You decide whether the phone path is worth building; milestone design and other handoffs wait on it.
- This project asks design questions in chat, so a drive stops before design and tells you to run a command at the terminal.
- Claude Code Remote Control can start that session from the phone app and forward the questions there, with a push when one waits.
- No doc or command mentions Remote Control today. E is the cheap first step if you want to try it before building.
- The design would decide whether the bot's service also keeps a Remote Control server running.

### Item 3

question: Backlog: show what waits on the owner in the prompt footer? Yes: milestone, low priority
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: footer shows a stopped drive and open questions, one design pass first | E) Docs | F) Drop: the footer keeps saying idle
recommendation: D: a failed drive and open questions both read "idle" today; low priority, can ride with the cost-in-footer item
research: ../../discovery/milestone-2026-11-28-3.md
priority: low

body:
You decide whether this is worth a milestone; nothing else waits on it.
- Today the footer says "idle" whenever no session holds the lock. A drive that stopped on a failure and five open board questions both look the same.
- This is separate from the backlog item that adds session cost to the footer (that one adds numbers; this one adds "what waits on you"). Both change the same hook file, so one milestone could carry both.
- Devin shows a working / blocked / done chip; this is the same idea at the terminal.

# code-factory engine: Questions

Open owner questions. The manager adds and deletes items with `bot/board.py`; the Discord bot fills
`thread` and the Answer section. An answered item stays until the manager routes the answer (manage.md
Owner answers), then the manager deletes it.

The owner answers on a phone, in Discord, without the repo: by tapping an option button or replying in
the item's thread. A research agent drafts each item (manage.md Owner questions), and the debugger
drafts repro items. Write every item to these rules:

- **Title**: the decision in plain words. A yes/no item also says what happens on yes. Never
  "Approve <file>": name what is decided, not the document it sits in.
- **Why you**: the body's first line says what only the owner can settle here (taste, risk, cost,
  intent, access) and what waits on it.
- **Owner's terms**: say what the owner would see, pay, or risk. No ticket, contract, criterion, or
  section ids, and no env var or function names the owner never sets. An id that must appear carries
  its title (board.py glosses `blocks`).
- **One decision per item**: separate choices go in separate items. Entries share an item only when
  each gets the same options and the owner would likely answer them alike (standalone bugs to fix). Never
  bundle choices behind one approval.
- **Tappable options**: every option is a complete answer. No "change: <what>", "name them", or
  "all except". The button shows `<letter>) <option>` cut at 80 characters, so lead with the choice
  and put the tradeoff after a colon. Anything the options miss, the owner sends as a reply.
- **List, never count**: each entry the answer covers gets its own line saying what it is and its
  recommendation. Past about 6 entries, split into items titled `<topic> 1/3`, `2/3`, ...
- **Owner tasks can be skipped**: an item that asks the owner to do something (reproduce, run a
  live check, test on a device) has a tappable option to skip it, and the body says what proceeds on
  skip and what is left unverified.
- **Handoffs**: a `handoff` item asks the owner to run something a headless drive cannot (a retro,
  an upgrade, a command outside the sandbox). The title is the action; the body gives the exact
  command and where to run it, what waits on it, and what proceeds without it.
- **Answerable as is**: the owner never has to open a file. The research report is for later
  reading. At most three findings, each with its numbers; Discord cuts a message near 1900
  characters.

Each item has this shape:

    ## Q<n>: <the question, one line>
    kind: decision | confirmation | repro | handoff
    blocks: <task ids or milestone, comma-separated; glossed with titles on add>
    options: A) <option>: <tradeoff> | B) <option>: <tradeoff>
    recommendation: <option letter>: <one line why>
    research: <report path relative to PROJECT_DIR>
    thread: <Discord thread id; bot only>
    answered: <UTC time> <source>

    <why only the owner can answer, and what waits on it>
    - <entry or finding, with numbers>

    ### Answer
    <the owner's answer; empty while open. The bot saves files the owner attaches under
    reports/attachments/ and appends one `Attached: <path>` line per file>

An example, one of three items split from a backlog triage:

    ## Q64: Bug fixes 1/3: fix these 3 as standalone tickets? Yes: tickets now, PRs follow
    kind: confirmation
    blocks: backlog
    options: A) Fix all 3: about 3 small PRs to review | B) None now: they stay in the backlog
    recommendation: A: each is small, and the first breaks saving for anyone reusing a name

    You decide which defects are worth your review time now; nothing else waits on this.
    - Saving a build under a name already taken shows a server error instead of "name taken". High.
    - The timeline's last row hides behind the footer at 1280x800. Medium.
    - A deleted build's link shows a blank page instead of "not found". Low.

next: Q76

## Q71: Make the ticket stage write same-file tickets one at a time instead of in parallel?
kind: confirmation
blocks: none
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: Priority standard. It changes pipeline process, not visible product behavior, and the evidence is eight re-specs.
thread: 1572022156118986924

Backlog triage (GitHub #115): the standalone pipeline's ticket stage writes all tagged tickets in parallel, so two tickets editing the same file section cannot see each other and later get re-specced.
- Evidence: eight re-spec sections across ENG-033, ENG-034, ENG-054, ENG-056.
- Proposed change: in pipelines/standalone.md, write tickets that touch the same file section one after another.
- Discovery recommended a standalone chore, standard priority.

### Answer

## Q72: Check the untested-hotspot bar at spec-gate, before a high-risk ticket is built?
kind: confirmation
blocks: none
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: Priority standard. It is a prompt/process change with no visible product behavior, and it saves late rework.
thread: 1572022158601748571

Backlog triage (GitHub #114): tech-lead's review demands tests for risky untested code, but only after the ticket is built, so it returns the ticket for a re-spec late; spec-gate has no matching check up front.
- Evidence: ENG-049 (Re-spec 3, Reworks 3-4) and ENG-051 (Re-spec 4).
- Proposed change: spec-gate and the ticket agent hold a high-risk ticket to the same untested-hotspot bar before it is built.
- Discovery recommended a standalone chore, standard priority.

### Answer

## Q73: Fix needs_spec routing in next.sh and carry pending gate gaps into owner-answer re-specs?
kind: confirmation
blocks: none
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: A: Priority standard (treat as high risk). Visible wrong behavior with a named cause in next.sh and manage.md.
thread: 1572022161160282202

Backlog triage (GitHub #113): for a ticket marked needs_spec, the scheduler can pick the wrong next step, and an owner-answer re-spec drops pending spec-gate gaps.
- Cause is plain: scripts/next.sh compares last(id,"ticket") > last(id,"spec-gate"), which misreads two re-specs between gates; manage.md Owner answers does not fold pending gate gaps into the re-spec.
- Evidence: ENG-051.
- Discovery recommended a standalone bug, standard priority; it may be high risk because it touches the scheduler.

### Answer

## Q74: How to handle helper scripts that run unprompted in a headless pass?
kind: decision
blocks: none
options: A) Standalone bug: a headless pass can stall on a prompt | B) Standalone chore: add the missing permission rules | C) Debug: find out which scripts really prompt first | D) Milestone: fold into a larger permissions rework | E) Docs: record which are deliberately unlisted | F) Drop: leave as is
recommendation: B: a small, low-risk rule addition; check first which omissions were deliberate
research: reports/backlog-triage-research-4.md
thread: 1572091739450376213

Only you can say whether leaving these without a permission rule was deliberate (risk vs. unattended runs). Nothing else waits on this; it is standard priority.
- Five helper scripts the prompts run (next, fold-knowledge, question-bot, discovery, push) have no allow rule, so an unattended pass may stop and ask for permission on them.
- Some may be left out on purpose. The test's exempt list is the evidence; the ENG-065 implementer found it.

### Answer

## Q75: How to handle the permission-coverage test missing some command forms?
kind: decision
blocks: none
options: A) Standalone bug: the test gives false passes | B) Standalone chore: tighten the test's command check | C) Debug: cause unknown | D) Milestone: fold into a larger test rework | E) Docs: note the limit in the test | F) Drop: no such call exists today
recommendation: E: nothing breaks today; a short note costs least, or B if you want it closed
research: reports/backlog-triage-research-4.md
thread: 1572091742218358848

Only you can say whether closing a gap that nothing hits today is worth a change. Nothing waits on this; it is low priority.
- The test only recognises `timeout 60 bash`. Forms like `timeout -k 5 60 bash` or `FOO="a b" bash` would slip past it unnoticed.
- No prompt uses either form today. Found in the ENG-065 review.

### Answer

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

next: Q170

## Q167: Backlog: let the owner stop a running drive from Discord? Yes: milestone, you answer one open choice
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: stop from Discord, one design pass first | E) Docs only: write up the terminal way | F) Drop: stopping a drive stays terminal-only
recommendation: D: it adds a new Discord command and has a design choice (stop after pass vs kill)
research: ../../discovery/milestone-2026-11-28-3.md
priority: standard
thread: 1576352630777708664

You decide whether this is worth a milestone; nothing else waits on it.
- Today Discord has only /bug, /chore, /docs, /drive, /status. The only way to stop a running drive is a terminal.
- A "stop after the current pass" request already exists but only a terminal session can send it.
- Devin and Cursor both let you stop a run from chat.
- Open choice for the design, if you pick D: stop after the current pass (safe, can take a while) or kill now (immediate, may leave a half-done pass).

### Answer

## Q168: Backlog: let the owner run design and other terminal-only handoffs from the phone? Yes: milestone
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: phone path via Claude Code Remote Control, one design pass first | E) Docs only: describe Remote Control in the guide, no wiring | F) Drop: design stays at the terminal
recommendation: D: milestone design stalls until you reach the machine; Remote Control could remove that, but is untried here
research: ../../discovery/milestone-2026-11-28-3.md
priority: standard
thread: 1576352634099605584

You decide whether the phone path is worth building; milestone design and other handoffs wait on it.
- This project asks design questions in chat, so a drive stops before design and tells you to run a command at the terminal.
- Claude Code Remote Control can start that session from the phone app and forward the questions there, with a push when one waits.
- No doc or command mentions Remote Control today. E is the cheap first step if you want to try it before building.
- The design would decide whether the bot's service also keeps a Remote Control server running.

### Answer

## Q169: Backlog: show what waits on the owner in the prompt footer? Yes: milestone, low priority
kind: decision
blocks: backlog
options: A) Standalone bug: a defect fix | B) Standalone chore: no visible change | C) Debug: cause unknown | D) Milestone: footer shows a stopped drive and open questions, one design pass first | E) Docs | F) Drop: the footer keeps saying idle
recommendation: D: a failed drive and open questions both read idle today; low priority, can ride with the cost-in-footer item
research: ../../discovery/milestone-2026-11-28-3.md
priority: low
thread: 1576352636570050630

You decide whether this is worth a milestone; nothing else waits on it.
- Today the footer says "idle" whenever no session holds the lock. A drive that stopped on a failure and five open board questions both look the same.
- This is separate from the backlog item that adds session cost to the footer (that one adds numbers; this one adds "what waits on you"). Both change the same hook file, so one milestone could carry both.
- Devin shows a working / blocked / done chip; this is the same idea at the terminal.

### Answer

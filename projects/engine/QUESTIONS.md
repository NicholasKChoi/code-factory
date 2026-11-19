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

next: Q120

## Q115: #151: which side is wrong, the contract or the issue?
kind: decision
blocks: ENG-104
options: A) Keep contract: document it or reject the combo at init/upgrade (Docs/Chore) | B) Change contract: checks-evidence always runs ci-wait.sh under the 5 min bound (Bug, <100 lines; a pass may block 5 min per candidate)
recommendation: B: the issue's WOTR cases are blocked PRs the owner expects merged
research: reports/ENG-104-ticket-1.md
thread: 1572809329646768218

Issue #151 says checks-evidence.sh exits 3 when babysit is false. The script, its acceptance test and manage.md all say that is deliberate: with babysit false the pass watches no CI, so a PR with no logged GREEN never auto-merges.
- Today: babysit:false + requireChecks:true means earlier-pass PRs never auto-merge without a hand-logged GREEN.

### Answer

## Q116: #154 not auto-merged: rebase conflict in CHANGELOG.md
kind: handoff
blocks: ENG-105 (next.sh reads a tag anywhere in a bullet's first line)
options: A) Done | B) Not now
recommendation: B: the next drive pass picks up the rebase rework
thread: 1572812545343885372

PR #154 (ENG-105, next.sh tag fix) hit a CHANGELOG.md merge conflict after #155 merged first. All gates passed and CI is green.
- Needs a rebase of eng-105-next-sh-unbulleted-items onto main (resolve CHANGELOG.md), then re-run CI and merge. A rebase rework runs in the next pass.

### Answer

## Q117: #153 drive-loop without MCP + context cap: how to triage?
kind: decision
blocks: BACKLOG
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: D: adds behavior, needs a design
priority: low
thread: 1572827355263795210

Backlog triage for GitHub issue #153.
- Drive-loop should run with only the code-factory plugin and no MCP, plus a pass context cap (scripts/drive-loop.sh).
- Adds behavior and likely needs a design.

### Answer

## Q118: ENG-100 follow-ups: 2 items
kind: decision
blocks: BACKLOG
options: A) Keep defects only | B) Triage each | C) Drop all
recommendation: A: both are defects
priority: low
thread: 1572827367574085642

Backlog triage: ENG-100 follow-ups, 2 items.
- control.py fit: exit-4 reply can exceed the 1900-char cap with a long project path (defect, recommend A: standalone bug, low).
- control.py:71: request path computed outside the try, so a traceback instead of a named step on an uncreatable state dir (defect, recommend A: standalone bug, low).

### Answer

## Q119: M2 design follow-up: board.py lock under differing TMPDIR
kind: decision
blocks: BACKLOG
options: A) Keep defects only | B) Triage each | C) Drop all
recommendation: B: unconfirmed, triage it alone (likely debug)
priority: low
thread: 1572827371088781343

Backlog triage: M2 design follow-up, 1 item.
- bot/board.py locked() keeps its lock file in tempfile.gettempdir(); a sandbox TMPDIR differing from the bot's could make board and BACKLOG writes use different locks and lose an owner answer. Unconfirmed (nit-to-defect: needs a TMPDIR check).

### Answer

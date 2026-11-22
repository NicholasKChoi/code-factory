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

next: Q143

## Q140: ENG-118 follow-ups: 1 item (bot/run.py cancellation race)
kind: decision
blocks: none
options: A) Keep defects only: drops it as a nit | B) Triage it on its own | C) Drop all
recommendation: A: never observed, no wrong behavior shown
priority: low
thread: 1573960745711042640

ENG-118 left one follow-up in BACKLOG.md: bot/run.py request loop could leave a spawned drive process unrecorded if a cancellation lands inside asyncio.create_subprocess_exec. Never observed; no failure seen, so it reads as a nit.

### Answer

## Q141: PR #190 (ENG-128) has merge conflicts; rebase it onto main
kind: handoff
blocks: ENG-128 (question-bot.sh start reports unreachable service and honor…)
options: A) Done: rebased and pushed | B) Not now
recommendation: A: rebase the branch onto origin/main, resolve CHANGELOG, push, then the next pass merges it

PR #190 (ENG-128) passed every gate and CI but could not auto-merge: it conflicts with main after #189 merged (CHANGELOG.md, commands/manage.md).
- Needs a rebase onto main and a push; the next drive pass does not do this itself.

### Answer

## Q142: PR #191 (ENG-129) has merge conflicts; rebase it onto main
kind: handoff
blocks: ENG-129 (Mutation record keyed by break)
options: A) Done: rebased and pushed | B) Not now
recommendation: A: rebase the branch onto origin/main, resolve CHANGELOG, push, then the next pass merges it

PR #191 (ENG-129) passed every gate and CI but could not auto-merge: it conflicts with main after #189 merged (CHANGELOG.md, commands/manage.md).
- Needs a rebase onto main and a push; the next drive pass does not do this itself.

### Answer

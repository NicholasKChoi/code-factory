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

next: Q134

## Q127: Kill leaked test http.server PID 9255
kind: handoff
blocks: none
options: A) Done | B) Not now
recommendation: A: harmless but holds port 56017
thread: 1573792621338304552

A stray python3 http.server (PID 9255, port 56017, cwd a deleted /tmp/cf-acceptance dir) leaked from an ENG-112 implementer test run. Agents' kill was denied. Run `kill 9255` from a normal shell after checking it is that process. Nothing waits on it.

### Answer

## Q130: Restore the Load state sentence on #170 (ENG-117), or accept it as is?
kind: handoff
blocks: ENG-117 (lock.sh wait blocks until the manager lock is free)
options: A) Restore it (rework): the next pass does a text-only rework | B) Accept as is: merge #170 by hand
recommendation: A: the ticket criterion says all three statements agree
thread: 1573812388480819280
answered: 2026-11-22T00:56Z chat

PR #170 (ENG-117, lock.sh wait) passed every gate and CI is green, but the simplify trim removed the Load state sentence in commands/manage.md that names the wait offer as a Question board exception, which the ticket requires. Not auto-merged. Restoring it needs a text-only rework and a tech-lead update push.

### Answer
Neither A nor B. Rework ENG-117 to remove the owner question entirely, so no Question board exception exists: (1) `lock.sh acquire --wait [timeout]` decides in the script: interactive session (CODE_FACTORY_DRIVE_PASS unset) and holder is a drive -> wait with progress lines; under claude -p -> HELD at once as today. (2) While waiting it leaves a yield request that drive-loop.sh checks between passes, so the loop ends after its current pass and releases the lock. (3) manage.md Manager lock says only: acquire with --wait in the background, continue on ACQUIRED. Drop the Load state exception sentence and the HELD offer. Contract in the script header, tested in tests/acceptance. Supersedes the Q129 answer.

## Q131: Rebase #172 (ENG-119) onto main?
kind: handoff
blocks: ENG-119 (Point Re-spec route at the docs item step)
options: A) Rebase rework next pass | B) Resolve the conflict by hand
recommendation: A: a rebase rework resolves the CHANGELOG conflict
thread: 1573812393505726684

PR #172 (ENG-119) is green but conflicts with main after #171 merged (likely CHANGELOG.md). Not auto-merged.

### Answer

## Q132: Confirm M3 exit criteria (drive loop plugin-only, capped, discovery at start)?
kind: confirmation
blocks: M3 (A drive loop that runs lean and schedules discovery itself)
options: A) Confirm | B) Change: reply with edits
recommendation: A: criteria drawn from #153 and #132, sized to the question budget
priority: high
thread: 1573812548569141463

Confirm M3 exit criteria (drive loop: plugin-only passes with a context cap, discovery once per loop start).
- M3.1 plugin-only capped pass; M3.2 discovery at loop start, not a next.sh pick; M3.3 one owner of discovery scheduling (bot vs loop)
- Took backlog #153 and #132; left #50 and #87 for M4.

### Answer

## Q133: Restart code-factory-bot.service from a normal shell?
kind: handoff
blocks: none
options: A) Done | B) Not now
priority: low
thread: 1573834804116590662

The question bot runs as a systemd service this session cannot restart, so it may run stale bot/ code.
- Run in a normal shell: systemctl --user restart code-factory-bot.service
- Nothing else waits on it; the board keeps working meanwhile.

### Answer

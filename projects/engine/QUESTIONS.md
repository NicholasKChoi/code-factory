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

next: Q115

## Q110: M2 design: /drive while a drive loop already runs?
kind: decision
blocks: M2 (Drive and inspect a project from the question bot and from…)
options: A) Queue one more pass; refuse only when an interactive session holds the lock | B) Refuse for any holder
recommendation: A: issue #29 asks for the queue, and answers already work this way
research: design/M2.md
thread: 1572779691302191195

Design decision 1 of 4 for M2 (design/M2.md).
- A drive loop already running can take one queued extra pass.

### Answer

## Q111: M2 design: how does a session file work and start a drive?
kind: decision
blocks: M2 (Drive and inspect a project from the question bot and from…)
options: A) New commands /code-factory:file and /code-factory:drive | B) New manage modes
recommendation: A: B is easy to confuse with the in-session drive mode
research: design/M2.md
thread: 1572779694103855294

Design decision 2 of 4 for M2 (design/M2.md).
- Both call the same scripts/control.py the Discord slash commands use.

### Answer

## Q112: M2 design: what does /status show?
kind: decision
blocks: M2 (Drive and inspect a project from the question bot and from…)
options: A) Criterion's items plus ready tickets and last drive outcome and cost | B) A plus the rest of #39 (needs gh calls) | C) Only graph counts, open items, lock holder
recommendation: A: small, no gh calls
research: design/M2.md
thread: 1572779696796606580

Design decision 3 of 4 for M2 (design/M2.md).
- M2.2 requires only graph counts, open board items, and lock holder.

### Answer

## Q113: M2 design: a session asks for a drive but no bot serves the project?
kind: decision
blocks: M2 (Drive and inspect a project from the question bot and from…)
options: A) Request waits; command tries question-bot.sh start once | B) Session also starts drive-loop.sh itself when not sandboxed
recommendation: A: the bot stays the only launcher
research: design/M2.md
thread: 1572779700567412808

Design decision 4 of 4 for M2 (design/M2.md).
- The request is a file in the per-user state dir that the bot polls every 5s.

### Answer

## Q114: Approve the M2 design and its stated defaults?
kind: confirmation
blocks: M2 (Drive and inspect a project from the question bot and from…)
options: A) Approve | B) Change: reply with what to change
recommendation: A: defaults are in design/M2.md
research: design/M2.md
thread: 1572779711015157860

Approves design/M2.md and its defaults: one scripts/control.py shared by bot and session; bot runs it as a subprocess; drive requests in the per-user state dir; heartbeat file for bot liveness; no migration needed.
Answer the four decision items too.

### Answer

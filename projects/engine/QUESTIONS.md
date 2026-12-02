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
    followup: Q<m>                    (optional; the item this one continues: the bot posts this item
                                      in Q<m>'s thread and keeps the thread open until this item closes)
    retro: <milestone id>             (manager only, on the milestone-close retro handoff; not glossed)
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

next: Q196

## Q191: Triage: question-bot.sh start writes bot.pid without holding the lock
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: A: wrong behavior, plain cause; Priority medium
priority: low
thread: 1577546060006432788
answered: 2026-12-02T05:27Z discord

Backlog item from ENG-211 review, untagged.
- scripts/question-bot.sh start writes bot.pid (:211) even when its wrapper lost bot.lock to the systemd unit; later mismatched starts then exit 1.
- Behavior is wrong and the cause is plain: check the lock before writing bot.pid.

### Answer
A) standalone bug

## Q192: Triage: add static prompt checks to commands.lint
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: chore, no visible change; Priority medium
priority: low
thread: 1577546063416664187

Backlog item from the 2026-12-01 retro (Pattern 4), untagged.
- Append test_allow_coverage.py and migration-check.sh to commands.lint in REPO.md; two reworks failed CI on them (ENG-130, ENG-186).
- Config change only, nothing the owner sees changes.

### Answer

## Q193: Triage: add migration-number lesson to LESSONS.md
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: chore; Priority low
priority: low
thread: 1577546066012934206

Backlog item from the 2026-12-01 retro (Pattern 5), untagged.
- Add a LESSONS.md entry: migration number chosen at implementation time, migration tests assert stateVersion with assertGreaterEqual. Evidence: ENG-195, ENG-199, ENG-154, ENG-180/181.
- Prose in a state file, nothing the owner sees changes.

### Answer

## Q194: Triage: align review's Bar with tech-lead on unreachable inputs
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: B: one-phrase prompt wording fix, nothing owner-visible changes
priority: low
thread: 1577556797290717206

Review's bar says a defect reproduced with 'an input' blocks, while tech-lead treats an input no production code can produce as only a note. Follow-up from ENG-217 review.
- agents/review.md Bar vs agents/tech-lead.md disagree; fix is one phrase: add 'that production code can reach' to review's paragraph.
- Wording only, no behavior harm today.

### Answer

## Q195: Start milestone M5 design in an interactive session
kind: handoff
blocks: M5
options: A) Done | B) Not now
recommendation: A: nothing else is runnable
thread: 1577556816890691684

M4 is closed and the backlog holds queued (milestone) items. Starting M5 needs chat-mode design (designQuestions: chat), so the drive stops.
- Run in a terminal in the code repo: /code-factory:manage engine milestone M5
- Nothing else waits on it; triage Q191-Q194 proceed without it.

### Answer

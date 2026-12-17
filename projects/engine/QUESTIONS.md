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
    links: <url> <url> ...            (optional; at most 5 https:// URLs; filers only)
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

next: Q212

## Q206: ENG-240: keep as standalone Chore, or make it a milestone Feature?
kind: decision
blocks: ENG-240 (Check the mutation record before review sees it)
options: A) Keep Chore: ship now, retype ticket as Feature-sized standalone | B) Milestone feature: move to BACKLOG as (milestone), design first | C) Drop
recommendation: A: small, contained to one script plus three prompt call sites; the other gap (row definition) is mechanical and gets re-specced either way
research: reports/ENG-240-spec-gate-2.md
thread: 1583008309936656456

ENG-240 (check the mutation record before review) adds a new script mode, a manager re-run of the implementer, and blocking review findings. Spec-gate says that is new behavior, not a no-behavior-change Chore. Report: reports/ENG-240-spec-gate-2.md.

### Answer

## Q207: Triage ENG-236 follow-up: refresh call timeout and checkpoint re-read
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: B: a docs-only tweak to manage.md; behavior unchanged
priority: low
thread: 1583046772018651177

Follow-up from ENG-236 (merge.sh refresh docs).
- manage.md gives the refresh call no Bash timeout; the push can outlast the 2 min default
- refresh.py rewrites checkpoint.json without telling the manager to re-read it

### Answer

## Q208: Triage ENG-239 follow-up: babysitter step-1 stop wording and matching
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: A: a garbled report passing silently is wrong behavior
priority: low
thread: 1583046775424680067

Follow-up from ENG-239 (babysit step-1 stop route).
- babysitter.md description omits the step-1 stop report
- manage.md route fires on any verdict-less report, so a garbled report is quiet

### Answer

## Q209: ENG-226 follow-ups: 2 items
kind: decision
blocks: none
options: A) Keep defects only | B) Triage each | C) Drop all
recommendation: A: keep the drive-end.py lock.sh call, drop the test-isolation nit
priority: low
thread: 1583046777878216744

ENG-226 follow-ups: 2 items
- bot/run.py binds STATE_DIR at import before tests set XDG_STATE_HOME, so StartupTest reads real ~/.local/state (nit: test isolation)
- scripts/drive-end.py calls lock.sh status with no timeout, once per crashed log per 5s sweep (defect: can hang/slow the sweep)

### Answer

## Q210: Triage ENG-237 follow-up: refresh.py refuses milestone rows
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: B: no visible behavior change for current projects
priority: low
thread: 1583046783339069511

Follow-up from ENG-237.
- scripts/refresh.py:55 still refuses milestone rows, so a milestone PR with failed checks that is not behind gets no base merge

### Answer

## Q211: Restart the question bot service
kind: handoff
blocks: none
options: A) Done | B) Not now
recommendation: A: one command
thread: 1583047014206414940

The question bot runs as a systemd service that a headless pass cannot restart, and its code no longer matches the repo. Run in a shell outside Claude Code: systemctl --user restart code-factory-bot.service
- Waits on it: bot picks up current bot/ code
- Proceeds without it: all drive work

### Answer

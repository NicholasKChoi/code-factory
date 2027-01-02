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

next: Q252

## Q248: Restart the question bot after the drive-loop port merge
kind: handoff
blocks: none
options: A) Done | B) Not now
recommendation: A: the bot must pick up bot/ changes before the next drive start
thread: 1585545506719801385

PR #405 (ENG-309, drive-loop.sh -> drive-loop.py) merged and changed bot/. The running bot still runs the old code. In a normal shell run: systemctl --user restart code-factory-bot.service

### Answer

## Q249: Prune stale git worktree admin dirs
kind: handoff
blocks: none
options: A) Done | B) Not now
recommendation: A: harmless cleanup
thread: 1585545514227736626

checkout.py clean found 5 stale worktree admin dirs in .git/worktrees. In a normal shell run: git -C /home/choin/git/code-factory worktree prune. Nothing waits on it.

### Answer

## Q250: Triage: GitHub issue #410, run the manager in a cloud session
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: D: adds visible behavior and needs design
research: ../../discovery/standalone-2027-01-01-1.md
thread: 1588769677272817785

Discovery (standalone scan, 2027-01-01) found GitHub issue #410, filed untagged.
- Run the manager in a Claude Code cloud session; it adds visible behavior and needs a design.

### Answer

## Q251: Triage: unattended cloud-triggered passes
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: D: new scope, overlaps #410; or F to fold into it
research: ../../discovery/milestone-2027-01-01-1.md
thread: 1588769680825262090

Discovery (milestone scan, 2027-01-01, standard confidence) proposes unattended cloud runs.
- A merged factory PR or an hourly schedule starts the next /code-factory:pass in a cloud session.
- Open: spend with nobody present, where an unattended exit 10 or question goes, 2AM quiet hours; scheduled tasks are a research preview.
- Overlaps issue #410; answer D for both to make one milestone.

### Answer

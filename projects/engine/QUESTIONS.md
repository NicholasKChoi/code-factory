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

next: Q241

## Q235: Rebase stale M7 PRs #362 #369 #371 #372-#376 onto main
kind: handoff
options: A) Done | B) Not now
recommendation: A: after merging main into each branch
priority: high
thread: 1585045751631839283

Seven open M7 PRs are stale against main and cannot merge or pass CI. The factory's base-merge refresh refuses milestone rows (backlog item scripts/refresh.py:55), and no pass rebases them.
- #362 (ENG-302) and #369 (ENG-281): conflicts with main, merge-failed.
- #371 (ENG-307): CI acceptance 6 fails, likely stale next.sh refs.
- #372-#376 (ENG-278, 280, 285, 292, 305): just opened; #372 acceptance 5 fails because its branch lacks the merge-message.py port on main. Expect the same on the rest; #372/#373 also conflict with each other.
What proceeds without it: gates on other tickets (rework, spec) continue.
Run in a terminal in the code repo: /code-factory:manage engine babysit <PR> for each, or merge origin/main into each branch and push.

### Answer

## Q239: Restart the question bot service (ENG-305 merged)
kind: handoff
options: A) Done | B) Not now
recommendation: A: loads the merged question-bot.py
thread: 1585145011379642370

The question bot is running pre-ENG-305 code (merged this pass); a restart loads question-bot.py.
- Run in a normal shell: systemctl --user restart code-factory-bot.service
- Nothing else waits on it; drives and gates proceed without it.

### Answer

## Q240: Fix failing checks on #388 and #387 (M7 ports)
kind: handoff
blocks: ENG-286 (Port scripts/locate.sh to locate.py with a state-machine mo…), ENG-304 (Port pull-main.sh to pull-main.py)
options: A) Done | B) Not now
recommendation: A: babysit each PR
priority: high
thread: 1585149364928512040

Two open M7 PRs failed checks on their current heads and were declined by auto-merge.
- #388 (ENG-286, port locate): acceptance (4) fails at 57bbad7.
- #387 (ENG-304, port pull-main): a check fails at f27bb3e.
What proceeds without it: gates on other tickets; every remaining M7 ticket waits on open PRs.
Run in a terminal in the code repo: /code-factory:manage engine babysit 388, then babysit 387.

### Answer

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

next: Q232

## Q228: Lock script errors: match only the exit code, not the error text?
kind: decision
blocks: ENG-289 (Port lock.sh to lock.py)
options: A) Match exit code only: error text names the lock path or bad setting but can differ | B) Match error text exactly: not possible, the old text is bash's own
recommendation: A: exit code 1 matches today; exact old text cannot be reproduced in Python
research: reports/ENG-289-research-3.md
priority: high
thread: 1584865956780572754
answered: 2026-12-22T15:28Z discord

Only you can say how much a changed error message is acceptable; the Python port of the lock script (ENG-289) waits on this.
- Unusable lock file today: bash prints its own message with a script path and line number, which Python cannot copy.
- Bad lease setting today: a Python traceback, exit 1. The port would print a short error naming the setting, exit 1.
- Under A, tests check exit code and normal output only, never error text.

### Answer
A) Match exit code only: error text names the lock path or bad setting but can differ

## Q229: Keep lock-script protection after the rewrite? Swap lock.sh for lock.py on the critical-path list
kind: decision
blocks: ENG-289 (Port lock.sh to lock.py)
options: A) Swap lock.sh for lock.py on the list after merge: same extra review care, no new work | B) Drop it or list other files: you name them, ticket waits
recommendation: A: same risky code; manager applies the swap right after merge
research: reports/ENG-289-research-4.md
links: https://github.com/NicholasKChoi/code-factory/blob/2e4da67114ef535c01ccffbcc59d7812ecafb830/projects/engine/reports/ENG-289-spec-gate-2.md
priority: high
thread: 1584865960706310246
answered: 2026-12-22T15:28Z discord

Only you can say which files stay under the extra-care list; ENG-289 cannot be re-specified until it is settled. The rewrite deletes lock.sh, which the list still names.

### Answer
A) Swap lock.sh for lock.py on the list after merge: same extra review care, no new work

## Q230: Skip the real-mount case in the state-migration test model?
kind: decision
blocks: ENG-296 (Port migrate-state.sh to migrate-state.py behind a total st…)
options: A) Skip it: mount refusal tested by a stand-in mount table, checker untouched | B) Change the model checker to accept an exit with no path to it: wider, riskier ticket
recommendation: A: same protection; the shared checker stays as is
research: reports/ENG-296-research-5.md
links: https://github.com/NicholasKChoi/code-factory/blob/2e4da67114ef535c01ccffbcc59d7812ecafb830/projects/engine/reports/ENG-296-spec-gate-4.md
priority: high
thread: 1584865968608510052
answered: 2026-12-22T15:28Z discord

Only you can pick between a smaller ticket and a checker change every later port depends on; ENG-296 cannot be re-specified until you answer.
- The port must refuse to run when the directory is a mount, and a real mount cannot be built in a test.
- A: the model leaves that case out and a fake mount table covers it. B: the checker learns to allow it: more work and risk.

### Answer
A) Skip it: mount refusal tested by a stand-in mount table, checker untouched

## Q231: Restart the question bot service?
kind: handoff
options: A) Done | B) Not now
recommendation: A: restart so the board posts
priority: low
thread: 1584867198193893396
answered: 2026-12-22T15:28Z discord

The question bot running does not match this repo's start, so new board items may not post. Run in a terminal: systemctl --user restart code-factory-bot.service
- Waits on it: Discord posting of Q228-Q230.
- Proceeds without it: all other work.

### Answer
A) Done

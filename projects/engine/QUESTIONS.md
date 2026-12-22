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

next: Q236

## Q232: ENG-280 follow-ups: 1 items
kind: decision
options: A) Keep defects only: file the 1 bug as a standalone ticket | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: wrong exit code and message on bad input, small fix; standalone bug, Low
research: reports/backlog-triage-research-6.md
priority: low
thread: 1585037336880742522

You decide whether this small defect is worth a ticket; nothing else waits on it.
Decided so far: The script ports kept every old shell quirk on purpose, and bugs found were sent to the backlog.
- Defect (recommend standalone bug, Low): the merge script rejects a merge-message trailer containing a line feed but not one containing a carriage return, so that input ends as a "declined, merge-failed" message with exit 3 instead of a plain usage error with exit 2. Harm: a confusing message on bad input only.

### Answer

## Q233: ENG-278 follow-ups: 1 items
kind: decision
options: A) Keep defects only: file the 1 bug as a standalone ticket | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: a crash on bad input, small fix; standalone bug, Low
research: reports/backlog-triage-research-6.md
priority: low
thread: 1585037339405590678

You decide whether this small defect is worth a ticket; nothing else waits on it.
Decided so far: The script ports kept every old shell quirk on purpose, and bugs found were sent to the backlog.
- Defect (recommend standalone bug, Low): the stale-body check crashes with exit 1 and a traceback when its repo argument has no slash, instead of a usage error. Harm: only a mistyped call.

### Answer

## Q234: ENG-306 follow-ups: 2 items
kind: decision
options: A) Keep defects only: file the drive-cost bug, drop the test-helper note | B) Triage each: I pick per entry | C) Drop all: nothing is filed
recommendation: A: the drive-cost crash breaks a real action in new projects; standalone bug, Medium. The test-helper note harms nothing
research: reports/backlog-triage-research-6.md
priority: low
thread: 1585037341863710920

You decide which of these 2 entries deserve a ticket; nothing else waits on it.
- Defect (recommend standalone bug, Medium): the drive-cost script exits 1 ("cannot list reports") for a project with no reports folder, so the first retro gather in a fresh project reports "source cost failed".
- Nit (recommend drop): the acceptance-test helper that unpacks old shell scripts extracts only the scripts folder, so a ported script whose old shell version needs a sibling folder must override one path. Harm: a note for future porters only.

### Answer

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

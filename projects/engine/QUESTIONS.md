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

next: Q37

## Q32: Merge PRs #54-#62 (all green, draft)? Run: gh pr ready N && gh pr merge N --squash --admin from a normal shell, or allow it
kind: handoff
blocks: ENG-013 (Drive loop renewer releases stdout and stderr), ENG-014 (Test that only standalone can be due early), ENG-016 (checkout.sh prefixes every git error), ENG-017 (graph.sh list without columns), ENG-020 (Name the gh api PATCH fallback for PR edits), ENG-021 (Push with an HTTPS fallback), ENG-022 (common.md: PROJECT_DIR optional for discovery), ENG-023 (Wrap long lines in init and manage), ENG-026 (gitattributes union merge for CHANGELOG)
options: A) Done | B) Not now
recommendation: A: low-risk, CI green; review #62 first
thread: 1571666443123163247

Auto-merge (maxMergeRisk high) was denied by the permission classifier in the headless pass, so nothing merged. All 9 PRs are draft with green CI; #62 (ENG-021 HTTPS push fallback) is merge risk high, the rest low.
- Merge bottom-up is unnecessary: all base on main. Expect CHANGELOG.md conflicts after the first merges; #57 (union merge rule) first helps only locally, not on GitHub.

### Answer

## Q33: Triage: Backlog triage skipped in drive passes (#49)
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: standalone bug: standard
research: discovery/standalone-2026-11-15-2.md
thread: 1571666804739150005

Discovery found this backlog item (see BACKLOG.md and discovery/standalone-2026-11-15-2.md).

### Answer

## Q34: Triage: Close source GitHub issues on merge (#46)
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: standalone chore: standard
research: discovery/standalone-2026-11-15-2.md
thread: 1571666807000014959

Discovery found this backlog item (see BACKLOG.md and discovery/standalone-2026-11-15-2.md).

### Answer

## Q35: Triage: Backlog intake match by file and symbol (#48)
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: standalone chore: standard
research: discovery/standalone-2026-11-15-2.md
thread: 1571666809353146594

Discovery found this backlog item (see BACKLOG.md and discovery/standalone-2026-11-15-2.md).

### Answer

## Q36: Triage: init warn when autoMerge needs checks but no CI (#45)
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: standalone chore: low
research: discovery/standalone-2026-11-15-2.md
thread: 1571666812238692362

Discovery found this backlog item (see BACKLOG.md and discovery/standalone-2026-11-15-2.md).

### Answer

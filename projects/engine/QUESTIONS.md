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

next: Q204

## Q202: ENG-227: test the footer label in a script, or accept a review-only hook criterion?
kind: decision
blocks: ENG-227 (The prompt footer shows a stopped drive and open board item…)
options: A) Script + test: add 'drive-end.py footer <FACTORY_DIR> [--disconnected]' that prints the full label or nothing, test it, leave only the wiring to review | B) Review-only: accept criterion 10 as checked in review and record that as a Decision in PROJECT.md
recommendation: A: runnable logic gets a test; the repo rule moves mechanical steps into scripts
research: reports/ENG-227-spec-gate-2.md
priority: low
thread: 1582466391955476530

ENG-227 (prompt footer shows a stopped drive and open board items) failed its spec check: acceptance criterion 10 (the hook's label composition: resting label, 'disconnected · <footer>', empty output, failure, lock precedence) can only be confirmed by a reviewer reading hooks/register.ts, and no test would fail if the join or fallback were wrong.
- Spec-gate report: reports/ENG-227-spec-gate-2.md

### Answer

## Q203: ENG-229: how to type the new lint warning rule?
kind: decision
blocks: ENG-229 (Lint structure-claim warning)
options: A) Standalone bug: treat the missing warning as a lint defect, fix the Context line | B) Milestone: drop the standalone ticket and tag the backlog item (milestone) | C) Drop it
recommendation: B: it adds visible behavior, which belongs in a milestone
research: reports/ENG-229-spec-gate-2.md
priority: low
thread: 1582466394501685328

ENG-229 (lint warning for structure claims) is typed Chore, but it adds a new warning that prints new owner-visible script output, so Chore is wrong and its Context line 'no behavior the owner sees changes' is untrue. Standalone tickets are only bug, chore, or docs.
- Spec-gate report: reports/ENG-229-spec-gate-2.md

### Answer

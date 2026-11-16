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

next: Q40

## Q37: Merge #55-#62 from a normal shell (classifier blocked the merge)
kind: handoff
blocks: ENG-014 (Test that only standalone can be due early), ENG-016 (checkout.sh prefixes every git error), ENG-017 (graph.sh list without columns), ENG-020 (Name the gh api PATCH fallback for PR edits), ENG-021 (Push with an HTTPS fallback), ENG-022 (common.md: PROJECT_DIR optional for discovery), ENG-023 (Wrap long lines in init and manage), ENG-026 (gitattributes union merge for CHANGELOG)
options: A) Done | B) Not now
recommendation: A: owner approved; CI green
thread: 1571667834411421857
answered: 2026-11-16T02:13Z discord

Merge PRs #55-#62: owner said "Just merge" on the board; gh pr ready/merge was blocked by the auto-mode classifier after #54 merged. Run from a normal shell:
- for n in 55 56 57 58 59 60 61 62; do gh pr ready $n && gh pr merge $n --squash --admin; done
Expect CHANGELOG.md conflicts after the first merges; rebase the PR branch if one appears. Q32 answered "Just merge"; delete Q32 once merged.

### Answer
Try it again

## Q38: ENG-027: for a milestone issue covered by several tickets, who carries Fixes #n?
kind: decision
blocks: ENG-027 (Close source GitHub issue when the fix merges)
options: A) Every ticket naming the issue: issue may close when the first PR merges, siblings still open | B) Only the last ticket: issue closes at the end, needs ordering knowledge
recommendation: B: closes only when the work is done
research: none
thread: 1571668254177497210
answered: 2026-11-16T02:13Z discord

ENG-027 (close source GitHub issue on merge) adds Fixes #<n> to PR bodies. GitHub closes an issue when a PR merges into the default branch.
- Standalone tickets never stack, so only milestone tickets covering one issue matter.

### Answer
B) Only the last ticket: issue closes at the end, needs ordering knowledge

## Q39: Triage: init offers gh PR/merge allow rules (#64)
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop (already doing it by hand)
recommendation: B: no visible behavior change; drop if your uncommitted edits cover it
research: discovery/standalone-2026-11-15-3.md
thread: 1571710023619575979

Discovery found GitHub #64 (init should offer gh PR and merge allow rules). Your main checkout already has uncommitted edits to allow.sh, init.md, upgrade.md, manage.md that look like this work, so you may be doing it by hand.
- Report: discovery/standalone-2026-11-15-3.md

### Answer

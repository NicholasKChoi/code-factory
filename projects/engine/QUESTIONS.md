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

next: Q5

## Q2: Stacked PRs: plan GitHub's built-in stacked PRs as a later milestone?
kind: decision
blocks: backlog
options: A) Standalone bug: fix a defect now | B) Standalone chore: one small ticket now | C) Debug: cause unknown | D) Later milestone: planned after the current one | E) Docs only: fix the guide sentence | F) Drop: stay with hand-built stacks
recommendation: D: touches rebase, merge and several agents, too big for one ticket
research: reports/backlog-research-1.md
thread: 1571282884579295414

You decide whether to bet on a GitHub feature still in preview; nothing else waits on this.
- Today the factory builds PR stacks by hand and repairs them when a lower PR merges; GitHub's built-in stacks would do the retargeting for you.
- The guide claims the factory already handles GitHub's stack links, but nothing in it does.
- Risk: GitHub calls the feature a preview, and it needs GitHub CLI 2.90 or newer.

### Answer

## Q3: Drive-loop spend: add cost totals to the drive log as a small chore?
kind: decision
blocks: backlog
options: A) Standalone bug: fix a defect now | B) Small chore, medium priority: add totals to the log; the dollar cap waits | C) Debug: cause unknown | D) Later milestone: totals and dollar cap together | E) Docs only | F) Drop: keep logs as they are
recommendation: B: totals are one small change; the cap changes when loops stop and needs design
research: reports/backlog-research-1.md
thread: 1571282887142023198

You decide how much to spend on cost control for unattended runs; nothing else waits on this.
- Today the drive log shows each pass's cost but never a running or final total; the loop stops only at 20 passes, with no dollar limit.
- Totals let retros see cost per ticket. A dollar cap is the real brake and would be a later milestone.
- Choose D to do both together.

### Answer

## Q4: Approve the M1 design and its defaults?
kind: confirmation
blocks: M1 (Sandbox-safe task checkouts and a scripts acceptance harness)
options: A) Approve: plan M1 tickets | B) Change: reply with what to change
recommendation: A: no open decisions; defaults are the lowest-churn choices
research: design/M1.md
thread: 1571285427812565117

M1 design is written (reports: design/M1.md). Approving it approves every default below; nothing here needs a separate decision.
- Task and scratch checkouts become standalone clones under worktreeRoot, managed by one new scripts/checkout.sh (task, scratch, fetch, remove, clean, convert); nothing writes the code repo's .git/worktrees (issue #28)
- Acceptance harness: Python unittest in tests/acceptance/, run by commands.acceptance, against a temp code repo, bare origin and state clone
- Branches move between clones by local fetch, not pushed early; clones carry no alternates
- Migration 005 (required) and stateVersion 5 convert existing task worktrees in place, keeping branches and uncommitted files
- worktreeRoot field name kept; cleanup no longer removes .claude/worktrees leftovers; clean keeps unmatched task checkouts
- The agent-prompt rewrite (13 agents, common.md, manage.md, init.md, debug, guide) ships as one ticket so the rules-agree invariant holds

### Answer

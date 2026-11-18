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

next: Q107

## Q102: Drive discovery fix (#132): plan it as a milestone with a design first?
kind: decision
blocks: backlog
options: A) Milestone: design first (locking, scheduling), then tickets | B) Standalone bug: one small PR, design calls made in the ticket | C) Drop it: tickets keep waiting on due scans | D) Leave in backlog: decide later
recommendation: A: it adds behavior with open locking and scheduling choices
research: reports/triage-132-research-1.md
thread: 1572472634610819073
priority: low

You decide how much process this gets; the entry stays in the backlog until you answer.
- Today a due discovery scan runs as its own drive pass before ready tickets, so tickets wait a full pass. Issue #132 asks to run it once per loop start, alongside ticket work.
- Open design points: locking so two scans never overlap, and scheduling once per startup. That is why discovery suggests a milestone (medium priority).
- A standalone bug would be cheaper (one PR) but would make those design calls inside a ticket.

### Answer

## Q103: ENG-088: how many times to relaunch simplify before stopping the batch?
kind: decision
blocks: ENG-088 (batch gate simplify agent must run /simplify and prove it)
options: A) once: matches the rerun-once rule for missing reports | B) twice: tolerates a flaky agent, costs another run
recommendation: A: same bound the manager already uses for agents that return no report
thread: 1572473427200184410

ENG-088 (make batch-gate simplify prove it ran /simplify): a report without the proof line fails the simplify pass and the manager relaunches it. Issue #67 says only 'relaunch'.

### Answer

## Q104: ENG-091: keep ticket ids out of the squash commit body?
kind: decision
blocks: ENG-091 (squash and merge commits carry a type badge and a context b…)
options: A) keep them out: commit history stays readable without the state branch | B) allow them in Source: traceable to tickets
recommendation: A: ticket ids mean nothing in the code repo history
thread: 1572473430047985694

ENG-091 (squash commit gets a type badge and body): the merge body lists summary, Source, merge risk, pipeline. Source may carry ticket ids.

### Answer

## Q105: ENG-091: allow '(#<n>)' in the squash subject, or drop it?
kind: decision
blocks: ENG-091 (squash and merge commits carry a type badge and a context b…)
options: A) drop it: keeps the common.md rule, no exception | B) allow it: GitHub's default squash subject links the PR; common.md gets an exception for merge commits
recommendation: A: no rule change needed
thread: 1572474200944545924

ENG-091 would suffix the squash subject with (#<n>), but references/common.md says never put a PR number in a commit message.

### Answer

## Q106: Triage backlog item: let terminal sessions file work and start a drive. How should it be handled?
kind: decision
blocks: backlog
options: A) Standalone bug: fix as one small ticket|B) Standalone chore: one small ticket|C) Debug first: cause unknown|D) Milestone: design it together with the status and re-run-drive commands|E) Docs only: document the manual workaround|F) Drop: leave terminal sessions as they are
recommendation: D: it adds new behavior and should be designed with the two related command requests
research: reports/triage-133-research-1.md
priority: low
thread: 1572474767435497512

Only you can decide how much effort this deserves; nothing else waits on it.
- Today /bug, /chore and /docs work only in Discord. A terminal session had to hand-write four backlog lines, and no drive started until the bot was restarted.
- Needs a new plugin command plus a safe way for a sandboxed session to ask for a drive. That is new behavior, not a fix.
- Related: the Discord command to re-run a drive after a blocker is fixed, and the /status command. Both are already milestones; designing together avoids two competing request channels.

### Answer

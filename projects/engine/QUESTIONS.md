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

next: Q221

## Q219: Should a refused rebase of a PR ever launch the rebase agent? No: the script sends it to you instead
kind: decision
blocks: ENG-251 (rebase.sh --caller prints the next action and records pushe…)
options: A) Refusals go to Needs you, no agent launch: the script decides, with a test per cause | B) Refusals still launch the agent behind a tested check script: one extra launch per base change
recommendation: A: the script already knows why it refused, and a force-push of a PR awaiting merge cannot be undone by a revert
research: reports/ENG-251-research-8.md
priority: low
thread: 1584398473581690970

You decide how much risk to accept on a PR awaiting merge; the rebase-caller ticket (ENG-251, action lines for the rebase callers) is stalled until this is settled.
Decided so far: scripts print what to do and the manager acts; bookkeeping writes stay in the script.
- Today only a written rule in the rebase agent's prompt stops it force-pushing a refused PR, with no test behind it.
- Refusal causes: PR not in review, already clean (not behind or conflicting), or expected tip is not the branch tip.
- Under B, an already-clean PR launches one cheap agent per base change; under A it goes to Needs you, as today.

### Answer

## Q220: #347 not auto-merged: CI still pending
kind: handoff
blocks: ENG-260 (checks-evidence head length 7-40)
options: A) Done | B) Not now
recommendation: B: the next pass retries
links: https://github.com/NicholasKChoi/code-factory/pull/347
thread: 1584411331275137085

PR #347 (ENG-260, checks-evidence head length 7-40) is open and gates passed, but one CI check (acceptance 4) was still pending at the 5-minute wait.
- The next drive pass retries Auto-merge on its own; nothing needed unless it stays red.

### Answer

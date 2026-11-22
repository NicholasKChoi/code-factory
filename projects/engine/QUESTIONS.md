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

next: Q140

## Q135: Approve the M3 design and its defaults?
kind: confirmation
blocks: M3 (A drive loop that runs lean and schedules discovery itself)
options: A) Approve: go on to planning | B) Change: reply with what
recommendation: A: defaults match the issues #132/#153 and the cost baseline
research: design/M3.md
thread: 1573915314708811776

M3 design (design/M3.md) covers M3.1-M3.6, no migration. Approving it also approves these defaults:
- Plugin-only isolation by flags (not --bare); extra plugins/MCP that still load get an issue: line, not a failure
- Context cap is cooperative (manager checks before each unit of work, ends the pass cleanly), env-only, floor 100k
- Discovery runs as its own session at loop start; next.sh skips the discover pick in drive passes; interactive drive keeps it
- Bot's first discovery check delayed one interval
- tech-lead on sonnet for low/standard batches, opus if any member is high; simplify only on high-risk tasks
- drive-cost.py covers drive-loop sessions, retro reports cost for its own project

### Answer

## Q136: Default drive pass context cap?
kind: decision
blocks: M3.1 (`scripts/drive-loop.sh` runs each pass with only the code-f…)
options: A) 150000: ends ~4 of 26 past passes early | B) 120000: cheaper, ends more passes early | C) off: no cap, no cost control
recommendation: A: bounds the tail without cutting most passes
research: design/M3.md
thread: 1573915318353535038

Sets how large a pass may grow before it ends cleanly and the next pass resumes from files.
- Measured pass peaks were about 88k-190k tokens
- 150k would have ended about 4 of the last 26 passes early

### Answer

## Q137: Keep the bot's hourly discovery trigger (only starting a loop)?
kind: decision
blocks: M3.3 (`bot/run.py` `discovery_loop` and `drive-loop.sh` agree on…)
options: A) Keep: quiet weeks still get a scan | B) Drop: loop start is the only scheduler
recommendation: A: otherwise nothing scans while idle
research: design/M3.md
thread: 1573915320614391850

The bot hourly triggers discovery; M3 moves scheduling to loop start.
- Keep: bot only starts a loop when discovery is due
- Drop: a quiet week runs no standalone scan

### Answer

## Q138: Triage ENG-122 follow-up: babysit CI wait dies in a drive pass
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: A: behavior is wrong and the cause is plain
priority: low
thread: 1573915441385054240

Triage for a follow-up from ENG-122: in a drive pass, babysitting waits on CI via a background ci-wait.sh that dies when claude -p ends (commands/manage.md Mode drive, Mode babysit).
- Same loss ENG-122 fixed for agents.

### Answer

## Q139: Triage ENG-125 follow-up: mutation record misses untracked files, no pipefail
kind: decision
blocks: none
options: A) standalone bug | B) standalone chore | C) debug | D) milestone | E) docs | F) drop
recommendation: A: the check can pass on a real break
priority: low
thread: 1573915447110139976

Triage for a follow-up from ENG-125: the mutation before/after record in agents/implementer.md and agents/acceptance-test.md hashes only the tracked diff and its pipe lacks pipefail, so a break in an untracked file goes unseen.
- Evidence: reports/ENG-125-review-6.md.

### Answer

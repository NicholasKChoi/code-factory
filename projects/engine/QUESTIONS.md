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

next: Q61

## Q56: Make step 4 treat a simplify-rewritten stacked update branch as 'no move'?
kind: decision
blocks: none
options: A) Yes, file a standalone bug (standard): step 4 accepts a branch simplify rewrote while origin is unmoved | B) No: keep the stop, a human unsticks it | C) Debug first: reproduce the stop end to end before deciding
recommendation: A: removes a guaranteed human stop in stacked updates; ENG-046's trace is read from code, not reproduced, so C is the cautious alternative
research: reports/ENG-046-ticket-2.md
thread: 1571783262274068551

ENG-046 (merged) made the replay-guard stop message honest, but its review and tip-top trace found a related gap you may want fixed separately.
- After simplify rewrites an upper stacked update branch (because its lower branch moved), origin/<upper> has not moved, so the branch no longer descends from it and Batch gate step 4's re-check always stops that batch on the replay guard (exit 4).
- Today a human has to unstick every such stacked update; standalone work never stacks, so this only hits milestone stacks with an open PR below an update.

### Answer

## Q57: Remind you about leftover worktree folders on every cleanup pass, or only once?
kind: decision
blocks: ENG-050 (Stale worktree admin dirs and fetch gc)
options: A) Every pass until fixed: a repeat line each time, no extra state to store | B) Once only: quieter, but needs a marker file and a forgotten fix stays hidden
recommendation: A: matches how the existing kept lines repeat, adds no file to keep in sync
research: reports/ENG-050-research-1.md
thread: 1571784131728248852

Only you can settle how noisy the reminder should be; the fix for stale folders in the code repo waits on it.
- The factory leaves old worktree folders in the code repo's .git/worktrees. In the sandbox they are read-only, so every fetch shows an error until you run git worktree prune in a normal shell.
- The cleanup step will print one line with the count and the exact prune command. It never prunes by itself.
- A: the line shows on every cleanup pass until you prune. B: it shows once, then stays silent even if you have not pruned.

### Answer

## Q58: Turn on automatic state upgrades in repos that already exist?
kind: decision
blocks: ENG-051 (Auto-upgrade state in manager pass)
options: A) Off for existing repos: you opt in, new repos get it on | B) On for existing repos: drives upgrade state unattended right away
recommendation: A: a drive changes and commits your state only after you opt in; the cost is one setting to flip
research: reports/ENG-050-research-1.md
thread: 1571784133913612300

Only you can decide how much a drive may change your repo's state files without you present; the auto-upgrade feature waits on it.
- A drive would apply pending state upgrades itself, commit them, and push if state pushing is on. Today you run the upgrade by hand and it refuses during a drive.
- New repos get the setting on by default (per GitHub #85).
- A: the upgrade step adds the setting as off to existing repos; nothing changes until you turn it on. B: it adds it as on, so the next drive after a plugin update upgrades and commits state on its own.

### Answer

## Q59: Upgrade steps with no 'safe to run unattended' label: assume they are safe?
kind: decision
blocks: ENG-051 (Auto-upgrade state in manager pass)
options: A) Treat unlabeled as safe: no edits to the 6 old steps; they stop themselves if they need you | B) Label the 6 old steps by hand: explicit, but 6 more files change
recommendation: A: shell steps already stop and ask for a normal shell, and the markdown ones are plain config edits (check 005's allow.sh first)
research: reports/ENG-050-research-1.md
thread: 1571784137218588723

Only you can weigh the risk of an unattended upgrade; the auto-upgrade feature waits on it.
- New upgrade steps will carry an unattended: yes or no label. The 6 existing ones (001 to 006) have none.
- A: a missing label counts as yes. Shell steps stop themselves and hand you a command when they need a normal shell; 002, 003, 004, 006 are plain config edits. Note 005 runs allow.sh, which would then run unattended.
- B: add unattended: yes to all 6 files. Same behavior today, but a future unlabeled step could not slip through as safe.

### Answer

## Q60: Ticket 'start a drive pass for each project at bot startup' as what kind of work?
kind: decision
blocks: none
options: A) Standalone bug: a defect fix, one PR | B) Standalone chore: small improvement, one PR, standard priority | C) Debug first: cause unknown, investigate before a ticket | D) Milestone: bigger planned work | E) Docs only | F) Drop it: remove from backlog
recommendation: B: no visible bug, the bot only starts a loop at boot when a scanner is due, and the issue's acceptance is clear
research: reports/backlog-triage-research-2.md
thread: 1571953137189785610

Only you can set how this gets scheduled; it is a backlog item with no ticket yet, and nothing else waits on it.
- After a bot restart, projects with pending work sit idle until a scanner comes due, instead of starting a drive pass right away (GitHub #99).
- No wrong behavior is visible today, and the issue's acceptance is clear, so it fits one small ticket. Priority standard.

### Answer

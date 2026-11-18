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

next: Q101

## Q87: #75 graph.sh rework guard: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: B: small guard on a working script; Priority medium
research: reports/triage-board-research-3.md
thread: 1572459255175581777

You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #75: scripts/graph.sh lets the manager mark a ticket "rework" without a new Rework section in the ticket. It happened six times in two manager sessions, so rework history is lost. Fix: make the script refuse that status change.
- Recommended: B (chore), Priority medium. It is a guard on a working script, small to do, not a user-facing defect.

### Answer

## Q88: #74 ticket-lint Invariants: none check: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: B: small lint improvement; Priority medium
research: reports/triage-board-research-3.md
thread: 1572459257973186641

You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #74: scripts/ticket-lint.py accepts "Invariants: none" on a ticket even when a file in its Scope matches a rule's path pattern in the invariants file. Fix: make the lint flag that mismatch so tickets stop skipping rules that apply.
- Recommended: B (chore), Priority medium. It is a lint improvement, small, and no one is blocked.

### Answer

## Q89: #29 bot /drive command: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: D: new command with design choices; pairs with #39
research: reports/triage-board-research-3.md
thread: 1572459260372328528

You decide how this issue is tracked; the scanner's pick is milestone, bundled with the /status issue (#39) in one design. Nothing else waits on it.
- GitHub issue #29: after you fix an outside blocker, the question bot has no command to re-run a drive pass; bot/slash.py has no /drive. Today you must start it from the repo.
- Recommended: D (milestone). It adds a new bot command that runs work, with design choices (who may run it, what it reports back), and it pairs naturally with #39.

### Answer

## Q90: #39 bot /status command: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: D: design together with #29
research: reports/triage-board-research-3.md
thread: 1572459263274782852

You decide how this issue is tracked; the scanner's pick is milestone, designed together with the /drive issue (#29). Nothing else waits on it.
- GitHub issue #39: add a /status [project] command to the question bot (bot/slash.py), so you can see a project's progress from Discord on your phone.
- Recommended: D (milestone), designed with #29. Both add commands in the same file and share choices about output format and permissions.

### Answer

## Q91: #40 designer: list what already exists at each target: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: B: one prompt edit, effect cannot be shown; Priority medium
research: reports/triage-batch-research-1.md
thread: 1572459762975637566

You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #40: agents/designer.md should make the designer list what can already exist at each name-addressed target (file, directory, link, branch). ENG-003, 004, 005 were re-specified, about 8 spec-gate rounds, over checkout.sh edge cases.
- Recommended: B (chore), Priority medium. A prompt-wording change in one file; its effect cannot be proven.

### Answer

## Q92: #42 designer: trace every caller of a new contract: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: B: one prompt rule, the contradiction is already fixed; Priority medium
research: reports/triage-batch-research-1.md
thread: 1572459766247198802

You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #42: agents/designer.md should make the designer trace every caller of a new contract to the arguments it has. ENG-006 was reworked because discovery was launched without a project directory. The common.md contradiction is already fixed.
- Recommended: B (chore), Priority medium.

### Answer

## Q93: #44 git network calls hang in sandbox: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: A: real defect with a clear fix; Priority high
research: reports/triage-batch-research-1.md
thread: 1572459770361815172

You decide how this issue is tracked; the scanner's pick is a bug. Nothing else waits on it.
- GitHub issue #44: git push, fetch and ls-remote over SSH hung 6 times in sandboxed sessions; checkout.sh has no bound. A hang stalls a run until the tool timeout, and one stalled agent read a stale origin/main. Fix: bound the calls and fall back to HTTPS.
- Recommended: A (bug), Priority high.

### Answer

## Q94: #50 cap open triage questions: how to track it?
kind: decision
options: A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation: D: new settings, a migration and intake changes need a design; Priority medium
research: reports/triage-batch-research-1.md
thread: 1572459772773404783

You decide how this issue is tracked; the scanner's pick is milestone. Nothing else waits on it.
- GitHub issue #50: 18 triage questions were filed at once after the M1 retro, too many to clear from a phone. Proposal: triage.maxOpen with a digest, and auto-triage per class and confidence.
- Adds REPO.md fields, a migration with a stateVersion bump, and manage.md intake changes. Recommended: D (milestone), Priority medium.

### Answer

## Q95: #76 report paths by script: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: A: proven bug, Priority high
thread: 1572460069801435246

GitHub issue #76 asks for a script that allocates report paths; repeats #11, five reports overwritten.

### Answer

## Q96: #73 implementer runs acceptance specs: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: rule edit across agents, Priority medium
thread: 1572460071974207558

GitHub issue #73: implementer should run and mutation-check acceptance specs it writes; review is the first to run them today.

### Answer

## Q97: #67 simplify must run /simplify: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: Priority medium
thread: 1572460075065278546

GitHub issue #67: batch gate simplify agent did not run /simplify.

### Answer

## Q98: #68 tech-lead reachability check: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: Priority medium
thread: 1572460077376471091

GitHub issue #68: tech-lead should check reachability before a blocker; false blocker burned rework cap.

### Answer

## Q99: #86 squash commit badge and body: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: B: Priority low
thread: 1572460080815673387

GitHub issue #86: squash commits for chore/docs PRs lack a type badge and body context.

### Answer

## Q100: #87 model escalation ladder: how to track it?
kind: decision
blocks: backlog
options: A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop
recommendation: D: adds behavior and a config field, needs a design
thread: 1572460362215850145

GitHub issue #87: when a sonnet implementation bounces on correctness, escalate one model rung per bounce (sonnet -> opus -> fable), capped by an opt-in models.escalationCeiling so cost stays under the owner's control.
- Adds a REPO.md field, so it needs a design, a migration, and readers in agents/ and commands/.
- Open decision: how pinned model overrides interact with the ladder.

### Answer

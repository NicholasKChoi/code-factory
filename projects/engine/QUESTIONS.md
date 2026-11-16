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

next: Q65

## Q63: A batch of stacked PRs stops early today. Let the bot force-push the rewritten upper PR to avoid that? No: keep the early stop, fix it elsewhere
kind: decision
blocks: ENG-060 (Batch gate re-check accepts simplify rewrite)
options: A) Let the bot force-push the rewritten upper PR, guarded so it only overwrites what it last saw: stack batches go through unattended, but a second bot role may now overwrite remote branches | B) Keep the early stop, fix the cause elsewhere (simplify leaves the upper PR alone, or the rebase bot handles the stack): force-push stays with one bot, needs a new small spec | C) Drop the ticket: such batches keep stopping and you unstick them by hand
recommendation: B: it keeps overwriting remote branches confined to the one bot already trusted to do it; the stop today is safe because nothing is pushed
research: reports/ENG-060-research-1.md
thread: 1571981653231014079

Only you can change who may overwrite a PR branch on the remote. When a stacked batch trims the lower PR, the upper PR's commits are rewritten. Today the batch stops before pushing anything, so both PRs stay consistent and you unstick it. The ticket's fix removes that stop, but then the bot pushes the lower PR and the upper push is rejected, leaving the stack half-updated and still needing you, later. Making that push succeed needs a force push.
- A changes a rule that only the rebase bot may force-push, and touches the merging-stays-gated and rules-agree-across-agents invariants. The ticket needs a re-spec with push steps traced.
- B withdraws the current ticket work (branch eng-060-batch-gate-recheck-simplify-rewrite, tip a5c97f5) and needs a new small spec. Stacked batches keep stopping until it lands.
- C leaves the backlog bug open. No cost, no change.

### Answer

## Q64: Run a retro on ENG-051's 7 re-specs?
kind: handoff
blocks: ENG-051 (Auto-upgrade state in manager pass)
options: A) Done | B) Not now
recommendation: B: nothing waits on it, run it when you next sit at the terminal
thread: 1571982066239799326

ENG-051 (auto-upgrade state in manager pass) took 7 re-specs and 8 spec-gates before it built, over the cap-recommendation threshold. A retro would find why spec-gate kept finding new text gaps one at a time.
Run `/code-factory:manage retro` in a terminal in the code repo (an interactive session). Nothing else waits on it; drive passes keep running without it.

### Answer

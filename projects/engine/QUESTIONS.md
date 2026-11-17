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

next: Q82

## Q77: Pull main (15 commits behind) so the plugin loads the merged changes?
kind: handoff
blocks: none
options: A) Done | B) Not now
recommendation: A: fast-forward pull, nothing else changes
thread: 1572117746752163880

PRs #116 to #121 merged and changed agents/, commands/, pipelines/, scripts/ and tests/. Your main checkout is 15 commits behind origin/main, so sessions still use the old prompts and next.sh.
- Run in a terminal in /home/choin/git/code-factory: git pull --ff-only
- Your request to automate this is filed in BACKLOG.md (untagged) for triage; until it ships this stays manual.

### Answer

## Q78: Ticket upgrade-check warning for missing script permissions?
kind: decision
blocks: none
options: A) Standalone bug: fix as a defect | B) Standalone chore: small ticket, not a defect | C) Debug first: cause unknown | D) Milestone: plan as larger work | E) Docs only: write it down, no code | F) Drop: remove from backlog
recommendation: B: Medium priority; unattended passes stall on a prompt, fix is small
research: reports/backlog-triage-research-5.md
thread: 1572118147182501999

You decide whether this is worth a ticket now; nothing else waits on it.
- Owners who ran the permission setup before this week never got the new allow rules for the factory's own scripts (next-pick, knowledge fold, discovery, bot start). Their unattended drive passes stop on a permission prompt until they rerun the setup.
- The upgrade command already warns about the merge and checks-evidence rules (fixed recently); it does not warn about these others.
- Fix: extend the same upgrade check to name the missing rules and print the one command that adds them. Small, one file plus a test.

### Answer

## Q79: Fix ticket rules that let a high-risk bug stay prose-only?
kind: decision
blocks: none
options: A) Standalone bug: fix as a defect | B) Standalone chore: small ticket, not a defect | C) Debug first: cause unknown | D) Milestone: plan as larger work | E) Docs only: write it down, no code | F) Drop: remove from backlog
recommendation: B: Low priority; one-sentence prompt fix, costs only an occasional extra ticket round
research: reports/backlog-triage-research-5.md
thread: 1572118149401411667

You decide whether this inconsistency is worth a ticket; nothing else waits on it.
- Ticket-writing rules let a bug fix be described only in prose (no test) with no exception for high-risk tickets. The spec check then rejects such a ticket for lacking tests on risky code, so the ticket agent loops once before it passes.
- Fix: one sentence in the ticket-writing rules pointing prose-only bugs at the high-risk test rule. Prompt text only, four short edits.
- Cost of leaving it: an occasional wasted ticket round on high-risk bugs.

### Answer

## Q80: Make report numbering reject agent names it cannot count?
kind: decision
blocks: none
options: A) Standalone bug: fix as a defect | B) Standalone chore: small ticket, not a defect | C) Debug first: cause unknown | D) Milestone: plan as larger work | E) Docs only: write it down, no code | F) Drop: remove from backlog
recommendation: B: Low priority; latent, a few lines and one test
research: reports/backlog-triage-research-5.md
thread: 1572118152513327104

You decide whether this edge case is worth a ticket; nothing else waits on it.
- The report-numbering helper accepts an agent name with uppercase letters or digits, but its counter never counts such files, so repeated calls return the same report number and a later report could overwrite an earlier one.
- Agents today pass lowercase names, so it has not bitten. The helper only rejects empty names and names containing a slash.
- Fix: reject names that do not match the lowercase form the counter counts. A few lines plus one test. (The second note in the old entry, a shared counter skipping numbers, is now by design and needs nothing.)

### Answer

## Q81: Automate the pull of main into your plugin checkout after merges?
kind: decision
blocks: none
options: A) Standalone bug: fix as a defect | B) Standalone chore: small ticket, not a defect | C) Debug first: cause unknown | D) Milestone: plan as larger work | E) Docs only: write it down, no code | F) Drop: remove from backlog
recommendation: B: Medium priority; removes a recurring handoff, guard it to clean fast-forward only
research: reports/backlog-triage-research-5.md
thread: 1572118154929242144

You asked for this (it recurs, e.g. the open "Pull main" item), and only you can accept the risk of the factory touching your own checkout.
- Today each merge that changes the plugin files files a handoff asking you to run git pull --ff-only in your main checkout.
- Proposal: do the pull automatically, only when that checkout is clean, on main, and a fast-forward; never touch a dirty tree or another branch. Merges that change the Discord bot still need a manual restart handoff.
- Risk: the plugin loads from that checkout, so a bad pull changes the live prompts mid-session. This is high-risk code, so it gets the stricter review and test bar.

### Answer

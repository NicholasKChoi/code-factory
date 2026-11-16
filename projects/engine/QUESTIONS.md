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

next: Q48

## Q40: Triage 1/7: a reworked stacked PR never gets its update pushed. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: stacked PRs stay stuck
recommendation: A: behavior is visibly wrong and the cause is plain; standard priority
research: reports/triage-board-research-1.md
thread: 1571725143078866967
answered: 2026-11-16T03:42Z discord

You decide how this backlog finding is tracked; the fix waits on your pick.
- When a stacked PR's lower PR is still in review, fixes to the upper PR never form a batch, so they never reach GitHub. Found while working on a ticket. Recommendation: standalone bug, standard.

### Answer
A) Standalone bug, Priority standard: a fix ticket, about 1 PR

## Q41: Triage 2/7: merged PRs stay in the checkpoint file. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug: a fix ticket, but nothing breaks visibly | B) Standalone chore, Priority low: clean-up, about 1 small PR | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: the stale entry stays | F) Drop: the file keeps growing
recommendation: B: no visible behavior changes, the run step just never removes the entry; low priority
research: reports/triage-board-research-1.md
thread: 1571725146492764161
answered: 2026-11-16T03:50Z discord

You decide how this backlog finding is tracked; nothing else waits on it.
- After a PR merges, its entry stays in the checkpoint file because the run step only says "update the checkpoint". Stale entries are harmless today but pile up. Recommendation: standalone chore, low.

### Answer
B) Standalone chore, Priority low: clean-up, about 1 small PR

## Q42: Triage 3/7: a finished task whose PR is unchanged never goes back to in-review. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: the task stays stuck
recommendation: A: the task state is visibly wrong and the skip rule that causes it is known; standard
research: reports/triage-board-research-1.md
thread: 1571725150708170923
answered: 2026-11-16T03:50Z discord

You decide how this backlog finding is tracked; the fix waits on your pick.
- A tested task whose branch tip equals the PR's last recorded commit stays "tested" and never returns to "in review", so it looks unfinished on the graph. Recommendation: standalone bug, standard.

### Answer
A) Standalone bug, Priority standard: a fix ticket, about 1 PR

## Q43: Triage 4/7: updated PRs can keep an old description and risk rating, so auto-merge may misjudge. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority high: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: auto-merge may read a stale risk
recommendation: A: wrong visible behavior, plain cause, and it touches auto-merge safety; high priority
research: reports/triage-board-research-1.md
thread: 1571725153589657620
answered: 2026-11-16T03:50Z discord

You decide how this backlog finding is tracked; the fix waits on your pick.
- When one PR in an update push is rejected as non-fast-forward, the PRs pushed before it keep their old description and merge-risk rating. Auto-merge could then read a stale risk. Recommendation: standalone bug, high.

### Answer
A) Standalone bug, Priority high: a fix ticket, about 1 PR

## Q44: Triage 5/7: editing a PR description fails here with a GitHub Projects error. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority standard: switch to the working API call, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: write the workaround down, tool still fails | F) Drop: descriptions stay unedited
recommendation: A: it fails visibly (seen on two PRs) and the cause is plain, a known gh deprecation; standard
research: reports/triage-board-research-1.md
thread: 1571725155766378597
answered: 2026-11-16T03:50Z discord

You decide how this backlog finding is tracked; PR description updates wait on it.
- The gh edit command errors with a Projects (classic) deprecation message. The agents should call the GitHub API PATCH on the PR instead. Seen on two PRs. Recommendation: standalone bug, standard.

### Answer
A) Standalone bug, Priority standard: switch to the working API call, about 1 PR

## Q45: Triage 6/7: reworking a task after its branch moved on GitHub fails or gets rejected. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: rework pushes keep failing
recommendation: A: the failure is visible and the cause is plain, a sync that only runs before rework commits; standard
research: reports/triage-board-research-1.md
thread: 1571725158891126786
answered: 2026-11-16T03:51Z discord

You decide how this backlog finding is tracked; the fix waits on your pick.
- The checkout script syncs a task branch to a moved GitHub branch only if it moved before the rework commits landed. Otherwise the script stops with an error or the push is rejected. Recommendation: standalone bug, standard.

### Answer
Re introduce this question with an example

## Q46: Triage 7/7: a superseded ticket leaves the shipping PR unable to close its issue. How do we handle it?
kind: decision
blocks: backlog
options: A) Standalone bug, Priority low: a fix ticket, about 1 small PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the rule, issue stays open | F) Drop: close such issues by hand
recommendation: A: the issue visibly never closes and the cause is plain; low since closing by hand works
research: reports/triage-board-research-1.md
thread: 1571725161743524004
answered: 2026-11-16T03:51Z discord

You decide how this backlog finding is tracked; nothing else waits on it.
- When a discarded or superseded ticket names the same issue and depends on the shipping ticket, the shipping PR gets only "Refs #n", so GitHub never closes the issue. Seen once, in a tech-lead report. Recommendation: standalone bug, low.

### Answer
A) Standalone bug, Priority low: a fix ticket, about 1 small PR

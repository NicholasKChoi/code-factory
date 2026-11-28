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

next: Q173

## Q171: Auto-merge: should the plugin keep its own list of checks that must pass? Yes: one bug-fix PR
kind: decision
blocks: backlog
options: A) Own list per repo: filled from the last merged PR; a missing check waits | B) Use GitHub required checks: unavailable on your private repos | C) Guess from main's checks each time: no setting; deploy jobs can stall it | D) Drop: keep today's gate; this was caught by hand once
recommendation: A: the only one that works on your private repos and catches a CI run that never started
research: reports/triage-research-6.md
priority: standard
thread: 1576374088421740765

You decide whether the plugin owns this check (your Q170 reply); the fix for issue #236 waits on it.
- It is not GitHub's required-checks setting. GitHub refuses that on schools and code-factory (private, Free plan: "Upgrade to GitHub Pro"), and your repos merge with the admin bypass anyway. The gap is the plugin's own wait, which passes once every check that showed up has passed: https://github.com/NicholasKChoi/code-factory/blob/0793c9f07b3ed89747bb7819f3acb08c6c21e63b/scripts/ci-wait.sh#L12
- On schools PR #40 only Vercel showed up; the ci run never started, and the PR would have merged untested.
- A: each repo's settings get a list of checks that must pass (schools: ci and Vercel; code-factory: check), filled in automatically by the settings upgrade. A missing one counts as still running, so the PR waits and is retried next pass. A wrong name stalls merges, which is safe and shows in the log. On A it is filed as a medium bug fix, one PR, no design pass.
- B would also miss a check that never started (an open GitHub CLI bug), so it needs A's code anyway.

### Answer

## Q172: Rebase PR #244 (ENG-167) by hand: conflicts with main in init.md, upgrade.md, allow.sh
kind: handoff
blocks: ENG-167 (Rebased PR restarts babysitting)
options: A) Done | B) Not now
recommendation: A: after the rebase the PR's CI runs and it auto-merges
priority: standard
thread: 1576384085906169937

PR #244 (ENG-167, restart babysitting after a rebase) conflicts with main since ENG-154 merged: commands/init.md, commands/upgrade.md, scripts/allow.sh. Its CI never started because of the conflict, so it cannot auto-merge.
- Run: rebase branch eng-167-rebased-pr-restarts-babysitting onto origin/main in a terminal in the code repo, resolve those three files (keep both run-pass.py and babysit-start.sh allow rules and list entries), and push with lease.
- Waits on it: ENG-167 only. Everything else proceeds.

### Answer

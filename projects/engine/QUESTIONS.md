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

next: Q160

## Q154: Delete the one leftover cost-report nit from the last ticket? Yes: it is removed from the backlog
kind: confirmation
blocks: backlog
options: A) Drop it: nothing changes today, you lose a note about a rare cosmetic issue | B) Keep it in the backlog: it stays listed and may be triaged again later
recommendation: A: no wrong behavior now, only a cosmetic risk if agent names collide
research: reports/ENG-156-research-6.md
priority: low
thread: 1575308364513157190

Only you can say whether a cosmetic nit is worth keeping; nothing waits on this.
- The cost report would print a second "manager" row if another agent were named "manager". Nothing prints wrongly today. Nit; recommend drop.

### Answer

## Q155: Which sign-in and telemetry hosts may sandboxed commands reach for drive passes?
kind: decision
blocks: ENG-157 (Drive pass sandbox network allowlist)
options: A) Sign-in refresh host only: platform.claude.com; telemetry dropped, nothing fails | B) Also Anthropic's 2 Datadog telemetry hosts: Anthropic gets pass telemetry, wider egress | C) Also claude.ai and connector proxy: 8 hosts, neither needed by a pass
recommendation: A: a pass with telemetry blocked still succeeded, and it keeps a shared log service closed
research: reports/ENG-157-research-5.md
thread: 1575309094636490803

You set how far sandboxed commands may reach out (a risk call); the drive-from-a-sandbox fix waits on it. You chose sign-in, GitHub and telemetry hosts; the issue named no hostnames, so these are from Claude Code's docs.
- Sign-in: login refresh goes to platform.claude.com (docs and the installed CLI agree). Without it a drive that outlives its login token fails.
- Telemetry: http-intake.logs.us5.datadoghq.com and browser-intake-us5-datadoghq.com, both marked optional. Test run with only the model API open: answered ok, the telemetry call was refused, no error.
- The list applies to every sandboxed command in the repo, not just passes. The Datadog hosts take logs for any Datadog account, so they open a way to send data out. GitHub (already chosen) does too.

### Answer

## Q156: How should the question-bot --only ticket be typed so it can pass review?
kind: decision
blocks: ENG-149 (Question bot serves one named board with --only)
options: A) Set Type to Feature by hand: accept the ticket-lint error | B) Move it into a milestone: heavier, but the normal path | C) Relax review's Chore rule in the plugin: a separate fix first
recommendation: A: smallest change, no code moves
research: reports/ENG-149-review-8.md
thread: 1575322885113782312

Only you can settle this: the ticket is typed Chore, but it adds owner-visible behavior (a new start option and a refusal message). Review will keep bouncing it until the type is settled.
- Retyping changes no scope and no code.

### Answer

## Q157: Keep the run-pass lock follow-up from ENG-152 as a bug?
kind: confirmation
blocks: backlog
options: A) Keep as standalone bug: a ticket fixes it before ENG-154 | B) Drop: leave the behavior as is
recommendation: A: it releases a lock it should not, and ENG-154 depends on it
priority: low
thread: 1575346684303638599

Only you can pick what to keep; nothing waits on this.
- scripts/run-pass.py take_lock: run by hand inside a Claude session it takes that session's id as lock owner, then releases the session's own manager lock when it exits. Wrong behavior now; fix before ENG-154 wires the driver in. Defect: recommend keep, tag as a standalone bug.

### Answer

## Q158: Keep the flaky test_parallel_cap follow-up from ENG-153 as a chore?
kind: confirmation
blocks: backlog
options: A) Keep as standalone chore: make the test deterministic | B) Drop: accept the rare flake
recommendation: A: a flake can fail an unrelated ticket's suite
priority: low
thread: 1575346688263069716

Only you can pick what to keep; nothing waits on this.
- tests/acceptance/test_run_pass.py test_parallel_cap: its timing-based span count failed once under full-suite load (3 vs at most 2) and passed on rerun. A flaky test can block a later ticket's suite. Defect: recommend keep, tag as a standalone chore.

### Answer

## Q159: Why does PR #211 (ENG-151) show no CI checks, blocking #212 and ENG-153?
kind: handoff
blocks: ENG-151 (verdict.py parses a report's verdict block and sections), ENG-152 (run-pass.py fast path: prescan, launch layer, spec, impleme…), ENG-153 (run-pass.py Batch gate for new non-stacked batches)
options: A) Done: I pushed or re-triggered CI | B) Not now
recommendation: A: in a terminal, run gh pr checks 211, or push an empty commit to eng-151-verdict-py to start CI
thread: 1575346883319173150

Auto-merge of #211 declined: GitHub reports no checks on its branch and merge state UNKNOWN. #212 and ENG-153 stack on it. Everything else waits; nothing proceeds without it.

### Answer

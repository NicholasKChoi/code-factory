# code-factory

A Claude Code plugin that takes a project from milestone to stacked draft PRs with little human
involvement. You set the purpose, invariants, and exit criteria, and answer questions from your
phone; agents do the rest. PRs merge only when you merge them, or under `autoMerge` rules you set.

Work moves through **pipelines**: each kind of work has a fixed path from the backlog to a PR, with
its stages, agents, and the few points where only you can decide written down in advance. Because
the path is fixed, a headless run can carry work from stage to stage on its own and stop only where
a pipeline says you are needed. Even then it asks on Discord and keeps going on everything else.
Agents grade their own confidence, and confident work goes ahead without asking.

- **milestone**: new behavior. You confirm the exit criteria; designer fixes the module seams and
  contracts, and planner breaks the milestone into tickets.
- **debug**: a bug whose cause is unknown. debugger tests hypotheses one pass at a time, asking you
  for a repro step only when it cannot get the evidence itself, and hands the confirmed cause on as
  a fix ticket.
- **standalone**: a bug with a plain cause, or a chore that changes nothing you see. It goes
  straight to a ticket.
- **docs**: a doc that is missing or no longer matches the code. The docs agent writes it in place
  of the implementer.

discovery feeds all of them on a schedule, finding stale docs, failing CI, open issues, and product
ideas nobody filed.

```mermaid
flowchart LR
  DI[discovery] --> BL[(backlog)]
  YOU([you]) --> BL
  BL -- milestone --> DE[designer] --> PL[planner] --> GATES
  BL -- debug --> DB[debugger] --> GATES
  BL -- "standalone, docs" --> GATES
  GATES["<b>in order</b><br/>1. ticket<br/>2. spec-gate<br/>3. implementer / docs<br/>4. review<br/>5. acceptance-test<br/>6. suite, per batch<br/>7. tech-lead, per batch"]
  GATES --> PR[(draft PRs)] --> BS[babysitter]
  PR -.-> RE["retro<br/><i>with you, at a terminal</i>"] -.-> BL

  classDef human fill:#fde2c8,stroke:#c2410c,stroke-width:2px,color:#111
  class YOU,RE human
```

Orange is where you come in. The retro is the one step that waits for you at a terminal: it mines
every ticket since the last retro with its rework and review comments, then you decide which
fixes to the factory, repo rules, or docs to apply. Questions along the way (triage, criteria, design, review stops) reach you on Discord.

Steps 1 to 7 each pass or send work back: spec-gate returns an unclear ticket to step 1, review and
acceptance-test return defects to step 3. Steps 6 and 7 run once per batch of tickets. suite runs
the repo's full CI-parity unit suite on the top of the stack, so a change that breaks a test in a
package its author never ran is caught before tech-lead opens the PRs. Elided: research drafts each
question you answer, a rebase script keeps PR stacks and lone PRs, standalone or milestone, current with their base (the rebase agent steps in on a stack conflict, and on a lone PR's conflict with its base when mechanical, merging the base in when the branch already holds a merge), and simplify trims each batch's high-risk tickets before suite.

All factory state (the backlog, tickets, task graph, questions, and run logs) lives on an orphan
`code-factory-state` branch of your repo, cloned on its own at `.claude/code-factory`. State commits
never touch code branches or PR diffs, and the state travels with the repo. The
[detailed flow](docs/guide.md#flow) shows every step and who runs it: headless, on Discord, or at a
terminal.

## Install

Requires Claude Code, git 2.42+, and `gh` authenticated to a GitHub repo.

```
/plugin marketplace add NicholasKChoi/code-factory
/plugin install code-factory@code-factory
```

## Quick start

```
/code-factory:init                 # once per repo: state dir, REPO.md, first discovery
/code-factory:manage payments      # new slug: interview, then milestone 1
/code-factory:manage payments drive
/code-factory:managers             # which managers run now, on any repo
/code-factory:file payments bug login 500s   # file a tagged backlog item from this session
/code-factory:drive payments       # ask for a drive; the question bot starts it
```

Set `questionBoard: true` to answer from Discord, and `driveOnAnswer: true` to keep work moving
without a terminal ([setup](docs/guide.md#answering-questions-from-discord)). From your phone,
`/bug`, `/chore`, `/docs`, and `/feature` file work, `/drive` starts a drive, and `/status` shows where a project
stands. After a plugin update, with `REPO.md` `upgrade.auto: true`, the next `/code-factory:manage`
pass on an existing project (any mode but `status`) upgrades the state itself; run
`/code-factory:upgrade` when it asks you to (a migration it cannot run unattended), and while
`upgrade.auto` is false or not yet in `REPO.md`.

More: [guide](docs/guide.md)

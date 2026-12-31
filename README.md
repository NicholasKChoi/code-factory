# code-factory

A Claude Code plugin that takes a project from milestone to stacked draft PRs with little human
involvement. You set the purpose, invariants, and exit criteria; agents do the rest.

Work moves through **pipelines**: each kind of work has a fixed path from the backlog to a PR, with
its stages, agents, and the few points where only you can decide written down in advance. When a
pipeline needs you, it asks you and keeps going on everything else. Agents grade their own
confidence, and confident work goes ahead without asking.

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

The retro mines every ticket since the last retro with its rework and review comments, then you
decide which fixes to the factory, repo rules, or docs to apply.

All four pipelines end in the same series of gates, which turn tickets into draft PRs. A gate is a
check that either passes work on or sends it back to be fixed. spec-gate checks that a ticket is
clear enough to build, and returns an unclear one to the ticket agent. review and acceptance-test
check the finished work, and return defects to the implementer or docs agent. suite and tech-lead
run once per batch of tickets: suite runs the full unit tests, and tech-lead decides whether you
need to review the batch before its draft PRs open.

All factory state (the backlog, tickets, task graph, questions, and run logs) lives on an orphan
`code-factory-state` branch of your repo, cloned on its own at `.claude/code-factory`. State commits
never touch code branches or PR diffs, and the state travels with the repo. The [detailed
flow](docs/guide.md#flow) shows every step and who runs it: headless, on Discord, or at a terminal.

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
/code-factory:plan payments #42    # a checked ticket from an issue or a description, with no manager
/code-factory:pass payments        # one low-cost pass with no manager: records merges, builds ready tasks
/code-factory:design payments      # set the next milestone's goals and design with you, with no manager
/code-factory:managers             # which managers run now, on any repo
/code-factory:file payments bug login 500s   # file a tagged backlog item from this session
/code-factory:drive payments       # ask for a drive; the question bot starts it
```

Set `questionBoard: true` to answer from Discord, and `driveOnAnswer: true` to keep work moving
without a terminal ([setup](docs/guide.md#answering-questions-from-discord)). From your phone,
`/bug`, `/chore`, `/docs`, and `/feature` file work, `/drive` starts a drive, and `/status` shows
where a project stands.

More: [guide](docs/guide.md)

# code-factory

A Claude Code plugin that takes a project from milestone to stacked draft PRs with little human
involvement. You set the purpose, invariants, and exit criteria, and answer questions from your
phone; agents do the rest. PRs merge only when you merge them, or under `autoMerge` rules you set.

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
rework and review comments, then you decide which fixes to the factory, repo rules, or docs to
apply. Questions along the way (triage, criteria, design, review stops) reach you on Discord.

Steps 1 to 7 each pass or send work back: spec-gate returns an unclear ticket to step 1, review and
acceptance-test return defects to step 3. Steps 6 and 7 run once per batch of tickets. suite runs the repo's full CI-parity unit suite
on the top of the stack, so a change that breaks a test in a package its author never ran is caught before
tech-lead
opens the PRs. Elided: research drafts each question you answer, rebase keeps PR stacks current, and
simplify trims each batch before suite. [docs/guide.md](docs/guide.md) has the full flow.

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
```

Set `questionBoard: true` to answer from Discord, and `driveOnAnswer: true` to keep work moving
without a terminal ([setup](docs/guide.md#answering-questions-from-discord)). After a plugin update,
run `/code-factory:upgrade`.

More: [guide](docs/guide.md) · [changelog](CHANGELOG.md)

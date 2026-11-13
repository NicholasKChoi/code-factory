# code-factory

A Claude Code plugin that takes a project from milestone to stacked draft PRs with little human
involvement. You set the purpose, invariants, and exit criteria, and answer questions from your
phone; agents do the rest. PRs merge only when you merge them, or under `autoMerge` rules you set.

```mermaid
flowchart LR
  DI[discovery] --> BL[(backlog)]
  YOU([you]) --> BL
  BL --> DE[designer] --> PL[planner] --> TK[ticket]
  BL --> DB[debugger] --> TK
  BL --> TK
  TK --> SG[spec-gate] --> IM["implementer / docs"] --> RV[review] --> AT[acceptance-test]
  AT --> SU[suite] --> TL[tech-lead] --> PR[(draft PRs)] --> BS[babysitter]
  PR -.-> RE[retro] -.-> BL
```

Elided: research drafts each question you answer, rebase keeps PR stacks current, simplify trims
each batch, and any gate can send work back a step. [docs/guide.md](docs/guide.md) has the full flow.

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

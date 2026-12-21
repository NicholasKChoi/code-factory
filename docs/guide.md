# code-factory guide

The full reference: install options, how each pipeline runs, Discord setup, and development. The
[README](../README.md) has the short version.

A Claude Code plugin that takes a project from milestone to stacked draft PRs with little human
involvement. You write the purpose, invariants, and milestone exit criteria. The factory breaks the
milestone into tickets, checks each spec before code is written, implements, reviews, tests, opens
draft PRs, keeps CI green, and runs retros that turn past rework into better rules.

Humans stay in charge of design decisions, PR review, and merging. The factory never merges or marks a
PR ready unless the repo opts in with `REPO.md` `autoMerge`, which merges PRs at or below a set merge
risk once every gate and check has passed.

## Install

Requires Claude Code with plugin support, git 2.42 or newer, and `gh` authenticated to your GitHub host.

**GitHub only.** The code repo must be hosted on github.com or GitHub Enterprise Server. PRs, review
comments, and stacking all go through `gh`, and the CI babysitter reads GitHub Actions runs
(`gh run view`, `gh run rerun`). GitLab, Bitbucket, and other CI systems are not supported.

Stacked PRs are draft PRs based on each other; each PR body carries the stack list.

### Marketplace install

The repo is its own marketplace. In Claude Code:

```
/plugin marketplace add NicholasKChoi/code-factory
/plugin install code-factory@code-factory
```

### Local clone

Use this where managed settings block third-party marketplaces (`strictKnownMarketplaces`).

```bash
git clone https://github.com/NicholasKChoi/code-factory.git ~/code-factory
claude --plugin-dir ~/code-factory
```

`--plugin-dir` loads the plugin for that session only, so pass it each time you start Claude Code, or
add a shell alias: `alias claude='claude --plugin-dir ~/code-factory'`. To pin a version, check out a
tag (`git -C ~/code-factory checkout v0.1.0`). To update, run `git -C ~/code-factory pull` and restart
Claude Code.

## Quick start

```
/code-factory:init                 # once per repo: state dir + REPO.md from your build/CI/style files
/code-factory:manage payments     # new slug: interview, scaffold, then start milestone 1
/code-factory:manage payments drive
/code-factory:managers             # which managers run now, on any repo
/code-factory:file payments bug login 500s   # file a tagged backlog item from this session
/code-factory:drive payments       # ask for a drive; the question bot starts it
```

After a plugin update, with `REPO.md` `upgrade.auto: true` (the template default; migration 007
adds it to older state), the next manager pass on an existing project (any mode but `status`)
applies the pending `migrations/` (state layout, new `REPO.md` fields) under its lock, commits the
state, and goes on. Run `/code-factory:upgrade` by hand while `upgrade.auto` is false or missing,
when a migration cannot run unattended (it asks you, or needs a normal shell), or when another
project's manager on the same repo holds its lock; the manager stops and asks for it (a handoff item
in a drive) when a required one is left pending.

## How it works

### Flow

Every piece of work follows one path: it lands in `BACKLOG.md`, triage routes it to a pipeline, the
pipeline makes tickets, each ticket clears the gates, and the batch becomes stacked draft PRs. The
diamonds are the points where that path branches. Boxes in orange need you at a terminal; blue ones
reach you on Discord; the rest run headless.

```mermaid
flowchart TD
  INIT["/code-factory:init"] --> BL
  SLASH["/bug /chore /docs /feature"] --> BL
  DISC["discover<br/>docs, standalone, milestone"] --> BL
  BL[(BACKLOG.md)] --> TRI{"① triage<br/>is the route clear?"}
  TRI -- yes --> TAG{"② which pipeline?"}
  TRI -- no --> BOARD["board question"]
  BOARD -- answer --> TAG
  TAG -- "standalone, docs" --> SA["ticket"]
  TAG -- debug --> DBG["debug<br/>find the cause"]
  TAG -- milestone --> MS["milestone<br/>criteria, design, plan, tickets"]
  NEW["manage NEW-SLUG"] --> MS
  DBG -- "cause confirmed" --> SA
  SA --> GATES{"③ task gates<br/>spec-gate, implementer or docs,<br/>review, acceptance-test"}
  MS --> GATES
  GATES -- "fail: back a step" --> GATES
  GATES -- pass --> BATCH{"④ batch gate<br/>simplify, suite, tech-lead"}
  BATCH -- "needs a human" --> STOP["board item<br/>you review first"]
  BATCH -- "no blockers" --> PR["stacked draft PRs<br/>CI babysit, auto-merge"]
  PR -- "milestone closed" --> HAND["handoff item"]
  HAND --> RETRO["retro<br/>mine, discuss, apply"]
  HAND --> UP["/code-factory:upgrade"]
  RETRO -- "repo and docs fixes" --> BL

  classDef terminal fill:#fde2c8,stroke:#c2410c,color:#111
  classDef discord fill:#dbe7ff,stroke:#1d4ed8,color:#111
  class INIT,NEW,UP,RETRO terminal
  class SLASH,BOARD,STOP,HAND discord
```

The main paths:

- **Standalone or docs**: backlog → triage → ticket → task gates → batch gate → PR.
- **Debug**: backlog → triage → debug passes until the cause is confirmed → then the standalone path.
- **Milestone**: backlog, or `manage NEW-SLUG` for a new project → criteria, design, plan (your
  decisions in these stages come to you as board questions) → several tickets → task gates → batch gate → PRs → retro once the milestone closes.

The branching points:

| | Decides | Branches |
|-|---------|----------|
| ① triage | whether the item's route is clear | clear (`discovery.autoFile` or `triage.auto`, and confident) → tagged; otherwise → a board question, and your answer tags it |
| ② pipeline | which pipeline the tag names | standalone or docs, debug, or milestone |
| ③ task gates | whether one ticket is done | each gate passes to the next or sends the ticket back a step: spec-gate to the ticket agent, review and acceptance-test to the implementer, up to a rework cap |
| ④ batch gate | whether a batch needs a human before merge | no blockers → draft PRs; a blocker → a board item |

A drive moves work along this path, one stage per pass. `drive-loop.sh` runs the passes: fresh
`claude -p` sessions, or, for a `run` pick under `passDriver: script`, the pass driver
`scripts/run-pass.py` (Answering questions from Discord). Before each pass, `next` picks the stage.

```mermaid
flowchart LR
  CRON["bot: at boot"] --> LOOP["drive-loop.sh"]
  SLASH["/drive"] --> LOOP
  BOARD["board answer"] --> LOOP
  LOOP -- "at loop start, when due" --> DISC["discover"]
  LOOP --> NEXT{"⑤ next<br/>which stage?"}
  NEXT -- run --> STAGE["the next stage<br/>of any pipeline"]
  STAGE --> NEXT
  NEXT -- "wait: only your answers<br/>can move it" --> IDLE["loop ends"]
  NEXT -- "terminal stage, required upgrade<br/>not run unattended, escalation" --> HAND["handoff item"]

  classDef discord fill:#dbe7ff,stroke:#1d4ed8,color:#111
  class SLASH,BOARD,HAND discord
```

| Runs headless (drive) | Asks you on Discord | Needs a terminal |
|-----------------------|---------------------|------------------|
| discover, triage when confident, tickets, every gate, PRs, CI babysit, auto-merge, debug passes, milestone design and planning, state migrations that run unattended | triage, milestone criteria and design decisions, spec questions, debug repro steps, human-review stops, handoffs | init, a new project's interview, retro, upgrade when a migration cannot run unattended or `upgrade.auto` is false (and its one normal-shell step in a sandbox) |

#### Files behind the boxes

Paths are from the plugin root. A command or pipeline file is followed by the agents it launches
(`agents/<name>.md`) and the scripts it calls.

| Box | Runs from | Scripts it calls |
|-----|-----------|------------------|
| `INIT` | `commands/init.md`, then the `docs` and `standalone` scanners (`pipelines/discovery.md`) | `init-state.sh`, `locate.sh`, `state-version.sh`, `allow.sh` |
| `NEW` | `commands/manage.md` (New project), then `pipelines/milestone.md`; `commands/new-project.md` is a deprecated alias for it | `locate.sh`, `lock.sh` |
| `UP` | `commands/upgrade.md`, running each `migrations/NNN-*` file | `state-version.sh`, `upgrade-plan.sh`, `lock.sh`, `allow.sh`; `migrations/001-state-clone.sh` runs `migrate-state.sh` |
| `RETRO` | `pipelines/retro.md`, `agents/retro.md` | `retro-gather.sh` (runs `pr-comments.sh` and `drive-cost.py`), `drive-cost.py` |
| `SLASH` | `bot/slash.py` | `control.py` (`file`, `drive`, `status`); `/code-factory:file` and `/code-factory:drive` (`commands/file.md`, `commands/drive.md`) call it from a session |
| `BOARD`, `CRON`, `HAND` | the bot, `bot/run.py` (modules below); a handoff is a board item the manager files (`commands/manage.md`, Mode `drive`, Handoffs) | `question-bot.sh` starts the bot |
| `LOOP` | `drive-loop.sh`, which starts each `claude -p` pass of `commands/manage.md`, or, for a `run` pick under `passDriver: script` outside `--lean`, runs `run-pass.py` (the pass driver) with no manager session | `lock.sh`, `next.sh`, `pass-context.sh`, `discovery.sh` (`due`, at loop start), `run-pass.py`, which calls `graph.sh`, `next.sh`, `lock.sh`, `checkout.sh`, `verdict.py`, `ticket-lint.py`, `code-repo.sh`, `batch-risk.sh`, `ci-wait.sh`, `stale-body.sh`, and `push.sh` (the state branch); the manager routes and retires its handoff with `driver-handoff.py` |
| `NEXT` | `commands/manage.md` (Mode `next`) | `next.sh`, which runs `discovery.sh due` outside a drive-loop session; `retro-gather.sh trigger`, which decides the two `retro` picks; and, when the pass files its handoffs, `retro-gather.sh handoff` for each `handoff` item, which keeps or deletes the retro handoff and never deletes an answered one |
| `DISC` | `pipelines/discovery.md`, `agents/discovery.md` | `discovery.sh` (`due`, `base`, `record`, `uncovered`) |
| `TRI` | `commands/manage.md` (Backlog intake, Triage) | none |
| `SA` | `pipelines/standalone.md` and `pipelines/docs.md`: `agents/ticket.md` writes the ticket; the manager then runs `ticket-deps.py`, which adds to its `Depends on` every row not `integrated`, `superseded`, or `discarded` (ticket Scope, or the open PR's files) that shares a file with it, except `REPO.md` `hubFiles`, whose conflicts are left to the rebase agent; the row's `dependsOn` is that field | `ticket-lint.py`, `ticket-deps.py`, `checkout.sh`, `gh pr view` (read-only) |
| `DBG` | `pipelines/debug.md`, `agents/debugger.md` | `checkout.sh`, `push.sh`, `link.py` |
| `MS` | `pipelines/milestone.md`: `agents/designer.md`, `agents/planner.md`, `agents/ticket.md` | `ticket-lint.py`, `checkout.sh` |
| `GATES` | `agents/spec-gate.md`, `agents/implementer.md` (`agents/docs.md` for a Docs ticket), `agents/review.md`, `agents/acceptance-test.md` | `checkout.sh`, `ticket-lint.py` and `code-repo.sh` (spec-gate), `tree-record.sh` (implementer and acceptance-test: prints the work tree's uncommitted status and a content hash, taken before and after a mutation check so the two compare), `mutation-items.sh` (implementer and review: prints an `at <sha> <hash>` line (the hash covers the final state of the test files that differ from the base, so a record is stale when it differs), then one `file:line kind text` line per test, table row, or assertion a work tree adds or changes against a base, and `mutation-items.sh check` compares the implementer's mutation record with that list and hash, printing a line per missing or empty row or stale hash), `verdict.py` (each gate agent's check of its report's verdict block before it returns), `run.sh` and `serve.sh` (below) |
| `BATCH` | the `/simplify` skill, `agents/suite.md`, `agents/tech-lead.md` (`commands/manage.md`, Batch gate) | `batch.py`, `batch-risk.sh`, `simplify-proof.sh`, `checkout.sh`, `graph.sh`, `verdict.py` (suite's and tech-lead's verdict block check) |
| `PR` | `agents/tech-lead.md` opens the PRs; `agents/babysitter.md`, `commands/manage.md` (Rebases, for a stack, a PR of any milestone that fell behind the base, an Auto-merge, and a merge made outside the manager that reconcile discovers; Auto-merge), and `agents/rebase.md` (when `rebase.sh` stops on a stack conflict or base mismatch, for a base-behind conflict of a PR of any milestone it resolves when mechanical, and for footer bookkeeping after a merge; a branch that holds a merge of the base is kept current by merging the base in with a plain push, never by `rebase.sh`; a base-behind conflict it aborts goes to an implementer, or for a docs ticket the docs agent, `(rebase)` rework that merges the base into the branch; the base re-point is a `pr.sh base` call) keep them green, rebased, and merged | `pr.sh` (opens draft PRs and refuses a standalone PR stacked on another task's branch, writes bodies, repairs the stack footer below the marker with `footer`, and re-points a PR's base with `base`), `push.sh`, `rebase.sh`, `babysit-start.sh` (decides the babysitting start after a Rebases run), `ci-wait.sh`, `checks-evidence.sh`, `required-checks.sh` (reads `autoMerge.requiredChecks` for both), `merge.sh` (which decides Auto-merge qualification with `qualify` and lists open declines with `open`, both through `automerge.py`, runs `merge-message.sh`, and with `refresh` merges the base into a checks-failed standalone PR's branch through GitHub's update-branch so it gets a new head), `stale-body.sh`, `pull-main.sh` |

Every script is `scripts/<name>` (`.sh` unless named `.py`). The manager also calls `fold-knowledge.sh`
for a state dir that still holds per-project knowledge files, and `lock.sh` runs under every manager
mode but `status`.

Two scripts serve every agent rather than one box. `run.sh <dir> "<command>"` runs a `REPO.md`
`commands.*` entry in a checkout with `commands.shellSetup` loaded, so the implementer, review, and
suite gates call it instead of chaining setup themselves. `serve.sh` starts, checks, and stops a dev
server for review's UI inspection (`agents/review.md`). The research agent, which drafts items for
every box that asks the owner, calls `decided.sh <PROJECT_DIR> <id>...`: it prints the project's
`PROJECT.md` Decisions, the `## Defaults` of the ticket's or milestone's design, and answered board
items that block those ids, and the agent picks up to 3 for the item. It also calls `link.py` (`pr`, `preview`, `code`, `state`) to build the links its drafted item carries; the debugger calls `link.py state` for its repro item, and the manager calls it for the research report at filing and for a handoff's PR and ticket.

The bot's modules, all under `bot/`:

| Module | Role |
|--------|------|
| `run.py` | the entry point `question-bot.sh` runs: serves every registered board, starts drive loops, keeps the `bot.alive` heartbeat, and sweeps each project's drive logs to post a drive's end to the owner |
| `board.py` | reads and edits a project's `QUESTIONS.md`; the manager uses it as a command too |
| `sync.py` | keeps a board and a chat transport in step: posts items, closes threads, turns replies into answers |
| `discord_transport.py` | the Discord side: one thread per board item in one channel, a channel message for a drive's end, and the router from a message to its board |
| `slash.py` | the owner-only slash commands, each a call to `scripts/control.py` |
| `intake.py` | files owner-reported work into `BACKLOG.md`, and names the per-user state paths of a drive request and the heartbeat |
| `fake.py` | a terminal stand-in for Discord, to try the bot without a server |

### Layers

| Layer | Lives in | Owns |
|-------|----------|------|
| Engine | this plugin | agents, the manager, templates, shared rules |
| Repo | state dir: `REPO.md`, `CONTEXT.md`, `INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `BACKLOG.md` | commands, review bot, style sources, CI notes, and what is true of the code whichever project touches it |
| Project | state dir: `projects/<slug>/` | one work stream: purpose, decisions, open questions, milestones, graph, tickets, retros |

The plugin holds no state. Each repo's state lives on an orphan branch (`code-factory-state`), cloned
on its own at `<repo>/.claude/code-factory` (listed in `.git/info/exclude`), so state commits never touch
code branches or PR diffs, and sandboxed sessions can commit to it. A state dir made as a worktree by
an older version is converted by `/code-factory:upgrade`; in a sandboxed session that conversion
runs once from a normal shell (the sandbox mounts the worktree's `.git` read-only, and an
`allowWrite` rule cannot override it), and the command to run is printed for you.

The state branch tracks every file under the state dir that the state dir's `.gitignore` does not
ignore. `scripts/init-state.sh` writes that `.gitignore` for a new state dir with three rules:
`worktrees/`, `scratch/`, and `scratch-*/`. The last two match a directory named `scratch`, and one
whose name starts with `scratch-`, at any depth. An existing state dir gets the two scratch rules from
a state upgrade (`migrations/017-state-scratch-ignore.sh`), which also untracks any path they now match.
An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad;
with none, a dir in its own checkout, or a temp directory when it has no checkout either, so the state
commit does not pick them up.

Task and scratch checkouts (clones) go under the state dir's `worktreeRoot` (`worktrees/` by default,
gitignored, as above). Each is a standalone clone of the code repo, so making one never writes the code repo's
`.git`. `scripts/checkout.sh` is the only way to make or remove one: an agent's task checkout holds
its branch at `<worktreeRoot>/<branch>`, and the review, suite, and tech-lead gates work in throwaway
scratch checkouts they remove after their reports. Ticket branches move between checkouts by local fetch and reach GitHub only
when tech-lead pushes them, to open their PRs or to bring an open PR up to a reworked branch (the debugger pushes its `debug/<id>` branches for their
previews). Every such push goes through `scripts/push.sh`, which bounds it with a timeout and retries once over HTTPS when the SSH transport fails or hangs. Task worktrees from older versions are converted by
a state upgrade (`/code-factory:upgrade`, or a manager pass's auto-upgrade); when the sandbox blocks
the conversion, it prints a command to run once from a normal shell.

State dir resolution: `$CODE_FACTORY_DIR`, then `stateDir` in `<repo>/.claude/code-factory.json`
(relative to the repo root), then `<repo>/.claude/code-factory`. A legacy `<repo-parent>/<repo-name>-factory`
dir is still found; `/code-factory:init` offers to move it.

### Delivery

```mermaid
flowchart LR
  M[milestone] --> D[designer] --> P[planner] --> T[ticket] --> SG{spec-gate}
  SG -- NEEDS_SPEC --> T
  SG -- READY --> I[implementer] --> RV{review} --> AT{acceptance-test}
  RV -- NEEDS_SPEC --> T
  AT -- spec-gap --> T
  RV & AT -- defect --> I
  AT --> S[simplify] --> U{suite} --> TL{tech-lead} --> PR[stacked draft PRs] --> W[CI wait] -- red --> B[babysitter]
  B -- defect --> I
  PR -. history .-> R[retro] -. proposals .-> L[lessons, checklists, engine issues]
```

- **Design before tickets.** Once a milestone's exit criteria are set, the designer fixes module seams,
  shared contracts with exact names, and extension points for later milestones. The owner approves it,
  and every ticket uses its names.
- **Spec before code.** spec-gate rejects tickets an implementer would have to guess at. Gates that find
  a spec gap send the task to re-spec instead of re-implementation. Repeated rework on the same criterion
  triggers a re-spec automatically.
- **One review pass, before the PR.** review checks the diff against the project's invariants and
  contract, then runs the linter and the repo's local review-bot CLI, applies the bot's rule file, the
  style sources, REVIEW.md, and the repo's review checklist (drafted by init for the repo's stack), and
  compares every changed file with its nearest existing siblings.
- **Spend where the risk is.** Each ticket carries a risk tier. High-risk work (invariants, critical
  paths, contracts, concurrency) gets the strongest model and every gate; low-risk work runs on cheaper
  models and skips acceptance tests unless its diff touches an acceptance spec or its criteria call
  for one. simplify trims only high-risk
  tickets, and tech-lead runs on the strongest model only for a batch that holds one. After a rework, only
  the gate that bounced it re-runs in full; the others check the delta. CI is watched by a shell
  script, and a model is called only when a check fails. A `lean` pass (see Answering questions from
  Discord, below) works only on `low` risk tickets and only on steps whose resolved model is sonnet or
  haiku; it never lowers a model, and the rest waits for a full pass.
- **Learning.** `/code-factory:manage retro` covers every ticket worked since the last completed
  retro: it mines their rework, PR comments, and escalations, counts the clean passes, finds the gate
  each failure slipped past, and proposes edits to the right layer. Engine-level proposals become
  issues on this repo.

### Pipelines

Each kind of work is a pipeline, defined in `pipelines/`: its stages, the agents and owner questions
at each, and which stages a drive runs on its own, runs only with the question board, or leaves to
you in a session.

| Pipeline | For | Starts from |
|----------|-----|-------------|
| milestone | new behavior: project interview, criteria, design, plan, tickets | `manage <new slug>`, `manage milestone <id>`, `manage design-ahead` (the next milestone's criteria and design, while the current one is delivered), `(milestone)` backlog items |
| standalone | bugs and chores outside milestones | `(standalone bug)` / `(standalone chore)` backlog items, a confirmed debug cause |
| debug | bugs with an unknown cause | `manage debug <bug>`, `(debug)` backlog items |
| docs | docs missing or out of date with the code | `(docs)` backlog items |
| retro | improving the factory from delivery history | `manage retro`, at milestone close |

Pipelines pull their tagged `BACKLOG.md` items on their own: tag a bullet to start work, or answer
the triage question the factory asks for each untagged one (`REPO.md` `triage.auto: true` tags them
with its recommendation instead). All of them end in the same delivery gates.

Work nobody filed is found by **discovery** (`pipelines/discovery.md`), the first stage of the docs,
standalone, and milestone pipelines. Three scanners run on a schedule set in `REPO.md` `discovery`:
`docs` (daily, after merges: docs the code no longer matches), `standalone` (daily: base-branch CI
failures, open issues, dependency alerts, new TODOs, lint drift), and `milestone` (weekly: web
research into where the product stands in its field, proposing milestone-sized ideas, which are
put to you unless you opt in). Each item carries a confidence: `REPO.md`
`discovery.autoFile` says which confidences each scanner files straight into its pipeline (by
default high-confidence docs and standalone items, and standard docs items); the rest get a
triage question, and low ones stay in the report. Each files at most `maxItems` backlog items per run;
open issues the cap holds back come back on the next run, which is due at once. With
`autoFile.milestone: [high]`, a high-confidence milestone idea, or an issue proposing new behavior,
is tagged `(milestone)` and starts the next milestone once the last one has closed and `retro-gather.sh trigger` no longer prints `retro: yes` (the retro's recorded `retro.sha` covers every integration of that milestone). `next` runs the due ones
first, except in a drive loop, which runs them once at its start and whose passes never pick them; with `driveOnAnswer: true`, every drive the question bot starts (at its boot, on an answer, or for a drive request) is one such loop start, so discovery runs with no terminal open whenever the bot starts a loop (see `driveOnAnswer` below). `manage discover [<scanner>]` runs them by hand.

### Agents

| Agent | Role |
|-------|------|
| designer | milestone technical design: modules, contracts, extension points |
| planner | milestone into ticket outlines, criteria coverage, spec gaps |
| ticket | writes or re-specs one ticket |
| spec-gate | readiness check before code |
| implementer | one ticket, unit tests, clean build/lint/codegen |
| docs | one Docs ticket: brings docs in line with the code, no code changes |
| review | contract and invariants, linter, review bot, rules, conventions, correctness |
| acceptance-test | harness tests for the acceptance criteria |
| suite | full CI-parity unit suite |
| tech-lead | human-review decision; opens stacked draft PRs, or pushes a reworked branch to its open PR |
| babysitter | classifies a red CI run: rerun a flake, push a mechanical fix, or escalate (off with `babysit: false`; Auto-merge with `requireChecks` still waits on CI). The wait passes on the checks that exist; only a name in `autoMerge.requiredChecks` must also be present, so a head missing a required check does not qualify. A babysitter GREEN does not stand in for a required check that was skipped or failed: with `requireChecks` true, the manager re-judges the head with `checks-evidence.sh` before merging |
| rebase | finishes a stack rebase that `scripts/rebase.sh` stopped (a conflict or a base mismatch) or could not run, resolves a mechanical base-behind conflict of a PR of any milestone (and merges the base into a branch that already holds such a merge), and repairs PR bases, footers, or native stack links |
| retro | history mining and improvement proposals |
| discovery | one scheduled scanner (docs, standalone, or milestone) proposing backlog items with evidence |
| research | options and a recommendation for one owner question, at the `REPO.md` `questionResearch` depth; a drafted board item also carries tappable links (PR, preview, code lines, ticket or design) and up to 3 `Decided so far` lines, the owner's earlier decisions on the same ticket or milestone, picked from the output of `decided.sh` |
| debugger | one pass of `debug` on a bug with an unknown cause: hypotheses, failing tests, diagnostic `debug/<id>` preview branches, owner repro steps via the board |

### Manager locks and the footer label

One manager runs per project. `scripts/lock.sh` holds a lease lock for it, with the subcommands
`acquire`, `phase`, `release`, `status`, `renew`, `end`, and `yield-requested`.
`/code-factory:manage` takes the lock in every mode but `status`, and `drive-loop.sh` holds it across
its passes. From an interactive run, `acquire --wait` waits for a running drive to hand the lock
over: it asks the drive to stop after its current pass, then takes the lock. The stopped drive
leaves a drive request, from which the question bot starts it again once the lock is released: a `--lean` drive
resumes lean unless a full request (an answer or `/drive`) is waiting too. Against an interactive
holder, or from a drive pass, it stops on `HELD` at once like `acquire`.

A second lock per project, the design lane (`lock.sh <subcommand> --lane design`), lets one
interactive `/code-factory:manage design-ahead` session design the next milestone while the manager
lock's holder (an interactive run or a drive) delivers the current one. The two locks never refuse
each other; only one design-ahead session runs per project, and a drive cannot take the lane. The
session runs that milestone's criteria and design stages in chat, writes only its `MILESTONES.md`
section, `design/<id>.md`, and `design-ahead.json`, and commits only those files
(`scripts/design-ahead.sh`). When the current milestone closes, the manager adopts the record and
resumes the next milestone at the step it reached (`pipelines/milestone.md`, Design ahead).
`lock.sh status <project>` reports only the manager lock; `status` with no project lists both kinds,
a design-lane lock with `"lane": "design"`.

`/code-factory:managers` (`commands/managers.md`) prints one row per live lock: slug, repo, kind
(`interactive` or `drive`), mode, phase, when it started, and how long since its last update. Locks
whose lease lapsed are left out. An idle session still holds its lock until the session ends. To take
one over, tell the next `/code-factory:manage` run that the other manager is gone; it then acquires
with `--force`.

The plugin's hook (`hooks/register.ts`) adds a label to the prompt footer's mode list. It appears only
in a repo that has a code-factory state dir, including one that `/code-factory:init` creates in the
middle of a session. It reads `◆ factory:` followed by each running manager's slug, mode, phase, and
age, for this repo only; a held lock takes precedence over everything below. With no manager of this
repo running it asks `scripts/drive-end.py footer` and shows what it prints: `◇ factory:` followed
by `<project> drive stopped` for each project whose newest drive log ended on a stop or the pass
cap, or was interrupted, and then `<n> open` for the open board items across all projects (queued
and answered items do not count). When nothing is stopped and no item is open it reads
`◇ factory: idle` while the question bot process runs, and `◇ factory: disconnected` while none does
(`question-bot.sh status` says `not running`), so nothing answers board questions or starts
drives; with the bot down and something waiting, the label reads `◇ factory: disconnected ·`
followed by the same parts. When `drive-end.py` fails or is slow, the label is `idle` or
`disconnected` as if nothing waited. It polls, so it follows changes without a command.

The same hook renews this session's manager locks and ends them when the session ends. When the
plugin's hooks are not loaded, locks lapse after their lease and `lock.sh` warns.

## Answering questions from Discord

With `questionBoard: true` in a project's `PROJECT.md`, every manager mode puts owner questions on
`QUESTIONS.md` instead of asking with polls, and a bot mirrors each one to a Discord thread. An
answer typed in the terminal, or written into `QUESTIONS.md` by hand, counts too: the bot quotes it
in the item's thread and archives the thread, so your phone stops showing it as open. Tap an option or
reply in the thread; the next manager pass applies the answer. An item carries up to 3
`Decided so far` lines: what you already decided about the same ticket or milestone, so you are not
asked to settle it twice or against yourself. An item can also carry up to 5 tappable links (the pull request, its preview, code lines, the ticket or report it concerns); the research report's link is usually absent, because the manager files the item before the state is pushed and does not add the link later.

`maxOpenQuestions` in `PROJECT.md` (default 5) caps how many items are open at once. Past it,
`board.py` stores a new question as queued and the bot posts it only when you answer or the manager
deletes one; a handoff or repro step always posts, since only you can unblock it. The pipelines size
their questions to the free slots: triage files only that many, discovery returns only that many
items that need a question, and each milestone stage keeps its owner decisions within them, settling
the rest as stated defaults or proposing a smaller milestone.

The bot also tells you when a drive needs you. It reads each project's drive logs every few seconds
and posts one message in the channel, mentioning you, when a drive stopped (for any reason but
yielding to an interactive session), was interrupted (no `ended` line more than two minutes after its
last write, and no drive holds the project's lock), paused for the usage limit (one message per pause),
or ended with items waiting on you. The message lists the board items filed since the drive started
and any open handoff, each with its thread link. It stays silent when a drive yields to an interactive
session, ends other than at a stop or cap with nothing new on the board, or is still running other
than at a usage-limit pause, and for drive logs last written before the bot started. A drive log
followed by a newer drive's log is not posted as paused or interrupted while that newer drive runs, and once the bot has read
it in that time with the newer log present, it is never posted as interrupted. Each change is posted
once; the bot records what it posted in `drive-notices.json` in its state dir, so a restart does not
repeat it. To tell an interrupted drive from a running one, `scripts/drive-end.py` reads the
project's locks with `lock.sh status` at most once per project per sweep, and gives up after 30
seconds, so a stuck lock holder cannot stall the bot. A failed or timed-out read posts nothing for the
logs that needed it, never counting as "no drive holds the lock", and the next sweep tries again.

`designQuestions: chat` in `PROJECT.md` (default `board`) keeps a milestone's design conversation
in the terminal: stages `0 criteria` through `2b design questions` (criteria, design, design
approval, plan) ask with polls in an interactive `manage <slug> milestone <id>` (the slug may be left
out when the repo has one project), and a drive stops before them with a handoff naming the command
with its slug. To answer the polls from a phone, see Running the design conversation from your phone
below. While that handoff is open, a drive loop treats the milestone as waiting on you: other work is
picked first, and when nothing else can move the loop ends on `pick: wait`. In those stages the
session writes the design itself,
asking as questions come up, instead of launching the designer agent; the planner is still an agent. Ticket questions (stage 4) and everything else still go to
the board.

1. In the Discord Developer Portal, create an application with a bot. Under **Installation**, enable
   Guild Install with the `bot` and `applications.commands` scopes and these permissions: View Channels, Send Messages, Create
   Public Threads, Send Messages in Threads, Manage Threads, Read Message History. Open the install
   link and add the bot to your server. Under **Bot**, turn on Message Content Intent.
2. Put the settings in `~/.config/code-factory/discord.env` (mode 600, outside every repo):

   ```text
   DISCORD_TOKEN=<bot token>
   DISCORD_CHANNEL_ID=<channel for question threads>
   DISCORD_OWNER_ID=<your user id; only your answers count>
   DISCORD_DELETE_CLOSED_HOURS=24   # optional; see below
   ```

3. Set `questionBoard: true` in the project's `PROJECT.md` (starting a project does this
   when `discord.env` exists). Every mode but `status` then starts the bot itself with
   `scripts/question-bot.sh start --respect-manual <board>` (which leaves a running `--only` bot alone,
   see below), unless `PROJECT.md` sets
   `questionBot: manual` (default `auto`): then no command starts it (`file` and `drive` pass the same
   option), and you run the bot
   yourself (`start <board>` without `--respect-manual`, or the service below). On first start it installs
   discord.py into `~/.local/share/code-factory/bot-venv`. One background process serves every
   registered board (or, after `start --only`, one board) and restarts itself if it exits.

   ```bash
   scripts/question-bot.sh status           # running or not, and the boards it serves
   scripts/question-bot.sh stop
   scripts/question-bot.sh forget <board>   # stop serving one project
   scripts/question-bot.sh start --only <board>   # serve just this board; the registry is untouched
   ```

   `start --only <board>` replaces a running bot with one serving only that board, and combines with
   `--respect-manual` in either order. The `--only` run lasts while that bot runs. While it does,
   `start --respect-manual <board>`, which every manager mode but `status`, `drive`, and `file` run, leaves it
   alone: it registers the board and, for any board but the `--only` one, prints a `skipped:` line that
   names the served board, so that board's items post only after the run ends. A plain `start` (with or
   without a board), `forget` while boards remain, `stop`, and `install-service` end the run; so does the
   bot dying (a reboot, a kill), after which the next start without `--only` serves every registered board.

   In a sandboxed session the bot reaches Discord through the proxy in `HTTPS_PROXY` (or
   `ALL_PROXY`), and the sandbox must allow `discord.com`, `gateway.discord.gg`, `*.discord.gg`, `cdn.discordapp.com`
   (`sandbox.network.allowedDomains`). A bot started that way loses Discord when the session ends;
   for one that stays up, start it from a normal shell.

   A drive loop started from a sandboxed session needs the model API host in the same list, or every
   pass fails on the proxy (`ERR_PROXY_TUNNEL`) and the loop stops naming the fix. From a normal shell,
   `scripts/allow.sh --with-network [--user] <repo>` adds `api.anthropic.com`, GitHub (`github.com`,
   `api.github.com`), the OAuth refresh host `platform.claude.com`, the Datadog log intake hosts
   (`http-intake.logs.us5.datadoghq.com`, `browser-intake-us5-datadoghq.com`), `claude.ai`, and
   `mcp-proxy.anthropic.com`. The list applies to every sandboxed command, not only drive passes; the
   Datadog hosts accept logs for any Datadog account and GitHub accepts writes, so both are routes data
   could leave through.

   To keep the bot up across reboots and closed terminals on Linux, run it as a systemd user
   service instead (WSL needs `systemd=true` under `[boot]` in `/etc/wsl.conf`):

   ```bash
   scripts/question-bot.sh install-service     # writes ~/.config/systemd/user/code-factory-bot.service, starts it
   loginctl enable-linger "$USER"              # optional: run while logged out, and from boot
   scripts/question-bot.sh uninstall-service
   ```

   systemd then restarts the bot if it exits. `question-bot.sh start` from a manager session
   restarts the enabled service when the board set or the committed `bot/` code changes instead of
   starting a second copy; with the unit installed but not enabled, `start` runs its own copy and
   replaces a mismatched own copy itself. `start --only` exits 1 while the unit is installed, because the unit serves every
   registered board; run `uninstall-service` first. A sandboxed session that cannot reach the systemd user manager starts nothing and exits
   4 with a `normal-shell:` line, then `systemctl --user restart code-factory-bot.service` to run from a
   shell outside Claude Code (`forget` does the same while other boards remain); the manager puts that
   command under Needs you, as a handoff item in a drive pass.
   When the unit is installed but not enabled and the bot the unit itself runs (systemd reports it as the
   unit's main process) no longer matches (a changed board set or committed `bot/` code), `start` cannot
   restart it: it leaves the running bot, `bot.pid`, and `bot.signature` as they are (the board registry keeps this call's change), exits 5, and prints a `needs-you:` line, then
   `systemctl --user enable --now code-factory-bot.service` to run once from a shell outside Claude
   Code; once enabled, later starts restart the bot themselves, and the manager files the command the
   same way. If the query for the unit's main process fails, `start` stops nothing and exits 1.
   Rerun `install-service` after moving the plugin or changing where `claude` is installed: the
   unit names the plugin path and keeps the installing shell's `PATH`, which the drive loops need.

   The log is `~/.local/state/code-factory/bot.log`. The bot stops when the machine does; the next
   `run` starts it again, and it catches up on replies sent meanwhile.

To file work or start a drive from your phone, use the slash commands in the server, with a
`project` when the bot serves more than one. `/bug`, `/chore`, `/docs`, or `/feature` with a one-line summary
adds a tagged `BACKLOG.md` item (`(standalone bug)`, `(standalone chore)`, `(docs)`, `(milestone)`), and with
`driveOnAnswer` also leaves a drive request. `/drive` leaves a drive request whatever
`driveOnAnswer` says; it is refused while an interactive manager holds the project, and when a
drive loop already runs, that loop takes one more pass. The bot picks up a drive request within
seconds and starts `drive-loop.sh`, which tickets the work and runs it through the gates. While an
interactive manager holds the project, or waits for its lock, the bot leaves the request in place and
starts the drive once that manager releases the lock (or its lease lapses). A request a bot was
taking when it died is picked up again on a later sweep. `/status`
shows the manager holding the project, task counts, ready tickets, open board items, and the last
drive. Every command runs `scripts/control.py` and posts its reply in the channel. Only
`DISCORD_OWNER_ID` can use them. A bot installed before these commands existed needs reinstalling
with `applications.commands`.

From a terminal session, `/code-factory:file [<slug>] <bug|chore|docs|feature> <summary>` adds the same tagged
`BACKLOG.md` item, and `/code-factory:drive [<slug>]` asks for a drive. Both run `scripts/control.py`
and commit nothing. `drive` is refused while an interactive manager holds the project. A drive request
needs the question bot, which reads it and starts the drive. When no bot serves the project yet, the
command starts the bot once if the project has a `QUESTIONS.md`, unless `PROJECT.md` sets
`questionBot: manual` or a running `start --only` bot serves another board: then it starts nothing and
the request waits for the bot you run, or is served from the next start without `--only` once you end the `--only` run. Without a
`QUESTIONS.md`, or when the start fails, it shows how to run the drive from a normal shell.

Each thread name starts with the project's slug. When your answer leads to a follow-up question, the
manager files it with `followup: Qn` and the bot asks it in Qn's thread while that thread is open, so
the conversation stays in one place. When the manager deletes an answered item from the board and no
follow-up has taken its thread, the bot posts "Qn is closed" in the thread, archives it, and deletes the thread
`DISCORD_DELETE_CLOSED_HOURS` later (default 24; `0` deletes it at once, `never` keeps it). The
answer stays in git and the run logs. Deleting needs the Manage Threads permission; without it the
thread stays archived and the log says so. Files you attach to a reply (screenshots, a log
too long for a message) are saved under the project's `reports/attachments/` and cited in the
answer.

`/code-factory:manage debug <bug>` investigates a bug whose cause is unknown. Each pass reads and
rewrites `reports/<id>-rca.md`, tests the top hypothesis the cheapest way it can (code and
dependency source, a failing test, a `debug/<id>` branch whose preview logs the suspect values), and
files any step only you can take (a signed-in repro, a screenshot) on the board as a `repro`
question. Once the cause is confirmed it writes the fix ticket from the RCA.

To keep a project moving without a terminal, add `driveOnAnswer: true`. Each answer, and each bot start, then starts
`scripts/drive-loop.sh` (a boot start waits the same one-minute debounce before its first pass), which
runs passes until one changes nothing (manage.md, Fresh-session loop): fresh headless Sonnet `drive
once` sessions, or the pass driver below for `run` picks under `passDriver: script`. Each pass session, and each agent session the driver starts, loads only
code-factory and Claude Code's builtin plugins: no MCP servers or claude.ai connectors, and every other
plugin disabled for that session. A session pass also stops at a context
cap, `400000` tokens by default (`CODE_FACTORY_DRIVE_CONTEXT_CAP`, `0` turns it off): before each
new unit of work it checks its context, and once over the cap it ends cleanly at that checkpoint and
the next pass resumes from the files. A launch hook backs those checkpoints: it denies the launch of
an agent that starts a new unit of work (implementer, review, and the like) while the context is over
the cap. Such a pass counts as changed, and two in a row that change
nothing stop the loop. When `scripts/next.sh` prints `pick: wait` (only your answers, or
the interactive session a design handoff asks for, can move the project), or `pick: drained` in a `--lean` loop, the loop ends before the pass and
starts no claude session, so an idle start costs nothing. An open PR, of any milestone and with
every PR below it merged, whose auto-merge decline a retry can change (checks still pending, a failed merge, an unmerged PR below,
or a risk, gate, stale-body, or checks-failed decline after a new push) makes it print `pick: merge`
instead, and that pass retries the merge before it goes on. A standalone PR declined for failed
checks whose base has moved since is first brought up to date with the base (`merge.sh refresh`),
so it has a new head for CI to run on. Before its first pass the loop runs any
due discovery scanners once, in one `manage discover` session; a loop of another project of the
same repo that already holds the repo's discovery lock makes it skip them. The loop also ends before its next pass when an interactive session is waiting for
the manager lock (`lock.sh acquire --wait`). It then releases its locks and leaves a drive request,
so the drive, with any answer queued meanwhile, resumes once that session releases the lock. An
answer that starts a loop while an interactive manager holds the project leaves a drive request the
same way. A pass does the active milestone's next step, so a drive
carries a milestone through design, planning, tickets, and the gates, filing its questions on the
board. When the last milestone has closed and its retro is recorded (`retro-gather.sh trigger` no
longer prints `retro: yes`: the recorded `retro.sha` covers every integration of the milestone), a
`(milestone)` backlog item starts the next one: the pass writes its `MILESTONES.md` section and files its exit criteria for your
confirmation. It stops when
a milestone closes (retro), after merging the open PRs that qualify for auto-merge (a PR above
one merged in that pass waits for a later pass); before that, a `merge` pick retries such PRs whenever their decline can change. It loads the plugin it ships in with `--plugin-dir` when code-factory
is not installed, so no wrapper is needed. A failed pass stops the loop and is logged in
`reports/drive-<time>.md`, which opens with a `board:` line (the board's next question id and path when the loop started, or `none`) and records each pass's cost, its context peak, and a `cap:` line for a
pass that ended at the cap, then the loop total; a driver pass adds an `agent:` line per agent
session before its pass line. A pass runs its agents
in the foreground, and its session denies an agent launch that is not explicitly foreground; a pass that still ends with an agent running in the background (which `claude -p`
kills about 10 minutes after the pass ends) gets an `issue:` line with the unfinished count and the
agents' descriptions, and when the pass otherwise succeeded the loop runs the next pass at once,
within its pass cap. You can also start it by
hand: `scripts/drive-loop.sh <state dir>/projects/<slug>`.

The pass driver is opt-in: `REPO.md` `passDriver` is `session` by default, so every pass is a `drive
once` session. With `passDriver: script`, a pass of a loop without `--lean` whose pick is `run` runs
`scripts/run-pass.py`, which makes no model call of its own and launches each agent as its own
headless session. Its prescan first checks for anything off the fast path (a handoff file left
over, an answered board item not yet routed, a backlog item that needs intake, a base branch that
moved, an un-drafted PR, a blocked or bounced row, a cap or re-spec threshold, a milestone step, an
open stale-body file); any of them sends the pass to a `drive once` session before the driver
changes anything. Otherwise it runs the gates in stage groups, up to 4 launches at once: the spec
check (spec-gate, or the lint for a `low` ticket, and a re-spec when every gap is the factory's to
fix), the implementer, review and acceptance-test (writing the Rework section itself on a bounce),
and a Batch gate only for a single new `tested` row that does not stack and needs no simplify (suite, tech-lead, and the
CI wait when babysitting is on). It reads each agent's verdict from the block its report ends with,
sets the graph rows, writes the run log, commits the state, and builds the headline from the moves.
Anything it cannot route (an owner gap, a BLOCKER, a failed launch, a CI wait that did not end green, a PR to auto-merge)
goes to `reports/driver-handoff.md`, one line each, and the pass falls back to a `drive once`
session in the same pass number. That session routes each line at load (manage.md, Driver handoff),
taking each line's decision from `scripts/driver-handoff.py route`: a returned report is routed as if
the agent had just returned it, a row the driver left `in_progress` gets its implementer relaunched,
and a CI or auto-merge line whose PR is no longer live (open, its row `in_review`, and recorded in
`checkpoint.json` `openPRs`) is retired unrouted. It retires
each line with `driver-handoff.py done`. A driver that
hits the usage limit takes the loop's usage-limit wait, as a session does. `scripts/drive-cost.py`
charges each `agent:` line's session to that agent and ticket, so a driver pass adds no manager
cost.

For a cheap unattended drive, add `--lean` (`scripts/drive-loop.sh --lean <state dir>/projects/<slug>`),
so each pass runs as `drive once lean`. A trailing `lean` also works on `manage next`, `run`, and
`drive`. A lean pass defers milestone records, RCAs, and `(debug)` items (so no designer, planner,
debugger, or retro runs), and `standard` and `high` rows and tickets. It lists each deferral under
Needs you as Deferred (lean). A lean drive ends as drained, starting no session, when nothing a lean pass can do remains: no
low-risk work, no `(standalone bug)`, `(standalone chore)`, or `(docs)` item in BACKLOG.md, no due
discovery scanner (outside a drive loop), no answered board item, no open PR, no PR due a merge retry,
and no untagged backlog item while the board has a free slot (manage.md, Lean). A lean drive that stops for an interactive
session waiting for the lock, or that the bot starts while an interactive manager holds the project,
resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`. A full request (left by an answer or `/drive`) waiting at the same time wins, and the drive
resumes in full.

`bot/fake.py` runs the same sync loop in a terminal,
with no Discord.

### Running the design conversation from your phone

With `designQuestions: chat`, the design conversation needs an interactive session, which Claude Code's
Remote Control can put on your phone. code-factory does not start the remote session itself.

1. In the code repo on your machine, start a remote-controlled session: `claude --remote-control`
   (optionally `--remote-control <name>`), or `claude remote-control`.
2. Open that session from the Claude mobile app (or claude.ai/code).
3. Run the command the handoff item names: `/code-factory:manage <slug> milestone <id>`.
4. Answer the design polls in that session.

The session runs on your machine, so it ends when the machine or the session does. Remote Control's
plan and login requirements, and how the polls render in the app, are Claude Code's to define and are
not guaranteed here. Like any interactive manager, the session holds the project's manager lock: a
running drive is asked to hand over first (`acquire --wait`, see Manager locks above), and the
question bot starts the stopped drive again once you release the lock.

## Developing

```bash
claude plugin validate .
claude --plugin-dir . plugin details code-factory
python3 -m unittest discover -s bot/tests   # Discord tests run when discord.py is installed
python3 -m unittest discover -s tests/acceptance   # next.py property tests run when
                                                   # tests/acceptance/requirements.txt is installed
```

Load a working copy into a session with `claude --plugin-dir ~/code-factory`.

### Load budget

Every manager pass reads `commands/manage.md` in full, so its size is a fixed cost of each pass.
`tests/acceptance/test_load_budget.py` caps it: `LoadBudgetTest.test_manage_md_is_within_its_limit`
calls `budget_failure(path, limit)` on the file with `MANAGE_LIMIT`. The check counts bytes, not
characters, and a file exactly at the limit passes. Over it, the test fails with a message naming the
file, its size, and the limit. Read the file's size the same way with `wc -c commands/manage.md`.

`MANAGE_LIMIT` is a round figure above the file's size, not its exact size, so ordinary edits fit under
it. A change keeps `commands/manage.md` at or under `MANAGE_LIMIT` and does not edit it. Only a split or
trim ticket changes the constant, lowering it to a round figure that again leaves headroom. Raising it
is an owner decision.

When a change puts the file over, trim redundancy only: a sentence that restates a rule given elsewhere
in the file, a duplicated example, filler. Never cut a rule, an exception, or a pointer to one that no
other agent, pipeline, or reference file also states. When redundancy cannot reach the limit, move or
split the content in a design change instead of raising the limit.

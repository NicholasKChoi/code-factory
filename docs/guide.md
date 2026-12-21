# code-factory guide

The full reference: install options, how each pipeline runs, Discord setup, and development. The
[README](../README.md) has the short version.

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

After a plugin update, with `REPO.md` `upgrade.auto: true`, the next manager pass on an existing project (any mode but `status`)
applies the pending `migrations/` (state layout, new `REPO.md` fields) under its lock, commits the
state, and goes on. Run `/code-factory:upgrade` by hand while `upgrade.auto` is false or missing,
when a migration cannot run unattended (it asks you, or needs a normal shell), or when another
project's manager on the same repo holds its lock.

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

A drive moves work along this path, one stage per pass. Before each pass, `next` picks the stage.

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

### Layers

| Layer | Lives in | Owns |
|-------|----------|------|
| Engine | this plugin | agents, the manager, templates, shared rules |
| Repo | state dir: `REPO.md`, `CONTEXT.md`, `INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `BACKLOG.md` | commands, review bot, style sources, CI notes, and what is true of the code whichever project touches it |
| Project | state dir: `projects/<slug>/` | one work stream: purpose, decisions, open questions, milestones, graph, tickets, retros |

The plugin holds no state. Each repo's state lives on an orphan branch (`code-factory-state`), cloned
on its own at `<repo>/.claude/code-factory` (listed in `.git/info/exclude`), so state commits never touch
code branches or PR diffs, and sandboxed sessions can commit to it.

Task and scratch checkouts (clones) go under the state dir's `worktreeRoot` (`worktrees/` by default,
gitignored). Each is a standalone clone of the code repo, so making one never writes the code repo's
`.git`.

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
  script, and a model is called only when a check fails.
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
triage question, and low ones stay in the report. `manage discover [<scanner>]` runs them by hand.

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
| babysitter | classifies a red CI run: rerun a flake, push a mechanical fix, or escalate (off with `babysit: false`) |
| rebase | finishes a stack rebase that `scripts/rebase.sh` stopped or could not run, resolves a mechanical conflict of a PR with its base, and repairs PR bases and stack footers |
| retro | history mining and improvement proposals |
| discovery | one scheduled scanner (docs, standalone, or milestone) proposing backlog items with evidence |
| research | options and a recommendation for one owner question, at the `REPO.md` `questionResearch` depth |
| debugger | one pass of `debug` on a bug with an unknown cause: hypotheses, failing tests, diagnostic `debug/<id>` preview branches, owner repro steps via the board |

### Manager locks and the footer label

One manager runs per project, under a lease lock (`scripts/lock.sh`).
`/code-factory:manage` takes the lock in every mode but `status`, and `drive-loop.sh` holds it across
its passes. From an interactive run, `acquire --wait` waits for a running drive to hand the lock
over: it asks the drive to stop after its current pass, then takes the lock.

A second lock per project, the design lane (`lock.sh <subcommand> --lane design`), lets one
interactive `/code-factory:manage design-ahead` session design the next milestone while the manager
lock's holder (an interactive run or a drive) delivers the current one. The two locks never refuse
each other; only one design-ahead session runs per project, and a drive cannot take the lane. The
session runs that milestone's criteria and design stages in chat. When the current milestone closes, the manager adopts the record and
resumes the next milestone at the step it reached (`pipelines/milestone.md`, Design ahead).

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
drives.

The same hook renews this session's manager locks and ends them when the session ends. When the
plugin's hooks are not loaded, locks lapse after their lease and `lock.sh` warns.

## Answering questions from Discord

With `questionBoard: true` in a project's `PROJECT.md`, every manager mode puts owner questions on
`QUESTIONS.md` instead of asking with polls, and a bot mirrors each one to a Discord thread. An
answer typed in the terminal, or written into `QUESTIONS.md` by hand, counts too: the bot quotes it
in the item's thread and archives the thread, so your phone stops showing it as open. Tap an option or
reply in the thread; the next manager pass applies the answer. An item carries up to 3
`Decided so far` lines: what you already decided about the same ticket or milestone, so you are not
asked to settle it twice or against yourself. An item can also carry up to 5 tappable links (the pull request, its preview, code lines, the ticket or report it concerns).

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
and any open handoff, each with its thread link.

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
   `scripts/question-bot.sh start --respect-manual <board>` (which leaves a running `--only` bot alone), unless `PROJECT.md` sets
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

   systemd then restarts the bot if it exits.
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
starts the drive once that manager releases the lock (or its lease lapses). `/status`
shows the manager holding the project, task counts, ready tickets, open board items, and the last
drive. Only `DISCORD_OWNER_ID` can use them.

From a terminal session, `/code-factory:file [<slug>] <bug|chore|docs|feature> <summary>` adds the same tagged
`BACKLOG.md` item, and `/code-factory:drive [<slug>]` asks for a drive. Both run `scripts/control.py`
and commit nothing. `drive` is refused while an interactive manager holds the project. A drive request
needs the question bot, which reads it and starts the drive; when the bot cannot be started, the
command shows how to run the drive from a normal shell.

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

To keep a project moving without a terminal, add `driveOnAnswer: true`. Each answer, and each bot
start, then starts `scripts/drive-loop.sh` (a boot start waits the same one-minute debounce before its
first pass), which runs passes until one changes nothing (manage.md, Fresh-session loop): fresh
headless Sonnet `drive once` sessions, or the pass driver below for `run` picks under
`passDriver: script`. Each pass session, and each agent session the driver starts, loads only
code-factory and Claude Code's builtin plugins: no MCP servers or claude.ai connectors, and every other
plugin disabled for that session. A session pass also stops at a context cap, `400000` tokens by
default (`CODE_FACTORY_DRIVE_CONTEXT_CAP`, `0` turns it off): before each new unit of work it checks
its context, and once over the cap it ends cleanly at that checkpoint and the next pass resumes from
the files. When `scripts/next.sh` prints `pick: wait` (only your answers, or the interactive session a
design handoff asks for, can move the project), or `pick: drained` in a `--lean` loop, the loop ends
before the pass and starts no claude session, so an idle start costs nothing. The loop also ends
before its next pass when an interactive session is waiting for the manager lock
(`lock.sh acquire --wait`). It then releases its locks and leaves a drive request, so the drive, with
any answer queued meanwhile, resumes once that session releases the lock. A pass does the active
milestone's next step, so a drive carries a milestone through design, planning, tickets, and the
gates, filing its questions on the board. It stops when a milestone closes (retro), after merging the
open PRs that qualify for auto-merge (a PR above one merged in that pass waits for a later pass). A
failed pass stops the loop and is logged in `reports/drive-<time>.md`. You can also start it by hand:
`scripts/drive-loop.sh <state dir>/projects/<slug>`.

The pass driver is opt-in: `REPO.md` `passDriver` is `session` by default, so every pass is a `drive
once` session. With `passDriver: script`, a pass of a loop without `--lean` whose pick is `run` runs
`scripts/run-pass.py`, which makes no model call of its own and launches each agent as its own
headless session. Anything off its fast path, or that it cannot route, falls back to a `drive once`
session in the same pass. A driver that hits the usage limit takes the loop's usage-limit wait, as a
session does.

For a cheap unattended drive, add `--lean` (`scripts/drive-loop.sh --lean <state dir>/projects/<slug>`),
so each pass runs as `drive once lean`. A trailing `lean` also works on `manage next`, `run`, and
`drive`. A lean pass defers milestone records, RCAs, and `(debug)` items (so no designer, planner,
debugger, or retro runs), and `standard` and `high` rows and tickets. It lists each deferral under
Needs you as Deferred (lean). A lean drive ends as drained, starting no session, when nothing a lean pass can do remains (manage.md, Lean). A lean drive that stops for an interactive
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

Every manager pass reads `commands/manage.md` in full, so its size is a fixed cost of each pass. The
files under `references/manage/` are read on demand (`commands/manage.md` Reference files), so each has
its own cap, and the heaviest pass has its own sum. `tests/acceptance/test_load_budget.py` caps sizes in
bytes:

- `MANAGE_LIMIT`: `commands/manage.md`.
- `REFERENCE_LIMITS`: each file under `references/manage/`, one entry per file. A new reference file
  needs its own entry.
- `TOTAL_LIMIT`: the sum of `commands/manage.md` and every reference file, so moving text between files
  must not grow the whole.
- `DRIVE_PASS_LIMIT`: the sum of `commands/manage.md` and the files in `DRIVE_PASS`, the heaviest single
  pass.

Each cap is a round figure above its file's or sum's size when it was set, not the exact size, so
ordinary edits fit under it: about 10% above for a file cap, and less for `TOTAL_LIMIT` and
`DRIVE_PASS_LIMIT`. A change keeps every capped file and sum at or under its cap and
does not edit the caps. Only a split or trim ticket changes a constant, lowering it after a substantial
shrink to a round figure that again leaves headroom. Raising any cap is an owner decision.

When a change puts a capped file over, trim redundancy only: a sentence that restates a rule given
elsewhere in the file, a duplicated example, filler. Never cut a rule, an exception, or a pointer to one
that no other agent, pipeline, or reference file also states. When redundancy cannot reach the limit,
move or split the content in a design change instead of raising the limit.

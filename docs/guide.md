# code-factory guide

The full reference: install options, how each pipeline runs, Discord setup, and development. The
[README](../README.md) has the short version.

Humans stay in charge of design decisions, PR review, and merging. The factory never merges or marks
a PR ready unless the repo opts in with `REPO.md` `autoMerge`, which merges PRs at or below a set
merge risk once every gate and check has passed.

## Install

Requires Claude Code with plugin support, git 2.42 or newer, and `gh` authenticated to your GitHub
host.

**GitHub only.** The code repo must be hosted on github.com or GitHub Enterprise Server. PRs, review
comments, and stacking all go through `gh`, and the CI babysitter reads GitHub Actions runs (`gh run
view`, `gh run rerun`). GitLab, Bitbucket, and other CI systems are not supported.

Stacked PRs are draft PRs based on each other; each PR body carries the stack list.

### Marketplace install

The repo is its own marketplace. In Claude Code:

```
/plugin marketplace add NicholasKChoi/code-factory
/plugin install code-factory@code-factory
```

The plugin has no version number, so each commit on `main` is a new version. To update, run
`claude plugin marketplace update code-factory`, then `claude plugin update code-factory@code-factory`, and
restart Claude Code.

### Local clone

Use this where managed settings block third-party marketplaces (`strictKnownMarketplaces`).

```bash
git clone https://github.com/NicholasKChoi/code-factory.git ~/code-factory
claude --plugin-dir ~/code-factory
```

`--plugin-dir` loads the plugin for that session only, so pass it each time you start Claude Code,
or add a shell alias: `alias claude='claude --plugin-dir ~/code-factory'`. To pin a version, check
out a tag (`git -C ~/code-factory checkout v0.1.0`). To update, run `git -C ~/code-factory pull` and
restart Claude Code.

## Quick start

```
/code-factory:init                 # once per repo: state dir + REPO.md from your build/CI/style files
/code-factory:manage payments     # new slug: interview, scaffold, then start milestone 1
/code-factory:manage payments drive
/code-factory:plan payments #42    # a checked ticket from an issue or a description, with no manager
/code-factory:pass payments        # one low-cost pass with no manager: builds ready tasks, merges if autoMerge allows
/code-factory:design payments      # set the next milestone's goals and design with you, with no manager
/code-factory:managers             # which managers run now, on any repo
/code-factory:drive payments       # ask for a drive; the question bot starts it
```

After a plugin update, with `REPO.md` `upgrade.auto: true`, the next manager pass on an existing
project applies pending `migrations/`. Run `/code-factory:upgrade` to upgrade by hand.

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

The main steps, in order; the numbers match the diamonds in the diagram:

| Step | Pipelines | What happens | Where work goes next |
| --- | --- | --- | --- |
| ① triage | all | checks whether the backlog item's route is clear | clear (`discovery.autoFile` or `triage.auto`, and confident) → tagged; otherwise → a board question, and your answer tags it |
| ② pipeline | all | reads which pipeline the tag names | standalone or docs → ticket; debug → debug passes; milestone → milestone planning |
| debug passes | debug | look for the cause, one pass at a time | cause confirmed → ticket, then the same path as standalone |
| milestone planning | milestone | sets criteria, design, and plan; a new project (`manage NEW-SLUG`) starts here | several tickets |
| ③ task gates | all | decide whether one ticket is done | pass → the next gate, then the batch gate; fail → back a step: spec-gate to the ticket agent, review and acceptance-test to the implementer, up to a rework cap |
| ④ batch gate | all | decides whether a batch needs a human before merge | no blockers → draft PRs; a blocker → a board item |
| retro | milestone | runs once the milestone closes | repo and docs fixes → backlog |

### How a drive runs the path

The flow above shows where work goes. A drive is the loop that moves it there without you at a
terminal. Each pass runs one stage, and `next` picks which. The loop ends when only your answers can
move the work, or when a stage needs a terminal.

```mermaid
flowchart LR
  CRON["bot: at boot"] --> LOOP["drive-loop.py"]
  SLASH["/drive"] --> LOOP
  BOARD["board answer"] --> LOOP
  LOOP -- "at loop start, when due" --> DISC["discover"]
  LOOP --> NEXT{"next<br/>which stage?"}
  NEXT -- run --> STAGE["the next stage<br/>of any pipeline"]
  STAGE --> NEXT
  NEXT -- "wait: only your answers<br/>can move it" --> IDLE["loop ends"]
  NEXT -- "terminal stage, required upgrade<br/>not run unattended, escalation" --> HAND["handoff item"]

  classDef discord fill:#dbe7ff,stroke:#1d4ed8,color:#111
  class SLASH,BOARD,HAND discord
```

A drive runs everything headless except:

- **Asks you on Discord:** unclear triage, milestone criteria and design decisions, spec questions,
  debug repro steps, human-review stops, and handoffs.
- **Needs a terminal:** init, a new project's interview, retro, and upgrade when a migration cannot
  run unattended or `upgrade.auto` is false (and its one normal-shell step in a sandbox).

### Layers

Rules and knowledge live in three layers, from widest to narrowest. The retro proposes each fix at
the layer where it belongs (Delivery rules, below).

| Layer | Lives in | Owns |
| --- | --- | --- |
| Engine | this plugin | agents, the manager, templates, and shared rules for every repo; no state |
| Repo | state dir: `REPO.md`, `CONTEXT.md`, `INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `BACKLOG.md` | commands, review bot, style sources, CI notes, and what is true of the code whichever project touches it |
| Project | state dir: `projects/<slug>/` | one work stream: purpose, decisions, open questions, milestones, graph, tickets, retros |

### Where state lives

| What | Where | Holds |
| --- | --- | --- |
| State dir | the first of: `$CODE_FACTORY_DIR`; `stateDir` in `<repo>/.claude/code-factory.json` (relative to the repo root); `<repo>/.claude/code-factory`. A legacy `<repo-parent>/<repo-name>-factory` dir is still found, and `/code-factory:init` offers to move it | all state for the repo: its own clone of the orphan branch `code-factory-state`, listed in `.git/info/exclude`, so state commits never touch code branches or PR diffs and sandboxed sessions can commit to it |
| Checkouts | state dir: `worktreeRoot` (`worktrees/` by default, gitignored) | task and scratch checkouts, each a standalone clone of the code repo, so making one never writes the code repo's `.git` |

The plugin's `code-repo` script prints the code repo's main checkout for a path (the current directory
by default), and nothing else on stdout. It reads the `code-factory.repo` value from the path's git
config first. The state dir and each checkout are separate clones, so their own git dir does not lead
back to the code repo; `init-state.py` and `checkout.py` tag them with that key. When the key is unset
or empty, it prints the parent of `git rev-parse --git-common-dir`, which is the main checkout from the
code repo itself or any of its worktrees. For a nonexistent path, or a path outside any git repo with no
`code-factory.repo` config, it prints nothing on stdout, writes git's fatal message on stderr, and
exits non-zero. Callers treat that as a failure, not a path.

### Delivery rules

Flow shows the order of the steps. These rules decide how strictly each one runs and where a failure
goes.

- **Design before tickets.** The designer fixes module seams, exact contract names, and extension
  points. You approve the design, and every ticket uses its names.
- **Spec gaps go back to the ticket.** A gap found in review or acceptance-test means a re-spec, not
  a re-implementation. So does repeated rework on one criterion.
- **One review pass, before the PR.** review checks invariants, contract, linter, review bot, style
  rules, and the repo's checklist, and compares each changed file with its siblings.
- **Spend where the risk is.** High-risk tickets get the strongest model and every gate. Low-risk
  ones get cheaper models and usually skip acceptance tests, and `acceptanceGate: high` skips them for
  standard risk too. After rework, only the gate that
  bounced it re-runs in full.
- **Fix the layer that let it through.** The retro finds the gate each failure slipped past and
  proposes a fix there, or an issue on this repo.

### Pipelines

Each kind of work is a pipeline, defined in `pipelines/`: its stages, the agents and owner questions
at each, and which stages a drive runs on its own, runs only with the question board, or leaves to
you in a session.

| Pipeline | For | Starts from |
| --- | --- | --- |
| milestone | new behavior: project interview, criteria, design, plan, tickets | `manage <new slug>`, `manage milestone <id>`, `/code-factory:design` (the next milestone's criteria and design, while the current one is delivered), `(milestone)` backlog items |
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
research into where the product stands in its field, proposing milestone-sized ideas, which are put
to you unless you opt in). Each item carries a confidence: `REPO.md` `discovery.autoFile` says which
confidences each scanner files straight into its pipeline (by default high-confidence docs and
standalone items, and standard docs items); the rest get a triage question, and low ones stay in the
report. `manage discover [<scanner>]` runs them by hand.

`/code-factory:manage debug <bug>` investigates a bug whose cause is unknown. Each pass tests the
top hypothesis the cheapest way it can: reading the code, a failing test, or a debug branch whose
preview logs the suspect values. It asks you only for steps you alone can take, such as a signed-in
repro or a screenshot. Once the cause is confirmed, it writes the fix ticket.

### Agents

| Agent | Role |
| --- | --- |
| designer | milestone technical design: modules, contracts, extension points |
| planner | milestone into ticket outlines, criteria coverage, spec gaps |
| ticket | writes or re-specs one ticket |
| spec-gate | readiness check before code; for a single bug, chore, or doc fix below `high` risk it sends back only what would miss the reported problem or break something, and lists the rest |
| implementer | one ticket, unit tests, clean build/lint/codegen |
| docs | one Docs ticket: brings docs in line with the code, no code changes |
| review | contract and invariants, linter, review bot, rules, conventions, correctness |
| acceptance-test | harness tests for the acceptance criteria |
| suite | full CI-parity unit suite |
| tech-lead | human-review decision; opens stacked draft PRs, or pushes a reworked branch to its open PR |
| babysitter | classifies a red CI run: rerun a flake, push a mechanical fix, or escalate (off with `babysit: false`) |
| rebase | finishes a stack rebase that `scripts/rebase.py` stopped or could not run, resolves a mechanical conflict of a PR with its base, and fixes PR bases |
| retro | history mining and improvement proposals |
| discovery | one scheduled scanner (docs, standalone, or milestone) proposing backlog items with evidence |
| research | options and a recommendation for one owner question, at the `REPO.md` `questionResearch` depth |
| debugger | one pass of `debug` on a bug with an unknown cause: hypotheses, failing tests, diagnostic `debug/<id>` preview branches, owner repro steps via the board |

### Manager locks

Each project has two locks, and they never refuse each other.

| Lock | Taken by | What it's for | Limits |
| --- | --- | --- | --- |
| Manager lock | a drive, or any `/code-factory:manage` run except `status` | running the project | one per project |
| Design lane | a `/code-factory:design` session | designing the next milestone while the current one is delivered | one per project; drives cannot take it |

- **See what is running:** `/code-factory:managers` prints one row per live lock, with its project,
  repo, kind, mode, phase, start time, and last update.
- **Take over from a drive:** an interactive run asks the drive to stop after its current pass, then
  takes the lock.
- **Take over from an idle session:** an idle session holds its lock until it ends. Tell the next
  `/code-factory:manage` run that the other manager is gone, and it takes the lock.
- **Pick up a design-ahead milestone:** when the current milestone closes, the manager resumes the
  next one at the step the design session reached.
- **When locks end:** a session's locks end with the session. If the plugin's hooks are not loaded,
  they lapse after their lease instead, and you get a warning.

### Footer label

The plugin's hook (`hooks/register.ts`) adds a label to the prompt footer's mode list. It appears
only in a repo that has a code-factory state dir, including one that `/code-factory:init` creates in
the middle of a session.

| Label | Shown when |
| --- | --- |
| `◆ factory:` and each manager's slug, mode, phase, and age | a manager of this repo holds a lock; takes precedence over every label below |
| `◇ factory:` and `<project> drive stopped` | a project's newest drive log ended on a stop or the pass cap, or was interrupted |
| `◇ factory:` and `<n> open` | board items are open, counted across all projects (queued and answered items do not count) |
| `◇ factory: idle` | nothing is stopped or open, and the question bot is running |
| `◇ factory: disconnected` | nothing is stopped or open, and the question bot is not running (`question-bot.py status` says `not running`), so nothing answers board questions or starts drives |

Stopped drives and open items show together, stopped drives first. That text comes from
`scripts/drive-end.py footer`.

## Answering questions from Discord

A bot mirrors each question the factory asks you to a Discord thread, so you can answer questions,
file work, and start drives from your phone.

### Set up the bot

1. In the Discord Developer Portal, create an application with a bot.
   - Under **Installation**, enable Guild Install with the `bot` and `applications.commands` scopes
     and these permissions: View Channels, Send Messages, Create Public Threads, Send Messages in
     Threads, Manage Threads, Read Message History.
   - Under **Bot**, turn on Message Content Intent.
   - Open the install link and add the bot to your server.
2. Put the settings in `~/.config/code-factory/discord.env`, with mode 600 and outside every repo:

   ```text
   DISCORD_TOKEN=<bot token>
   DISCORD_CHANNEL_ID=<channel for question threads>
   DISCORD_OWNER_ID=<your user id; only your answers count>
   DISCORD_DELETE_CLOSED_HOURS=24   # optional; 0 deletes at once, never keeps
   ```
3. Set `questionBoard: true` in the project's `PROJECT.md`. New projects get this when `discord.env`
   exists. The next manager run starts the bot, and one bot serves all your projects.

To control the bot by hand:

```bash
python3 scripts/question-bot.py status           # running or not, and the boards it serves
python3 scripts/question-bot.py start <board>    # start it yourself
python3 scripts/question-bot.py start --only <board>    # serve just this board
python3 scripts/question-bot.py stop
python3 scripts/question-bot.py forget <board>   # stop serving one project
```

**Keep it running.** On Linux, install the bot as a systemd service so it survives reboots and
closed terminals. WSL needs `systemd=true` under `[boot]` in `/etc/wsl.conf`. Rerun the install
after moving the plugin or Claude Code.

```bash
python3 scripts/question-bot.py install-service
loginctl enable-linger "$USER"              # optional: run while logged out, and from boot
python3 scripts/question-bot.py uninstall-service
```

**Run it from a sandbox.** Allow `discord.com`, `gateway.discord.gg`, `*.discord.gg`, and
`cdn.discordapp.com` in `sandbox.network.allowedDomains`. A bot started in a sandbox loses Discord
when the session ends, so start it from a normal shell if it should stay up.

A drive started from a sandbox also needs the model API. From a normal shell, run `python3 scripts/allow.py
--with-network [--user] <repo>`, which allows the Anthropic, GitHub, and Datadog logging hosts. This
applies to every sandboxed command, and GitHub and Datadog are both routes data could leave through.

### How questions work

- **Answering:** tap an option, reply in the thread, or type in the terminal. With `passDriver: script`, a script applies a tap
  on a triage question, a "Done" on an owner check, or a "Done" on a plain task at no cost. The next manager pass
  applies any other answer; write a reply only when no option fits.
- **Context:** a question can show what you already decided on the same ticket or milestone, and
  links to the PR, preview, or code.
- **Attachments:** files you attach to a reply are saved with the project and cited in the answer.
- **Follow-ups:** a follow-up question arrives in the same thread while it is open.
- **Limit:** five questions are open at once by default, and the rest wait their turn. Handoffs and
  repro steps always post, since only you can unblock them.
- **Closing:** the bot archives a thread once its question is closed and deletes it 24 hours later.
  The answer stays in git.

### Commands

Only you can use the Discord commands. Add `project` when the bot serves more than one.

| Discord | Terminal | What it does |
| --- | --- | --- |
| `/bug`, `/chore`, `/docs`, `/feature` | `/code-factory:plan [<slug>] <#issue or description>`; for a feature, a GitHub issue | Discord adds a tagged backlog item, and starts a drive when `driveOnAnswer` is on; the terminal writes a bug's, chore's, or doc fix's ticket at once |
| `/drive` | `/code-factory:drive [<slug>]` | asks the bot to start a drive, or gives a running drive one more pass; refused while an interactive manager holds the project |
| `/status` | `/code-factory:manage <slug> status` | shows where the project stands |

### Drives

A drive runs passes until nothing can move without you.

- **Starts** when you run `/drive`. With `driveOnAnswer: true`, each answer and each bot start also
  starts one. To start one by hand, run `python3 scripts/drive-loop.py <state dir>/projects/<slug>`.
- **Stops** when only you can move the work, a milestone closes, or a pass fails. It also stops for
  an interactive session, and resumes once that session is done. When a plugin update removes a
  script it calls, it stops between passes and leaves a drive request, from which the bot starts it again on the
  updated scripts; if
  the script is still missing at that start, the drive stops for good and messages you.
- **Messages you** when it stops for anything but an interactive session or a plugin update, is
  interrupted, pauses for the usage limit, or ends with items waiting on you. A stop, the pass cap,
  or an interruption messages you at once. A usage-limit pause and an end with items waiting on you
  are held and join one message, for every project the bot serves, with a single `Waiting on you:`
  list:

  | Window | Default | What it does |
  | --- | --- | --- |
  | quiet | 15 minutes | the message goes out once no notice has joined it for this long |
  | hold | 60 minutes | the message goes out this long after its first notice, even while more keep coming |
- **Loads** only code-factory and Claude Code's built-in plugins: no MCP servers, claude.ai
  connectors, or other plugins.
- **Pass driver:** with `passDriver: script`, a script runs each pass in place of a model session.
  It records merges, runs every ready task, merges each PR that `REPO.md` `autoMerge` allows, then
  leaves triage, answers no script can apply, and anything it cannot settle to a model session. A `merge hold`
  decision in `PROJECT.md` keeps a PR from merging (the line's form is under "For routine work", below).
  Agents still run as their own sessions, and a pass the script cannot handle falls back to a model
  session.

### Settings

| Setting | File | Default | What it does |
| --- | --- | --- | --- |
| `questionBoard` | `PROJECT.md` | `false` | sends questions to the board and Discord instead of asking in the terminal |
| `CODE_FACTORY_QUESTIONS` | environment | unset | `chat` asks this session's questions in chat, with no bot, even when `questionBoard` is on; for a cloud session. Drive loops ignore it |
| `driveOnAnswer` | `PROJECT.md` | `false` | starts a drive when you answer; needs `questionBoard` |
| `maxOpenQuestions` | `PROJECT.md` | `5` | caps how many questions are open at once |
| `questionBot` | `PROJECT.md` | `auto` | `manual` means you start the bot yourself |
| `designQuestions` | `PROJECT.md` | `board` | `chat` keeps a milestone's criteria, design, and plan questions in an interactive session; drives stop before them and do other work first |
| `globalLock` | `REPO.md` | `false` | `true` stops managers on two machines from running one project at once; none starts while GitHub is out of reach. With `pushState`, a manager also starts from the newest pushed state |
| `acceptanceGate` | `REPO.md` | `all` | `high` runs the acceptance-test agent only on high-risk tasks and tickets that ask for an acceptance test. For the rest the implementer writes the tests, review checks that none is missing, and CI runs them, so use it only where CI runs your acceptance tests on every PR |
| `passDriver` | `REPO.md` | `session` | `script` runs passes without a model session |
| `CODE_FACTORY_DRIVE_CONTEXT_CAP` | environment | `400000` | token count at which a pass ends cleanly and the next one resumes; `0` turns it off |

### Hub files and critical paths

Two `REPO.md` lists name files that need their own handling.

- **`hubFiles`** names files that many tickets edit, such as a doc index or a registry. When the
  standalone or docs ticket stage adds `Depends on` entries for shared files, a listed file adds none,
  whether the other ticket's Scope names it or its PR changes it. Conflicts in it are left to the
  rebase agent. Only that step reads the list: it removes no `Depends on` that the ticket agent set
  itself, and the ticket lint's `sibling-overlap` warning ignores the list.
- **`criticalPaths`** names code whose change makes a ticket high risk (see *Spend where the risk is*
  under [Delivery rules](#delivery-rules)) and its PR at least medium merge risk. An entry with
  `symbols` applies when the change alters what a listed symbol decides, or its signature. An entry
  without `symbols` applies to any non-test change in the file. For a ticket below `high` whose Scope
  names a listed file, `ticket-lint.py --spec` reports an error when the entry has no `symbols`, and
  a warning when it has them.

```yaml
hubFiles: [docs/index.md, "src/registry.ts"]
criticalPaths:
  - path: src/engine/loop.ts
    symbols: [tick, schedule]
    why: ordering decides every result
  - src/billing/refund.ts
```

Both fields accept these forms, for paths without spaces:

- a one-line flat list of paths, bare or quoted, which carries no symbols;
- a block list of indented entries, each a bare path or `- path:`. An entry can take a one-line
  `symbols:` list, and other keys such as `why:` are ignored;
- an empty list: `[]`, an empty quoted string, or nothing after the key.

The scripts reject any other form with an error that names the field, instead of reading it as empty.
For `hubFiles`, the dependency step (`ticket-deps.py`) fails and leaves the ticket unchanged. For
`criticalPaths`, the ticket lint's `--spec` run exits without linting.

Neither script expands a glob. Each compares a listed path with the path a ticket or PR names as an
exact string, so list each file on its own, by its path from the repo root.

### Running the design conversation from your phone

With `designQuestions: chat`, the design conversation needs an interactive session. Claude Code's
Remote Control can put one on your phone.

1. In the code repo on your machine, start a remote-controlled session: `claude --remote-control`
   (optionally `--remote-control <name>`), or `claude remote-control`.
2. Open that session from the Claude mobile app (or claude.ai/code).
3. Run the command the handoff item names: `/code-factory:manage <slug> milestone <id>`.
4. Answer the design polls in that session.

The session runs on your machine, so it ends when the machine or the session does. A running drive
hands the project over first, and starts again once your session is done. Claude Code sets Remote
Control's plan and login requirements.

### Running in a Claude Code cloud session

A session at claude.ai/code or in the Claude app can run the manager with your own machine off. Set up
its cloud environment once:

1. **Setup script**, which installs the plugin:

   ```bash
   # with-network-secrets keeps this result from being saved, so each session gets the newest plugin
   fresh=""; if command -v with-network-secrets >/dev/null; then fresh="with-network-secrets"; fi
   $fresh claude plugin marketplace add NicholasKChoi/code-factory
   claude plugin install code-factory@code-factory
   ```

   To work on code-factory itself, load it from the session's own checkout instead:

   ```bash
   if [ -f code-factory/.claude-plugin/marketplace.json ]; then
     claude plugin marketplace add "$PWD/code-factory"
     claude plugin install code-factory@code-factory
   fi
   ```

2. **Environment variable** `CODE_FACTORY_QUESTIONS=chat`, so questions come to you in the session.
3. **Network**: GitHub and the package registries are allowed by default. Add any other host your build
   or tests need.
4. **Keys** your tests need: save each as a network secret for its host. Environment variables and the
   setup script are stored as plain text, so keep keys out of them.

Then start a session on the repo, choose that environment by its name (another one has no plugin), and
pick the Auto permission mode. The commands below get the saved state from GitHub when `pushState` is on.

- **To add a bug, chore, or doc fix, `/code-factory:plan <slug> #<issue>`**, or a description in place of the
  issue. It writes a ticket and checks it, and builds nothing.
- **For routine work, `/code-factory:pass <slug>`.** A script records the PRs you merged, takes ready
  tasks to PRs, and merges each one that `REPO.md` `autoMerge` allows. To keep a merge for yourself, put
  `- merge hold <ticket or milestone ids>: <why>` under `## Decisions` in `PROJECT.md`. You pay for its agents
  and this short session, not for a manager. The agents run in auto mode, so they ask you for no approvals.
  Merge any PR it left on GitHub, then run it again.
- **To save an idea for later, open a GitHub issue.** `/code-factory:design` lists the open ones, and
  `/code-factory:plan` takes one by its number.
- **To start a milestone, `/code-factory:design <slug>`.** You set its goals and design together. It starts from a
  short brief instead of the state files: the whole backlog, open issues, unfinished tickets, and past decisions. Every
  backlog item gets take, later, or drop, and the step cannot be finished while one has none. Each step is saved to
  GitHub, so you can stop and go on in a new session. Once you approve the design, the same command plans the
  tickets, shows you the plan, then writes and checks a ticket for each part. Planning waits until the
  tickets of the milestone before it are finished.
- **For the rest, `/code-factory:manage <slug> run`.** The manager handles your answers on the board, stacked
  PRs, and anything the script stopped on. `/code-factory:pass` tells you when it is needed.

What to expect there:

- **Let tasks reach a PR before you stop.** A cloud machine is discarded after it sits idle. State is
  pushed after each wave, but a task's commits reach GitHub only with its PR, or when `/code-factory:pass`
  ends with the task tested. Commits lost before that are built again.
- **Set `globalLock: true`** in `REPO.md` if another machine might run the same project.
- **Use `run`, not a drive.** Drives and the Discord bot need a machine that stays on.
- **Branches stay.** A cloud session may not delete a branch on GitHub, so a finished `debug/<id>`
  branch is yours to delete.
- **Type approvals in the manager's session.** Approve a change to `REPO.md` or other settings there,
  because auto mode can deny an approval relayed from another session.
- **A denied merge is yours to make.** Auto mode can deny the manager's merge. Merge the PR on
  GitHub, marking it ready for review first if it is still a draft, then run
  `/code-factory:manage <slug> run` again, which records the merge. Merge a stack from the bottom up,
  one PR per run: merge the next one once the run has moved it onto the base branch.
- **Tests that skip as root skip here.** Cloud sessions run as root. For such a skip to pass, add a
  line under `REPO.md` `## Tooling gaps` that names the missing prerequisite (a non-root user) and
  states that those tests skip as root.

## Developing

```bash
claude plugin validate .
claude --plugin-dir . plugin details code-factory
python3 -m unittest discover -s bot/tests   # Discord tests run when discord.py is installed
python3 -m unittest discover -s tests/acceptance   # next.py property tests run when
                                                   # tests/acceptance/requirements.txt is installed
```

Load a working copy into a session with `claude --plugin-dir ~/code-factory`.

`bot/fake.py` runs the question bot's sync loop in a terminal, with no Discord.

### Load budget

Every manager pass reads `commands/manage.md` in full, so its size is a fixed cost of each pass.
`tests/acceptance/test_load_budget.py` caps its size in bytes at `MANAGE_LIMIT`.

- **Ordinary edits:** keep the file at or under `MANAGE_LIMIT`, and leave the constant alone. It is
  a round figure above the file's size, so ordinary edits fit.
- **Over the limit:** trim redundancy only, such as a sentence that restates a rule given elsewhere
  in the file, a duplicated example, or filler. Never cut a rule, an exception, or a pointer to one
  unless another agent, pipeline, or reference file also states it.
- **Still over:** move or split the content in a design change instead of raising the limit.
- **Changing the limit:** only a split or trim ticket lowers it, to a round figure that again leaves
  headroom. Raising it is an owner decision.

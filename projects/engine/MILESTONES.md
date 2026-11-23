# code-factory engine: Milestones

<!-- One section per milestone. The planner turns a milestone into tickets; status reports coverage. -->

## M1: Sandbox-safe task checkouts and a scripts acceptance harness

**Outcome:** a sandboxed session can create, use, and remove task checkouts without writing to the code
repo's `.git/worktrees` (GitHub issue #28), and the plugin's shell scripts have an acceptance harness
that runs them against a scratch code repo and state clone, so the acceptance gate stops reporting
SKIPPED on script changes.

### Exit criteria

Each criterion gets an id so tickets and evidence can point at it. Mark the kind:
`code` (tickets can satisfy it), `ops` (a human action: rollout, agreement, sign-off), or `evidence`
(a measurement or report).

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M1.1 | `commands.acceptance` runs an acceptance harness that builds a scratch code repo (with an origin) and a state clone under a temp dir and runs plugin scripts against them; REPO.md `acceptanceHarness` and `commands.acceptance` name it | code | ENG-001 | done |
| M1.2 | The harness covers `init-state.sh`, `locate.sh`, `lock.sh`, `graph.sh`, `discovery.sh`, and every script step that creates, reuses, or removes a task checkout | code | ENG-001, ENG-002, ENG-003, ENG-004, ENG-005 | done |
| M1.3 | Task checkouts (implementer and acceptance-test) are standalone clones under `worktreeRoot`; creating, reusing, and removing one never writes to the code repo's `.git/worktrees` | code | ENG-003, ENG-006 | done |
| M1.4 | Scratch checkouts (review, suite, rebase, babysit, ticket, debug) follow the same model, and every agent, pipeline, and manage.md statement of it agrees | code | ENG-004, ENG-006 | done |
| M1.5 | A state dir with existing task worktrees upgrades through a migration and `stateVersion` bump, without losing an in-flight task branch | code | ENG-005 | done |
| M1.6 | One sandboxed drive pass takes a ticket from `ready` to an opened PR using clone checkouts, with no worktree `issue:` line in its run log | evidence | | done |

### Delivery sequence

1. Acceptance harness for scripts first, so the checkout change is tested by it.
2. Task checkouts as clones, across every agent and script that creates, reuses, or removes one.

### Safety and contracts

- Existing state dirs with task worktrees must keep working or be migrated (migration + `stateVersion`).
- Every agent's statement of how task checkouts work must change together (invariant: rules agree
  across agents).

## M2: Drive and inspect a project from the question bot and from a session

**Outcome:** the owner can start a drive pass, check a project's state, and file backlog work from
Discord or from an interactive session, without opening the repo (GitHub issues #29, #39, #133).

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M2.1 | A `/drive [project]` slash command in the question bot starts a drive pass for a project and refuses, with the lock holder named, when a manager already holds the lock | code | ENG-100, ENG-102 | done |
| M2.2 | A `/status [project]` slash command in the question bot replies with the project's graph counts, open board items, and the lock holder | code | ENG-101, ENG-102 | done |
| M2.3 | An interactive session can file a `(bug)`, `(chore)`, or `(docs)` backlog item and start a drive without Discord, through one script the slash commands share | code | ENG-100, ENG-102, ENG-103 | done |

### Delivery sequence

1. The shared intake and drive-start script, so the bot and the session call the same code.
2. The `/drive` and `/status` slash commands on top of it.

### Safety and contracts

- `/drive` must go through `scripts/lock.sh`; two managers on one project is a defect.
- The bot answers only the configured owner, as the other slash commands do.

## M3: A drive loop that runs lean and schedules discovery itself

**Outcome:** a drive loop can run headless with only the code-factory plugin loaded and a bounded pass
context, and runs discovery once per loop start without it preempting ticket work (GitHub issues #132,
#153).

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M3.1 | `scripts/drive-loop.sh` runs each pass with only the code-factory plugin (no MCP servers) and ends a pass that passes a configured context cap, logging the cap hit | code | ENG-131, ENG-133 | done |
| M3.2 | A drive loop runs discovery once at loop start (under the manager lock, per `REPO.md` `discovery` intervals) and `scripts/next.sh` no longer picks `discover` ahead of ticket work in a drive | code | ENG-135 | done |
| M3.3 | `drive-loop.sh` loop start is the only automatic discovery scheduler (the bot's `discovery_loop` is removed), with no double run on a bot-started loop | code | ENG-135, ENG-136 | done |
| M3.4 | `scripts/drive-loop.sh` starts no `claude` session when `scripts/next.sh` prints `wait` or `drained`, so a no-change pass costs nothing | code | ENG-135 | done |
| M3.5 | tech-lead runs on `sonnet` for `standard`-risk batches (`opus` stays for `high`), and simplify runs only on `high`-risk tasks | code | ENG-132 | done |
| M3.6 | A script reports drive cost per agent type and per ticket from the drive logs and pass/agent transcripts, and the retro runs it, so later milestones measure against the 2026-11-16..21 baseline ($276, ~$5/ticket, manager 22%) | code | ENG-134 | done |

### Delivery sequence

1. Plugin-only, capped pass in `drive-loop.sh`.
2. Discovery scheduling moved to loop start, then the bot's `discovery_loop` removed.

### Safety and contracts

- Discovery must take the manager lock; two managers on one project is a defect.
- A pass that hits the context cap ends cleanly: state stays in files, the next pass resumes.

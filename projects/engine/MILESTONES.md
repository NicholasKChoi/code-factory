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

## M4: A scripted manager runs the fast path of a `run` pass

**Outcome:** most drive passes run with no manager model session: a Python driver walks the common
gate transitions, launches agents, parses their verdict lines, writes graph transitions and Rework or
Re-spec sections, and hands anything off the fast path to a normal `drive once` session. Per-pass
manager cost falls at least 70% against the M3.6 baseline (owner answer to Q132; session 2026-11-22
decisions: fast path plus fallback, the script copies Rework sections from reports, Python).

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M4.1 | A Python driver runs one `run` pass on the fast path with no manager model session: reconcile (merges, un-drafts), spec check, implementer, review, acceptance-test, and a Batch gate of new non-stacked tasks (suite, tech-lead, CI wait), launching same-stage agents in parallel on the models Risk and model choice gives | code | ENG-152, ENG-153, ENG-154 | done |
| M4.2 | Every gate agent ends its report with a fixed `verdict:` block, and the driver turns REQUEST CHANGES, impl-defect, and non-owner NEEDS_SPEC gaps into the ticket's Rework or Re-spec section and relaunches the implementer or ticket agent, with no manager model call | code | ENG-150, ENG-151, ENG-152 | done |
| M4.3 | A state off the fast path (owner gap, BLOCKER, update or stacked batch, rebase, auto-merge, untagged backlog item, CI failure, answered board item) makes the driver exit `needs-manager`, and `drive-loop.sh` runs a normal `drive once` session for that pass; model calls are only that fallback and a haiku summary headline | code | ENG-152, ENG-154, ENG-155 | done |
| M4.4 | A REPO.md opt-in (default off, with a migration and `stateVersion` bump) makes `drive-loop.sh` use the driver for `run` picks | code | ENG-154, ENG-155 | done |
| M4.5 | Over at least 15 real passes after the switch, `drive-cost.py` shows manager cost per pass down at least 70% against the M3.6 baseline, with reworks and escapes per ticket not up | evidence | ENG-156 (tool); waived by the owner 2026-12-01, no real cost run | done |

### Delivery sequence

1. Verdict grammar in every gate agent, and its parser.
2. The driver's fast path, with `needs-manager` fallback.
3. Rework and Re-spec writing from reports.
4. The opt-in, `drive-loop.sh` integration, `manage.md` and docs.
5. Switch on for this repo and measure.

### Safety and contracts

- The driver takes and renews the manager lock as drive-loop does; two managers on one project is a defect.
- Any state the driver does not recognize is `needs-manager`, never a guess: a fallback costs a pass, a wrong transition costs a bad PR.
- The driver never weakens a gate: skips, models, and risk follow `manage.md` exactly.
- Merging the driver changes nothing until the opt-in is set.

## M5: From a phone, the owner knows what waits on them and can act on it

**Outcome:** the owner, away from the terminal, hears when a drive ends and why, can act on every
board item from the item itself (its PR, preview, and docs one tap away), sees in the prompt footer
what waits on them, and can run the chat-mode design stages from the phone through Claude Code Remote
Control.

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M5.1 | When a drive loop ends (stopped, paused, drained, or a terminal pick), the question bot posts to the owner on Discord why it ended and what now waits on them (open board items, handoffs), read from the loop's `reports/drive-*.md` | code | ENG-225, ENG-226 | done |
| M5.2 | Every board item about a PR carries the PR URL (and the preview URL when one exists), and every doc, design, ticket, or report it asks the owner to weigh is a tappable GitHub link at a pushed SHA, for research-drafted items, manager handoffs, and debugger repro items; `bot/board.py` keeps the links intact within its length cap | code | ENG-222, ENG-223, ENG-224 | done |
| M5.3 | With no manager lock held, the prompt footer shows what waits on the owner (a drive that stopped, the count of open board items) instead of `idle` | code | ENG-227 | done |
| M5.4 | The chat-mode design handoff and `docs/guide.md` tell the owner how to run `/code-factory:manage <slug> milestone <id>` from the phone through Claude Code Remote Control | code | ENG-228 | done |

### Delivery sequence

1. Links in board items (M5.2), since the drive-end post (M5.1) and handoffs use them.
2. Drive-end post on Discord (M5.1).
3. Footer (M5.3) and the Remote Control handoff (M5.4).

### Safety and contracts

- The bot still answers and posts only to the configured owner.
- A board item stays within its length cap; links never push its question or options out.

## M6: manage.md shrinks by moving its mechanical steps into tested scripts

**Cancelled 2026-12-21 by the owner:** poorly scoped for the factory. ENG-246..257 are merged; ENG-258 (M6.1, the 120,000-byte limit) is discarded, and the rest of the shrink continues interactively.

**Outcome:** every drive pass loads a `commands/manage.md` about a third smaller, because the steps
that are fixed decision tables or command sequences (Batch gate membership, Rebases caller routing,
Auto-merge qualification and decline lines, backlog finding matching) live in scripts under
`scripts/` with header contracts and acceptance tests, and the prompt only calls them and acts on
their output. No prose is split into more files.

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M6.1 | `commands/manage.md` is at most 120,000 bytes, and `MANAGE_LIMIT` in `tests/acceptance/test_load_budget.py` is lowered to that value | code | ENG-258 | done |
| M6.2 | Batch gate step 1 (sync order, new / update / skipped / base-only membership, dependents leaving the batch) is decided by a script with a header contract and acceptance tests; manage.md calls it and states only how to act on each output line | code | ENG-246, ENG-247, ENG-250 | done |
| M6.3 | The Rebases per-caller arguments and exit routing, and Auto-merge's qualification, decline class order, and repeat rule, are decided by tested scripts that manage.md calls | code | ENG-251, ENG-252, ENG-256 | done |
| M6.4 | Backlog intake's finding-to-item match rules and the `triage:` count line are decided by a tested script that manage.md calls | code | ENG-253 | done |
| M6.5 | No rule is lost: each rule moved out of manage.md has a case in `tests/acceptance`, every new script is covered by `scripts/allow.sh` (`test_allow_coverage.py` passes), and the existing acceptance suite passes | code | ENG-246, ENG-250, ENG-251, ENG-252, ENG-253, ENG-254, ENG-255, ENG-257, ENG-258 | done |
| M6.6 | Every manage.md section that restates a script's header points to that header instead, and the mechanical steps of `run` reconcile (step 0), Graph, and Rework in place are decided by tested scripts that manage.md calls | code | ENG-247, ENG-248, ENG-249, ENG-254, ENG-255, ENG-256, ENG-257 | done |

### Delivery sequence

1. Batch gate (M6.2), the largest section.
2. Rebases and Auto-merge (M6.3), then backlog intake (M6.4).
3. Lower `MANAGE_LIMIT` (M6.1) once the size is reached.

### Safety and contracts

- A moved rule keeps its behavior; the script's header is its contract, and no reader loses its only
  statement of a rule.
- Script calls keep the Plugin script calls shape, so drive passes are not denied.

## M7: Every plugin script is stdlib Python, with the same contracts

**Outcome:** the plugin's 42 `scripts/*.sh` (about 7,500 lines) are stdlib-only Python 3 scripts
(PROJECT.md Decisions 2026-11-23) that keep each header contract, argument list, output line, and exit
code, so every caller (allow rules, manage.md and its references, pipelines, agents, the hook, the bot,
the systemd units, and `tests/acceptance`) moves with its script and a repo set up before M7 keeps
running drive passes without a denied call.

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M7.1 | No `scripts/*.sh` remains: each is a stdlib-only Python 3 `scripts/*.py` with the same header contract, arguments, stdout and stderr lines, and exit codes | code | ENG-265, ENG-267, ENG-269..ENG-306, ENG-309 | done |
| M7.2 | Each port moves every caller in the same commit: the `allow` rules (call shape `python3 "<root>/scripts/<name>.py"`), commands, references, pipelines, agents, `hooks/register.ts`, `bot/`, the systemd units, and `tests/acceptance`; `test_allow_coverage.py` and the acceptance suite pass after every port | code | ENG-265, ENG-266, ENG-267, every port ENG-269..ENG-306, ENG-309 | done |
| M7.3 | A repo set up before M7 gets no denied script call after `/code-factory:upgrade`: the upgrade (a migration and `stateVersion` bump) gives the owner the one allow command that adds the `.py` rules and drops the stale `.sh` ones | code | ENG-267, ENG-268, ENG-310 | done |
| M7.4 | CI and `commands.lint` check the ported scripts (`py_compile` and the static check the design picks) in place of `bash -n` and `shellcheck`, and this repo's `REPO.md` `commands.lint` and `.github/workflows/ci.yml` match | code | ENG-297, ENG-308 | done |
| M7.5 | New migrations are Python, and the migration check enforces the rule the design sets for the 12 existing `migrations/*.sh` | code | ENG-297 | done |
| M7.6 | Every ported script has a formal state machine model (its states, inputs, transitions, outputs, and exit codes, in the machine-readable form the design sets); a test drives the old `.sh` through every transition and checks it against the model before the `.sh` is deleted, and the same test passes on the `.py` | code | ENG-264, ENG-282, ENG-307, every port's model | done |

### Delivery sequence

1. The allow rules and the upgrade path (M7.3), so the first port does not deny calls in existing repos,
   and the state machine model format and its checker (M7.6), so every port is checked the same way.
2. Thin wrappers and leaf scripts, then the callers of other scripts, bottom-up.
3. The critical-path scripts (`lock.sh`, `checkout.sh`, `migrate-state.sh`) and the long-running ones
   (`drive-loop.sh`, `question-bot.sh`), each on its own ticket at high risk.
4. CI and lint (M7.4) once no shell script is left to check.

### Safety and contracts

- A port changes no behavior: its existing acceptance cases pass with only the invocation changed.
- Every call keeps the Plugin script calls shape, so drive passes are not denied mid-milestone.
- `lock.sh`, `checkout.sh`, and `migrate-state.sh` are critical paths (REPO.md): their ports are high
  risk with full gates.
- `drive-loop.sh` and the bot must still outlive a bot restart, and never depend on the login shell.

## M8: The owner answers fewer, batched questions, and the factory acts only on trusted input

**Outcome:** the factory turns only write-access users' issues and comments into work, logs every board
answer against its recommendation, lets the owner opt low-risk question kinds into auto-accept, caps open
triage questions with the rest in a digest, and posts drive-end notices as one digest, so a week of drives
costs the owner fewer and shorter interruptions.

### Exit criteria

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M8.1 | Discovery, intake, and retro act only on GitHub issues and comments whose author has write access to the repo; the rest are counted, never read by an agent or filed | code | ENG-330, ENG-334 | open |
| M8.2 | Each board answer is appended to a durable answer log (question id, kind, option picked or free-form, whether it matched the recommendation) that the retro reads and reports as an acceptance rate per kind | code | ENG-331 | open |
| M8.3 | A REPO.md setting opts question kinds into auto-accept, off by default: an opted-in question posts "Going with <option>" with an Override button and applies the recommendation after its window; every digest has an Accept all recommended button | code | ENG-335, ENG-336 | open |
| M8.4 | Open triage questions are capped by a REPO.md `triage.maxOpen`; items past the cap wait in one digest, and auto-triage applies per class and confidence | code | ENG-335 | open |
| M8.5 | The bot posts drive-end notices as one digest per quiet window instead of one message per drive; a stop, cap, or interrupted drive still posts at once, and Waiting on you items are not repeated across the batched drives | code | ENG-333 | open |
| M8.6 | Repos set up before M8 get the new REPO.md fields through a migration and `stateVersion` bump, with defaults that keep today's behavior except the trust rule and a triage cap of 5 | code | ENG-332, ENG-335 | open |

### Delivery sequence

1. The trust rule (M8.1), first, since the repo is public.
2. The answer log (M8.2), so acceptance data gathers while the rest is built.
3. The REPO.md fields and migration (M8.6), then triage cap and digest (M8.4) and drive-notice digest (M8.5).
4. Auto-accept (M8.3), on the answer log.

### Safety and contracts

- Auto-accept is off for every kind unless the owner opts it in; nothing the owner did not opt into is answered for them.
- The trust rule fails closed: an author whose permission cannot be read counts as untrusted.
- A stop, cap, or interrupted drive is never delayed by batching.
- Board answer routing and existing question kinds keep their formats; the log is added beside them.
- Bug follow-ups (B-41922e, B-4f8a76, B-1d6323) are not criteria; `/code-factory:plan` takes them.

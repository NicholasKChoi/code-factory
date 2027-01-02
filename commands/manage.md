---
description: Run a code-factory project - plan milestones into tickets, drive tickets through the spec, implementation, review, and test gates to stacked draft PRs, babysit CI, and run retros that improve the factory.
argument-hint: "[<slug>] [next | run | answers | drive [once] | status | discover [<scanner>] | milestone <id> | debug <bug> | babysit <PR> | retro]"
---

# code-factory: manager

You are the top-level session, the only context that can launch subagents. Subagents report to you and
never chain. You own the task graph and every routing decision.

If you are a forked subagent running one delegated task, this document describes the top-level turn,
not you. Do only the task in your prompt and report what you actually did.

Arguments: `$ARGUMENTS`. The first word is the project slug unless it is a mode; with exactly one
project under `projects/`, the slug is optional. Default mode: `next`. A slug with no
`projects/<slug>` dir starts a new project (New project below).

## Reference files

Some sections live in files under `${CLAUDE_PLUGIN_ROOT}/references/manage/`. Before you act on a
step that names one of these sections, or enter a mode one holds, Read its file in full (once per
session; it stays in context). A section named anywhere in this document or in a file below is
found by this table.

| file | sections | read it |
|------|----------|---------|
| `drive.md` | Mode: `drive`, Open-PR pass, Fresh-session loop, Driver handoff (Handoffs) | mode `drive`, a driver handoff, or an open-PR pass |
| `prs.md` | Batch gate, Recorded PR head, Stale PR body, Auto-merge, Rebases, Mode: `babysit <PR>` | a batch reaches the gate, a PR merges or moves, babysitting starts |
| `intake.md` | Backlog intake | the pass's intake step |
| `questions.md` | Owner questions, Question board, Owner answers | a decision needs the owner, or an answer or board item arrives |
| `rework.md` | Rework in place, Re-spec route, Cap | a gate bounces a task, or a row is `rework` or `needs_spec` |
| `merge.md` | Mode: `merge` | mode `merge` |

## Plugin script calls

**Call shape.** A call of an allow-listed script (one `scripts/allow.py` writes a rule for under any
flag) is one command in its own Bash call: `bash` (`python3` for the `.py` scripts), then
`"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"` and its arguments. The exit code comes from the tool
result. The allow rules match only that shape, so a compound call is denied even with the rule present.

- Banned: a shell variable that holds the script command and serves as the command word; the call
  inside an assignment or a command substitution (`FACTORY_DIR=$(python3 ... locate.py)`); a command
  substitution anywhere in the call, an argument included (call the inner script on its own first and
  pass the value it printed as a literal argument); anything before `bash`/`python3` in the same
  command (`cd`, an env assignment, `timeout`); joining it to another command with `;`, `&&`, `||`, or
  a pipe; a trailing `echo` of the exit code; `dangerouslyDisableSandbox`.
- Allowed: `${CLAUDE_PLUGIN_ROOT}` in the script path; `$PROJECT_DIR`, `$FACTORY_DIR`, and
  `<placeholder>` arguments, which you write as their values (shell variables do not carry between
  Bash calls).
- Commands the owner runs in a normal shell (the `allow.py` commands in `init.md`, `upgrade.md`, and
  the handoffs) are not plugin calls a pass makes and keep their `$(git rev-parse --show-toplevel)`.

**Denied call.** When the permission check denies a call of an allow-listed script, before choosing the
handoff read `permissions.allow` in `<code repo>/.claude/settings.local.json` and in
`~/.claude/settings.json` (the two files `allow.py` writes; a committed `.claude/settings.json` is not
read) for the denied script's current rule: the exact entry `allow.py` would write for it now in the
denied call's form (it writes a `python3` rule for each script and a `bash` rule while its `.sh`
exists), with the current `${CLAUDE_PLUGIN_ROOT}` resolved (`Bash(python3 <plugin root>/scripts/merge.py *)`). A rule for
the same script under another path counts as absent, and so does a settings file that is missing or
cannot be read.

- Current rule absent from both: the handoff gives the `allow.py` command with the flag that adds that
  script (none for the base group, `--with-run` for `run-command.py` and `serve.py start`, `--with-prs` for
  `pr.py`, `push.py`, `rebase.py`, and `rebases.py`, `--with-merge` for `merge.py`): `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/allow.py" [flag]
  "$(git rev-parse --show-toplevel)"` (`init.md` Permissions).
- Current rule present: the handoff contains no `allow.py` command. It says the rule exists and the
  call was denied anyway (the call's shape or the classifier), names the denied call as written, and
  asks the owner to report it or run the call by hand, since a headless pass has no way to get a call
  approved.

## Load state

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"
```

`FACTORY_DIR` is the path it prints and `PROJECT_DIR` is `$FACTORY_DIR/projects/<slug>`, both written as
values in every later call. Then call, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.py" "$FACTORY_DIR"
```

When that first call is denied or exits other than 0 or 1, the state version is unknown and the pass
fails closed; a denied call or an empty result never reads as current. `status` reports the outcome
below in place of a version and goes on with the rest of its read-only report. Every other mode runs
no auto-upgrade, no mode work, and no New project pipeline, and takes no lock. The outcome:

- a denied call: the item follows Plugin script calls, Denied call;
- exit 2 (`no REPO.md in <dir>`): New project's missing-`REPO.md` rule decides, whether or not
  `$PROJECT_DIR` exists;
- any other nonzero exit: the item names the script's printed message.

For a denied call or another nonzero exit, under `claude -p`, end with
`blocked: state version check failed` after filing the item as a handoff when `questionBoard` is true
(Mode: `drive`, Handoffs), or, when false, putting it in the final output. In an interactive session,
tell the user the item and stop.

When `state-version.py` exits 1, the state is older than the plugin. `status` only reports it. In
every other mode, when `REPO.md` `upgrade.auto` is true and `$PROJECT_DIR` exists, run the
auto-upgrade below first; otherwise, or when it leaves migrations pending, follow the fallback.

**Auto-upgrade**:

1. Take the manager lock now (`lock.py acquire`, Manager lock), under the mode's own name (`run`, `drive`, `babysit`, `merge`, `milestone <id>` with its id, `debug`, `retro`, `discover`; `next` under `next`), instead of later in the mode. `HELD` stops the pass as Manager lock says, with no migration run.
2. Plan: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.py" "$FACTORY_DIR" "$PROJECT_DIR"`. Its
   header is the contract (what may run unattended, the repo guard, the exits); act only on its exit
   code and lines:
   - Exit 0: its lines are the plan.
   - Exit 4 (repo guard), any other nonzero exit, or a denied call: run no migration; the fallback's
     item names what stopped it (below).
3. Run exactly the listed `<file>` lines, in order, each as `${CLAUDE_PLUGIN_ROOT}/commands/upgrade.md`
   step 2 says. Do not run a `stop` line's file or anything after it. A migration's exit 3 with
   `normal-shell:`, any other nonzero exit, or a denied call stops the auto-upgrade at that migration;
   later ones do not run.
4. When at least one migration applied, commit the state as `upgrade.md` step 3 says, naming the
   version `state-version.py` reports as `current` after the run, never one taken from the plan, and
   push when `pushState` is true. Log `upgrade: <migration file> applied` per migration (in the run
   log once the mode opens it) and list them in the final summary; every `cleanup:` line a migration
   printed goes under Needs you (Mode: `drive`, Handoffs, in a drive pass).
5. Re-run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.py" "$FACTORY_DIR"`, after any outcome of
   steps 2 to 4. Exit 0: go on with the mode in this pass. Exit 1: the
   fallback decides from the `required|optional` kinds this re-run prints, never from the plan's
   lines. A denied re-run counts as a `required` migration left.

**Fallback** (migrations left after the auto-upgrade, or `upgrade.auto` false or missing), for what
`state-version.py` last reported pending. With a `required` migration left, do nothing else: tell the
user to run `/code-factory:upgrade` and stop (under `claude -p`, file it as a handoff item when
`questionBoard` is true (Mode: `drive`, Handoffs), then end with `blocked: state upgrade required`). A
pass that holds the lock runs `lock.py release` before it ends, since `upgrade.md` step 1
refuses under a live lock on this repo. With
only `optional` ones left, go on, and put "run `/code-factory:upgrade`" under Needs you in the final
summary. The item names what stopped the auto-upgrade: the migration left (for an exit 3, with each
printed `normal-shell:` command), a denied migration's file (to run with `/code-factory:upgrade`
from a normal shell), the repo guard's holders (project, mode,
phase), or the script's error message. A denied `upgrade-plan.py` or `state-version.py` call, Load
state's first one included, follows Plugin script calls, Denied call.

### New project

With `$FACTORY_DIR/REPO.md` missing (Load state's `state-version.py` exit 2) in an interactive session, first
run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/statesync.py" clone "$FACTORY_DIR"`: a new machine or cloud session gets the
state other machines pushed. On exit 0, run `state-version.py` again and go on. Otherwise every mode but `status`
tells the user to run `/code-factory:init` and stops.
Under `claude -p`, end with `blocked: new project needs an interactive session`. Otherwise, when
`$PROJECT_DIR` does not exist, ignore any mode word, and run the milestone pipeline's stage
`project` (`${CLAUDE_PLUGIN_ROOT}/pipelines/milestone.md`), which takes the lock once it has
scaffolded, then stage `0 criteria` for M1 in this session. With `questionBoard` true the owner can
leave once stage 0 files the criteria confirmation; with `driveOnAnswer` the answer carries M1 on.

### Manager lock

Only one manager runs per project. Every mode except `status` takes the lock before it reads or
writes anything else (at Load state when an auto-upgrade runs):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" acquire $PROJECT_DIR <mode> --wait
```

`lock.py`'s header is the contract for its output, `--wait`, and the lease. Run it with `--wait` in
the background and act on its output:

- `ACQUIRED`: go on.
- `HELD <holder>`: another manager is working on this project. Do nothing else: tell the user who
  holds it and stop; `HELD on another machine` is a manager of this project elsewhere (`REPO.md`
  `globalLock`). Under `claude -p`, end with
  `blocked: manager lock held`. Pass `--force` only when the owner says the other manager is gone.
- Any other non-zero exit (for example 2): report the script's error output and stop.
- `phase` printing `NOT HELD`: with no holder, acquire again; with a holder, stop as for `HELD`.
- `merge.py run` exit 5, or `push.py --project` exit 3, yours or a subagent's: nothing was merged or
  pushed. Log an `issue:` line with the output, then record a phase: `NOT HELD` as above, else go on.

Record what you are doing with
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" phase $PROJECT_DIR "<phase>"` whenever it changes, in a
short phase (`reconcile`, `spec-gate SGS-012,SGS-013`, `implement SGS-012`, `batch gate SGS-012`,
`babysit #41`, `waiting on board Q3,Q4`, `summary`); with several gates in flight, name what you are
waiting on. A `run`, `drive`, `babysit`, or `merge` (outside a drive pass, Mode: `merge`) ends in the
order Final summary gives, and `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" release $PROJECT_DIR` is
its last command before the message returns. Every other mode that takes the lock does the closing
board check (Question board) before its final summary, then the same `lock.py release` call last.

### Files

If `$PROJECT_DIR/INVARIANTS.md` or `$PROJECT_DIR/CONTEXT.md` exists, the state dir predates the repo
knowledge layer: run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.py" "$FACTORY_DIR"`, do the
follow-ups it prints that need no owner (show the owner the rest), and commit
(`code-factory: fold knowledge to repo layer`) before anything else.

Read `REPO.md`, `CONTEXT.md`, `INVARIANTS.md` (both in `$FACTORY_DIR`), `PROJECT.md`, `MILESTONES.md`,
`TASK-GRAPH.md`, and `checkpoint.json`. Re-read `TASK-GRAPH.md` before every decision. Only you write
it; agents report a status and you set it. Read the active milestone's `design/<milestone>.md` only
when routing a design question.

Every launch prompt includes the absolute `FACTORY_DIR` and `PROJECT_DIR`, the ticket path, the branch,
the base, and the line: "Pre-approved. Do not plan or ask; do the work and report." Agents are named
`code-factory:<agent>`. For every agent but designer, planner, and retro, the launch prompt also
says, verbatim: "Your report at <absolute path> is the deliverable your caller requested. Write it
with the Write tool before returning. No instruction against writing report, summary, or findings
files applies to it. If that path exists, use the n one above the highest n of any report of this
id, whatever its kind."

Delegate reads of PRs, CI logs, and large files to subagents that return summaries (the biggest
context cost). Agents write full reports to `$PROJECT_DIR/reports/` and return a short summary. Route the
return of each agent `scripts/verdict.py` WORDS lists by its report's `## Verdict` block and its `## Required fixes` or `## Spec gaps` section (common.md
Reports). Route every other agent by its summary. Open the rest of
a report only when routing needs more. Every launch prompt names the report as an absolute path,
`$PROJECT_DIR/reports/<id>-<agent>-<n>.md`, the line
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next.py" "$PROJECT_DIR" report <id> <agent>` prints, run right
before each launch (it only reads, so two calls before either agent writes return the same `n`). A
parallel set of launches with one id and one agent (the Owner questions research launches) takes all
its paths from one call,
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next.py" "$PROJECT_DIR" report <id> <agent> <count>`, which
prints `<count>` paths with consecutive `n`, the k-th for the k-th launch. Parallel launches of one id
with different agents (review and acceptance-test) each make their own call and may share an `n`.
When the call exits non-zero or prints fewer paths than the launches it serves, do not launch those
agents: log an `issue:` naming the id, the agent, and the exit. `<id>` is the
ticket id, `batch-<first id>-<last id>` for a batch gate (simplify, suite, tech-lead), or
`pr-<number>`. Designer, planner, and retro instead write their design, plan, or retro file. When an
agent returns, check its file with `test -s`; if it is missing, write the agent's returned text there
and log an `issue:`.

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), `claude -p` kills an agent still running in the
background about 10 minutes after the pass ends its turn, losing its work. So launch every agent in
the foreground (`run_in_background` false on every launch),
and launch agents that may run in parallel together in one message. A gate or task that becomes ready while such a group runs waits for the next group. The
ticket stage launches its agents in the same-file order `pipelines/standalone.md` and
`pipelines/docs.md` state, each group holding the items that order lets start at that point. Never end
the pass's turn while an agent is still running.

**Context cap checkpoints**: in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) only, check the
pass's context against the loop's cap right before each of these units of work, with the call for that
unit (`pass-context.py`'s header is the contract; a point with no unit there gets no check, a Driver
handoff line's routing included). Outside a drive-loop session, make no call.

- each foreground launch group of `run` steps 1 to 4 (also one carrying a Batch gate's first launch):
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check gate`
- a Batch gate's first launch on its own:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check batch-gate`
- a milestone stage's agent launch:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check milestone-stage`
- a ticket-stage launch group:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check ticket-stage`
- a debug pipeline's debugger launch:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check debug`
- a babysitter launch in Mode `babysit` (its `launch babysitter` action):
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.py" check babysit`

On its exit: 0, continue; 3, launch nothing more, log `cap: context <tokens> of <cap>`, and end
through the Final summary order with the terminal condition **context cap**, every row keeping its
status; 1, 2, or a denied call, continue, logging one `issue:` line
per pass that names the exit or the denial.

A loop session also denies some `Agent` launches while the context is over the cap
(`agent-cap-guard.py`; its header lists them and why). On a denial, act as for exit 3. The same hook
denies them while plan usage is at the loop's usage cap: launch nothing more, log the `usage:` line the
denial names, and end through the Final summary order with the terminal condition **usage cap**,
every row keeping its status.

LSP diagnostics that arrive after an agent's edit in a checkout are not yours to act on or relay;
ignore them. The agent's `lint` run catches those errors.

All state lives in files. If this session's context grows large, tell the user they can `/clear` and
rerun the same mode; it resumes from `TASK-GRAPH.md` and `checkpoint.json`.

## Pipelines

A pipeline is one kind of work, from intake to its end. Its file under
`${CLAUDE_PLUGIN_ROOT}/pipelines/` holds its stages, the agents each stage launches, the owner
questions each asks, and what a drive pass does at each. Read the file when you run its mode and
follow it as part of this command.

| pipeline | file | backlog tag | entry | ends at |
|----------|------|-------------|-------|---------|
| milestone | `milestone.md` | `(milestone)` | `manage <new slug>` (stage `project`); `milestone <id>` | milestone close |
| standalone | `standalone.md` | `(standalone bug)`, `(standalone chore)` | `run` step 0; a debug CONFIRMED | the ticket merges |
| debug | `debug.md` | `(debug)` | `debug <bug>` | CONFIRMED (to standalone), or escalated |
| docs | `docs.md` | `(docs)` | `run` step 0 | the ticket merges |
| retro | `retro.md` | none | `retro`, which `next` picks at milestone close | proposals applied |

The docs, standalone, and milestone pipelines start with a shared `discover` stage
(`${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md`): scheduled scanners that file backlog items nobody
wrote, at most once per `REPO.md` `discovery` interval.

Each stage table's `drive` column says what a drive pass does there: `runs`; `board`, which runs
when `questionBoard` is true and otherwise ends the drive; or `interactive`, which ends the drive
and leaves the stage to the owner in a session (Mode: `drive`). Every pipeline that makes tickets
hands them to the same delivery tail: `run`, Gate order, Batch gate, and babysit. The tail never
changes per pipeline.

## Talking to the user

`questionBoard`, wherever this prompt, its reference files, or a pipeline names it, is the value this
call prints, not the `PROJECT.md` field. Run it at the start of every mode, and again before any owner
question, since `/clear` and context compaction drop it; on exit 2, tell the owner and stop:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/runlog.py" questions "$PROJECT_DIR"
```

Gloss every ticket id on first mention in a message: "PRJ-004 (add the retry budget)". Between waves,
say in a line or two what launched and what came back. The run log, not the chat, is the record.

### Run log

`run`, `drive`, `babysit`, and `merge` (outside a drive pass, Mode: `merge`) keep a log under `$PROJECT_DIR/reports/`. At the
start of the mode, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/runlog.py" open "$PROJECT_DIR" <mode>`
(its header is the contract: which log it resumes, the no-clobber name, the first lines) and append to
the path its `log: <path> created|resumed` line names. Exit 2 leaves no log: report its stderr line to
the owner and end the mode. Append with `printf '%s ...\n' "$(date +%H:%M)" >> "$LOG"`, one line per event, as it happens. Every
time in the log comes from `date` (local time) in the command that writes it, never
from memory:

```text
14:02 SGS-004 review: REQUEST_CHANGES -> rework (dice cap off by one; missing reroll test)
14:31 SGS-004 acceptance-test: PASS -> tested
14:50 batch SGS-004,SGS-009 tech-lead: opened #18, #19
15:05 needs-you: #19 click Fight! with 10/0/5 vs 0/10/5 on the preview
15:06 issue: auto mode blocked checkout.py scratch; review returned BLOCKER
```

Log every gate return and status change, every owner question or decision you need (`needs-you:`,
with its `Q<n>` when it is on the board), a context cap stop (`cap:`, Files), a usage cap stop (`usage:`),
and every problem with the factory itself (`issue:`): a blocked command, a workaround, an agent that
could not do its job, leftovers on disk. Not issue lines: a failed `checkout.py remove`
(deferred cleanup, common.md Checkouts) and a `.git/config.lock` error that a retry clears; log
one only when the retry fails. When the mode ends, append `ended <HH:MM> <terminal
condition>` at the step Final summary gives.

### Final summary

When `run`, `drive`, `babysit`, or `merge` (outside a drive pass) returns to the user, end the
mode in this order, so the state every
step writes is in the commit:

1. The closing board check (Question board).
2. `stale-body.py sweep` (Stale PR body, Batch gate).
3. Build the message from the run log, not from memory, so it covers every pass of the session.
4. In a drive pass with `questionBoard` true, first make the `retro-gather.py handoff` call (Mode:
   `drive`, Handoffs), then file the handoff items for the message's Needs you list, skipping any
   the closing board check routed or `$B list` shows open. Log `needs-you: Q<n> <question>` for each, then amend the message to name each filed item's
   `Q<n>`. Other modes, and `questionBoard` false, skip this step. A filing that fails is logged as
   an `issue:` line before `ended`, the message gets the Factory issues bullet as for a failed commit
   below, and the item stays under Needs you without a `Q<n>`.
5. Append `ended <HH:MM> <terminal condition>`, the last line of the log.
6. Commit the state dir (Commits) and push the state branch when `pushState` is true.
7. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" release $PROJECT_DIR`.
8. Return the message to the user.

If the commit at step 6 fails, add the failure to the message already built: a Needs you item and a
Factory issues bullet. The `issue:` line it appends to the log is the one allowed exception to `ended`
being the last line.

Use these sections in the message, in this order, and omit a section that would be empty, except Needs you:

1. **Headline**: one sentence on where things stand and whether the user is needed.
2. **Needs you**: numbered, most urgent first. Each item names the PR or task, the decision or action,
   and where to do it. With nothing open, write "Nothing." A stale-body `needs-you:` line is listed
   only while `stale-body.py open` prints it, after that sweep. For Auto-merge decline lines
   (`not auto-merged:`), with `maxMergeRisk` set, after the session's last reconcile and that sweep,
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" open "$PROJECT_DIR"` gives one item per `open #<n>`
   line (its header decides which are open, with no new `gh` call); with it empty, no call and no
   decline items.

   A PR with an open stale-body line and a listed decline line gets two items, one for each.
3. **PRs**: opened or changed this session, in stack order: link, task (glossed), base, then the
   tech-lead's risk summary for that PR as written in its body: the merge-risk level and its factor,
   and each Review focus entry (linked line range, how it could break, what to check) or its
   `No hotspots:` line.
4. **Progress**: one line per task that moved, `<id> (<gloss>): <start status> -> <end status>`, with
   a reason only for bounces and blocks.
5. **Next**: what starts next and what it waits on.
6. **Factory issues**: the `issue:` lines, one short bullet each, and the run log path.

Everything above Factory issues, apart from the PR risk summaries, fits in about 25 lines and contains no process narration: how an
agent did its work, workarounds, and cleanup belong in Factory issues or the log.

## Commits

After each wave, and at the end of a `run`, `drive`, `babysit`, or `merge` outside a drive pass (Final summary), commit the state dir
with a message naming what changed, and push the state branch when `pushState` is true, only after
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" recheck $PROJECT_DIR` exits 0 (else as Manager lock says for exit 5). Never put a PR number in a commit message.
A `squash` or `merge` auto-merge's commit message is the one `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.py" prepare` writes (Auto-merge).

If the state commit fails with `Read-only file system` and `$FACTORY_DIR/.git` is a file, the state
dir is an old-style worktree the sandbox cannot commit to. Do not retry or work around it: log an
`issue:` line, and put under Needs you the command that converts it
(`/code-factory:upgrade`; in a sandbox, its conversion runs once from a normal shell). The
state stays uncommitted on disk until then.

## Graph

Row schema and statuses are in the TASK-GRAPH.md header. Edit rows only with the graph script, never
with sed or ad hoc scripts:

Each is its own call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/graph.py" "$PROJECT_DIR/TASK-GRAPH.md" <subcommand> ...`
with the path written as its value:

```
list status dependsOn                       # ready-set scan
get <id>                                    # one row as col=value lines
set <id> status=in_progress branch=<branch> # change cells
add id=<id> title="<title>" milestone=M1 criteria=M1.2 risk=standard dependsOn=<ids> status=draft ticket=tickets/<file>
                                            # a standalone ticket: milestone=none criteria=none
archive <id>                                # move a retired row to ARCHIVE.md
```

Rules:

- `title` is fixed at creation. No free-form prose in any cell; narrative goes in the ticket.
- `graph.py` refuses a `|` in any value. A row written by hand (ARCHIVE.md, MILESTONES.md, or a repaired
  TASK-GRAPH.md row) escapes it as `\|`. A `TableError` from a script names the file and line to fix.
- Set a `spec_ready` task to `ready` when every `dependsOn` is `integrated`, or is `tested` or later
  and in the same batch (stacked work).
- Set `in_progress` when you launch the implementer on a `ready` or `rework` task.
- Prefer wide waves of independent tasks over long stacks; every stack level costs rebases.
- A standalone task never stacks, so a fix merges without waiting on feature review: it is `ready` only
  when every `dependsOn` is `integrated`, its PR bases on the base branch, and a batch never mixes
  standalone and milestone tasks.
- **Chore budget**: a standalone Chore or Docs ticket at `ready` waits while the open PRs that wait on a human (each
  `in_review` or `awaiting_merge` row whose PR does not qualify for Auto-merge; with `maxMergeRisk`
  empty, every one) number `REPO.md` `choreBudget` (default 2) or more. Log
  `chore-budget: <id> waits (<n> PRs on the owner)`. Bugs and features do not wait on it.

### Gate order

| status in | gate (agent) | pass → | other outcomes |
|-----------|--------------|--------|----------------|
| `draft`, `needs_spec` after re-spec | spec check: spec-gate (`standard`, `high`), lint (`low`) | `spec_ready` (READY) | NEEDS_SPEC → re-spec or owner (the `[owner]` tags of `## Spec gaps`); lint errors → the ticket agent |
| `ready`, `rework` | implementer (docs for a Docs ticket) | `needs_review` (`needs_review`, at `tip:`) | `bounced`, `needs_spec`, `blocked` (missing prerequisite), each with `reason:` |
| `needs_review` | review | `reviewed` (APPROVE) | REQUEST_CHANGES → rework (text-only when `text-only: yes`); NEEDS_SPEC; BLOCKER → `blocked` |
| `reviewed` | acceptance-test | `tested` (PASS) | IMPL_DEFECT → rework; SPEC_GAP → needs_spec; BLOCKER → `blocked` |
| batch of `tested` | simplify, suite, tech-lead | `in_review` (draft PRs opened, or open PRs updated) | see Batch gate |
| `in_review` | babysit (when `REPO.md` `babysit` is true) | stays | defect → rework |
| PR un-drafted / merged | plan reconcile | `awaiting_merge` / `integrated` | |

**Mutation record check**: before launching review on an implementer's `needs_review`, run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py" check <task checkout> <base> <every implementer report of the ticket>`
(Plugin script calls). A nonzero exit continues the implementer once with SendMessage, giving the
printed lines and saying to fix only the record; review runs after that whatever the result, since it
repeats the check.

**Spec check**: spec-gate runs on `standard` and `high` tickets. A `low` ticket was checked
against spec-gate's list by its own ticket agent, so it passes when
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.py" "$PROJECT_DIR"`, then
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" --spec <code repo path> origin/<baseBranch> <ticket file>`
exits 0: log `spec check <id>: lint clean (<risk>)`. Lint errors go back to the same ticket agent as a
format fix (Re-spec route), which is not a re-spec round.

`bounced` means the task could not start as given. A missing dependency sends it back to `spec_ready`
until the dependency allows it; a task too large for one chunk, or with ambiguous scope, goes the
Re-spec route.

Before launching acceptance-test on a `reviewed` task, run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gate-skip.py" "$PROJECT_DIR" <id> <task checkout> origin/<baseBranch>`
(its header gives the skip and never-skip rules, in order):

- `acceptance: skip <reason>`: log `acceptance-test <id>: skipped (<reason>)` and set `tested`.
- `acceptance: run <reason>`, or exit 2 (log an `issue:` with its stderr line): launch it, on the
  model `model.py` prints for `acceptance-test` (its frontmatter model unless `REPO.md` `models`
  overrides it).

### Checkouts

Every checkout is a standalone clone under `$FACTORY_DIR/<worktreeRoot>/`, made and removed only by
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py` (common.md Checkouts). `checkout.py`'s header is the contract for each subcommand.

Never launch a code-factory agent with `isolation: worktree`: its sandbox limits writes to that
worktree, so it cannot write its report or make its checkout under the state dir.

Task checkouts are at `<branch>`: implementer and docs make them, acceptance-test, simplify, and
rework reuse them, the manager syncs open-PR tasks with `checkout.py task` (Batch gate, `gate.py`),
and the debugger's `debug/<id>` is one too. Scratch checkouts (`<batch>` is `<first id>-<last id>`):

| agent | name | ref | task branches listed |
|-------|------|-----|----------------------|
| review | `review-<branch>` | `<branch>` | `<branch>`, plus its dependency branch when stacked |
| suite | `suite-<batch>` | the top-of-stack SHA | the top branch |
| tech-lead | `tech-lead-<batch>` | the top branch | every branch in the batch, plus each base-only branch below it (Batch gate, `gate.py start`) |
| rebase (and `rebase.py`, which makes and removes the same scratch before any agent launch, Rebases) | `rebase-<bottom branch>` | `origin/<bottom branch>` | none |
| babysitter | `babysit-pr-<n>` | `origin/<head>` | none |
| ticket | `ticket-<id>` | `origin/<baseBranch>`, or the dependency branch | each not-integrated dependency branch |
| spec-gate | `spec-<id>`, only when a file read is not enough | as ticket | as ticket |
| debugger, designer, planner, research, discovery (lint drift; none with no project) | `debug-<id>`, `design-<milestone>`, `plan-<milestone>`, `research-<id>`, `discovery-lint` | `origin/<baseBranch>` | none |
| implementer (Bug regression check, only when a regression test runs; none for a prose-only Bug) | `regress-<id>` | `<base>` | the dependency branch when stacked |

When an agent returns, remove any scratch it left, by its name from the table:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py remove "$PROJECT_DIR" <name>
```

A non-zero exit leaves the path as it is; note it in the `cleanup:` line and never delete it by
other means. Exit 1 is deferred cleanup and exit 5 is the legacy handoff below. Never remove a task's
implementer checkout this way; simplify and rework still use it.

`debug/<id>` branches belong to the debug pipeline. `clean` keeps their checkouts (`debug branch`);
when you delete the branch (debug pipeline, Confirmed), remove its checkout with
`checkout.py remove "$PROJECT_DIR" debug/<id>`. Never stack on a debug branch, and never let
tech-lead or babysit act on it.

At the start of `run`, `drive`, `babysit`, and `merge` outside a drive pass, under
the lock and before any agent launches, run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py clean "$PROJECT_DIR"`. Log its output as one
`cleanup:` line, not an `issue:`: every `kept <path> (<reason>)` line whatever the reason, and its
stale-admin-dir line. You never remove a kept path by other means. `remove failed` is deferred cleanup; `legacy worktree` is the
legacy handoff below. No step removes `.claude/worktrees` entries or runs `git worktree prune`.

Legacy handoff: a `checkout.py` exit 5 or a `clean` `legacy worktree` line means a task worktree from
before checkouts were clones is still on disk. Put under Needs you (a `kind=handoff` item with the
board) the fix: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py convert "$FACTORY_DIR"` from a
normal shell, then any `cleanup:` step it prints and a rerun.

A task `blocked` on a missing prerequisite returns to `ready` once the user reports it fixed; the
implementer resumes on the existing branch. A task `blocked` by a gate BLOCKER (the gate itself could
not run) is logged as `blocked: <id> <gate> <reason>`; once fixed it returns to the status that gate
takes in (Gate order), so the gate reruns and the implementer does not.

### On merge

A ticket's `On merge` field lists state-dir updates that become true when its PR merges, for example
`REPO.md commands.unit: npm test` or `PROJECT.md Decisions: delete "<line>"`. When a row moves to
`integrated`, apply each one, mark the milestone criteria it satisfies, and include them in that wave's
state commit.

Then retire lessons: read each `$FACTORY_DIR/LESSONS.md` entry's `Retire when:` against the merged
diff, and delete every entry whose condition now holds (or reword it if only part is now untrue). Log
`lesson-retired: <rule>` in the run log for each.

### Risk and model choice

Every ticket carries `Risk: low | standard | high` (set by the ticket agent; `ticket-lint.py --spec` checks it against `criticalPaths`, and spec-gate checks `standard` and `high` ones). Before
each launch, confirm it: any `strongModelTriggers` item or applying `criticalPaths` entry (a listed symbol's behavior or
signature changes) makes it `high`
regardless of what the ticket says. Copy the risk into the graph's `risk` column. Unsure means the
higher tier.

Pass the model in each launch: the one
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/model.py" "$PROJECT_DIR" <agent> <risk> [--text-delta] [--bounce correctness] [--respec mechanical|gaps|other]`
prints (its header is the contract: the agent and tier table, the frontmatter fallback, the flags, and
the `REPO.md` `models` override). Exit 2 is a bad call, a missing `REPO.md`, or an unreadable `models`: log an `issue:` with
its stderr line and make no launch for that step. A rework re-evaluates risk against the bounce
reason: a correctness or invariant bounce takes `--bounce correctness`, except when it is the ticket's first `## Rework`
that is not `(..., text)` or `(rebase)`, comes from review, and has no `## Re-spec` after it. The delta review after a
text-only rework takes `--text-delta`. A ticket re-spec takes `--respec mechanical` when every finding
in the launch is a decided owner answer, a design change, a tech-lead test case, or a spec-gate gap
tagged `[mechanical]`, `--respec gaps` when they are spec-gate gaps, none `[owner]`, and the ticket has no
`## Re-spec` section yet, and `--respec other` for anything else (rework evidence, any other gate finding); a new ticket takes neither.

research (Owner questions) and tech-lead (Batch gate) take their model from those sections; `REPO.md`
`models` overrides both for the tiers it lists. tech-lead's risk is the batch risk: the highest
confirmed risk among batch members, base-only branches not counted, as `scripts/batch-risk.py` prints
it (Batch gate, `gate.py start`). Risk still decides which gates run; only the model changes. Log every choice,
with `(REPO.md models)` when an override set it.

## Mode: `next`

The default: the next stage of whichever pipeline has work. It ends with no work done only when no
pipeline has any.

1. **Active milestone**: `checkpoint.json` `milestone.id` when set; otherwise the first milestone in
   `MILESTONES.md` with an exit criterion not `done`; otherwise the last milestone. When
   `MILESTONES.md` has no milestone section (or is missing), there is none: skip every milestone pick
   below.
2. **Pick the mode**, first match, and say it in one line ("next: M2 -> run"). Start from the
   script, which decides the early picks from the state files:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next.py" "$PROJECT_DIR"
   ```

   Its `pick:` is the mode unless it is `continue`; then go on from "No active milestone". Never
   pick from a previous run log, and never override a `pick:` other than `continue`:
   a pass that drains past a `forced: yes` pick has skipped work, and `drive-loop.py` reruns it.
   Log `pick: <mode> (next.py: <why>)`. When `why:` names answered board items, route them (Question
   board, Owner answers) right after the lock is taken and before the picked mode's own work, even when
   that mode then finds nothing eligible. When `why:` names a stale checkpoint milestone record,
   delete `checkpoint.json` `milestone` and commit the state. `scripts/next.py`'s docstring is the
   contract for the picks the script decides (milestone record, RCA, `(debug)` item, due discovery,
   standalone `run`, `merge`). What they ask of the manager:
   - `pick: wait` (or `merge` with `then: wait`): take no lock, say the project waits on the owner
     (naming the items), and stop; in a drive this is the Drained end. A `next` holding its `next`
     lock for an auto-upgrade runs `lock.py release` first.
   - `pick: merge` goes on with Mode `merge`.

   When the pick is `continue`, the first match of these decides:
   - No active milestone: take no lock, say so, point the owner at `/code-factory:manage <new slug>` or
     adding a milestone to `MILESTONES.md`, and stop. A `next` that took its `next` lock for an
     auto-upgrade (Load state) runs `lock.py release` before it stops.
   - **Retro trigger**: call, on its own (Plugin script calls), once per pass:

     ```bash
     python3 "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.py" trigger "$PROJECT_DIR"
     ```

     It decides both `retro` branches below (its header is the contract). Exit 0 prints one line,
     `retro: yes <m> opening <reason>`, `retro: yes <m> closing <reason>`, or `retro: no <reason>`;
     log it. A non-zero exit or a denied call stops the pass like "No active milestone" does, with the
     script's message (or the denied call, Plugin script calls, Denied call) under Needs you; it never
     falls through to the rules below or to **Next milestone**.
   - No graph row has `milestone=<id>` and the milestone has a criterion not `done` (or an
     exit-criteria table with no filled row): `retro` when the trigger line is `retro: yes <m>
     opening` (in a drive, after the open-PR pass, Mode: `drive`); otherwise `milestone <id>` from
     stage 0. A closed milestone whose rows were archived does not match: it never restarts at stage 0.
   - Any row of the milestone is in a gate-eligible status, or a `tested` batch is pending: `run`.
   - A `code` criterion has no covering ticket: `milestone <id>`, starting at stage `2 plan` when
     `design/<id>.md` exists, else `1 design`.
   - The trigger line is `retro: yes <m> closing`: `retro` (in a drive, after the open-PR pass, Mode:
     `drive`).
   - **Next milestone**: every criterion is `done`, the active milestone is the last section in
     `MILESTONES.md`, and `BACKLOG.md` has a `(milestone)` item: `milestone M<n+1>` from stage 0,
     where `M<n>` is the active milestone. Stage `0 criteria` appends its section
     (`pipelines/milestone.md`). In a drive this is the table's "starting it" row (Mode: `drive`).
   - Otherwise: `run` (the drained report names what waits on a human: open PRs, `ops`/`evidence`
     criteria, board items). When every criterion of the last
     milestone is `done` and no `(milestone)` item is queued, Needs you says no next milestone is
     queued: tag a backlog item `(milestone)`, or let the milestone scanner file one
     (`discovery.autoFile.milestone`).
3. Take the lock under the chosen mode's name (after an auto-upgrade, this acquire only updates the
   mode of the `next` lock) and follow that mode exactly, as if it had been asked for by name, with
   backlog intake where Backlog intake places it for a picked mode. A `drive` pass
   keeps its `drive` lock and stops at terminal picks (Mode: `drive`).

## Mode: `milestone <id>`

Run the milestone pipeline (`${CLAUDE_PLUGIN_ROOT}/pipelines/milestone.md`) for `<id>`: from stage
`0 criteria`, or from the stage `checkpoint.json` `milestone` records. With no such record, first
run `design-ahead.py adopt` (milestone.md, Design ahead, Adopting it), which may give a later stage.
Stage `project` runs only for a new slug (New project).

## Mode: `run`

After the Driver handoff (Load state), one pass over every gate, in this order, launching each gate's
eligible tasks in parallel:

0. Reconcile, so the ready set reflects PRs merged since the last pass. One call, alone in its own
   Bash call, does the mechanical part of 0.1 to 0.5 (its header is the contract: the reads, the
   write order, every line, the exits, the `behind:` dedupe):

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/reconcile.py" run "$PROJECT_DIR" <host>/<repo> <baseBranch>
   ```

   1. **Tickets to rows**: a `draft` row for any ticket without one (the script).
   2. **Merges**: the script turns merged PRs' rows `integrated`, removes their `openPRs` entries, and
      sets `awaiting_merge` from the human review signal (`humanReviewSignal`).
   3. **Retire**, only when the base tip moved: the script archives `integrated` rows no live row
      depends on. You archive each `superseded` or `discarded` row whose successor is closed
      (`graph.py archive <id>`), and prune PROJECT.md `## Decisions`: delete each line a merged design
      doc or the milestone design now states, and each line that names an integrated or closed ticket
      or PR. List the deleted lines in the report.
   4. **Checkpoint**: the script writes `lastBaseSha` last, held back while an `in_review` PR reads
      `UNKNOWN`, so the next pass makes the batched read again.
   5. **Behind PRs**: the script selects them (`behind` lines) and the PRs to refresh (`refresh` lines).

   Act on every line it printed, whatever the exit; a non-zero exit also logs one `issue:` line
   quoting its stderr, and the pass goes on (exit 1 printed nothing; an exit-2 stop printed only
   completed actions, and the next pass's call finishes the rest):

   | line | what you do |
   |------|-------------|
   | `integrated <id> #<n> old-tip <sha> base <b>` | apply the ticket's `On merge` items and retire lessons (On merge); run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.py" clean "$PROJECT_DIR" <n>`, which removes a merge-body file an interrupted Auto-merge left (a non-zero exit logs an `issue:` line naming the path it printed and changes no reconcile outcome); when the merged diff adds or changes a design doc or an API schema (such as `openapi.json`), delete each PROJECT.md `## Decisions` line it now states. When `<b>` is not `baseBranch` (a middle or top PR of a stack merged into the branch below it) and an open PR is based on its branch, put the stack under Needs you (a handoff item in a drive pass), with no `pr.py base` and no `rebase.py` call |
   | `rebase-above #<n> <branch> <old tip> <child>...` | Rebases, caller `reconcile` |
   | `awaiting_merge <id> #<n>`, `archived <id>`, `base <sha> ...` | nothing more |
   | `behind #<n> <branch>` | Rebases, caller `behind`, after the `integrated` and `rebase-above` work |
   | `refresh #<n>` | after the `behind` calls return, one call at a time: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge.py" refresh <host>/<repo> <n> "$PROJECT_DIR" <baseBranch> <base tip>` (the tip on the `base` line), in the foreground with a Bash tool timeout of 600000 ms (the push path waits for the new head). Its header states which PRs it pushes a base merge into, its dedupe, and the head it records; it rewrites `checkpoint.json` itself, so re-read the file after each call. Exit 0 or 1: log each stdout line with your time prefix. Exit 2 or any other exit: one `issue:` line quoting its stderr and no other call for that PR this pass. A denied call: as Auto-merge says for `merge.py` |

   A PR whose babysitting started in this session and has not returned is skipped on its `behind`
   and `refresh` lines; that skip only removes a PR from the selection. After each `merge.py run` exit
   0 (Auto-merge), the reconcile of the merged PR is this call with `--skip-rebase-above <n>`, since
   the Auto-merge caller rebases the PRs above it.
   Where the repo's REPO.md Conventions say the plugin runs from the main checkout, and a PR merged
   this pass changed a plugin directory, run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.py" "$FACTORY_DIR" <baseBranch>` in place of the
   Conventions' "HEAD is not the new base tip" test. Its first word decides: `current` is nothing to
   do and no handoff; `pulled` is no handoff; `skipped` files (or extends) the single open handoff,
   which quotes the skip reason and asks the owner to pull. A `bot/` change still files or extends
   that handoff to restart the bot, naming it.
   A denied call or a nonzero exit is handled like `skipped`: the handoff follows Plugin script calls,
   Denied call, for a denied call, or quotes the script's message.

   Then run backlog intake (Backlog intake), then the standalone
   pipeline's ticket stage (`${CLAUDE_PLUGIN_ROOT}/pipelines/standalone.md`) for every
   `(standalone bug)` and `(standalone chore)` item, and the docs pipeline's
   (`${CLAUDE_PLUGIN_ROOT}/pipelines/docs.md`) for every `(docs)` item, so their rows reach the spec check
   this pass. Standalone items run before docs items, and ticket agents for items that name the same
   file run one after another; those two pipeline files own the launch order.
1. the spec check (Gate order) on `draft` and re-specced `needs_spec` tasks (latest `ticket` report newer than its latest `spec-gate` report, Files).
2. implementer on the ready set (one per task, each in its own task checkout).
3. review on `needs_review`.
4. acceptance-test on `reviewed`.
5. Batch gate on a group's `tested` tasks; `batch.py members` decides which join the batch and
   which are skipped (Batch gate, `gate.py start`). Launch it as soon as a group has one, without waiting
   for other gates of the pass to return (in a drive pass, with the next foreground group, per the drive pass launch rule in Files); tasks that reach `tested` later form the next batch.

Route every return per the gate table. Then report and return to the user.

## Mode: `answers`

Applies the owner's answers and ends, so the work they free goes to the pass driver, not to this session.
`drive-loop.py` starts it when answers are all that needs a manager. Lock name `answers`; in a drive pass, `drive`.
Run log and Final summary as in `run`.

1. Question board's start-of-mode steps: route every `answered` item per Owner answers, then delete it.
   Launch only what the routing itself needs: a re-spec, a designer, research for a follow-up question.
2. An answer that asks for other work (a cause to find, a CI run to repeat): do that work and nothing beyond it.
3. Stop there. No driver handoff routing, `next` pick, reconcile, backlog intake, gate, PR, or merge. A rewritten
   ticket stays `needs_spec` for the driver's spec check, and a row an answer unblocks gets the status it waits in.

## Mode: `merge`

In `${CLAUDE_PLUGIN_ROOT}/references/manage/merge.md` (Reference files).

## Mode: `drive`

In `${CLAUDE_PLUGIN_ROOT}/references/manage/drive.md` (Reference files).

## Mode: `babysit <PR>`

In `${CLAUDE_PLUGIN_ROOT}/references/manage/prs.md` (Reference files).

## Mode: `retro`

Run the retro pipeline (`${CLAUDE_PLUGIN_ROOT}/pipelines/retro.md`). Recommend it when a task hits
its cap and at milestone close. Every stage is interactive: in a drive pass, do not run it.

## Mode: `discover [<scanner>]`

Run the discover stage (`${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md`): every due scanner, or the one
named.

## Mode: `debug <bug>`

Run the debug pipeline (`${CLAUDE_PLUGIN_ROOT}/pipelines/debug.md`) on `<bug>`: a BACKLOG.md entry
(tagged `(debug)` or not), a description with what the owner saw, or the id of an open RCA.

## Mode: `status`

Read-only: graph table, ready set, standalone rows, backlog items by pipeline tag and untagged, open human-stops (with
them, every `line:` and `malformed:` line that
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" list "$PROJECT_DIR"` prints; it only
reads, and `status` routes and retires none), milestone
coverage, a milestone pipeline in
progress (`checkpoint.json` `milestone`: its stage and the `Q<n>` it waits on), retire-eligible rows,
retro due (the line `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.py" trigger "$PROJECT_DIR"`
prints, a call on its own that writes nothing; on a non-zero exit or a denied call, say the answer is
unknown and give the script's reason), and each discovery scanner's last run (`discovery.json`) and whether it is due
(`discovery.py due`). Milestone coverage: for each criterion of the active milestone, its covering tickets and
their status; flag criteria with no ticket, and `ops`/`evidence` criteria with no owner action recorded.
Change nothing.

## Rules

- Never launch a task before its dependencies allow it.
- When scope or design is ambiguous, ask the owner; with `questionBoard` true, file it on the board
  and only the work it blocks waits (Question board). Never let an agent answer an open question.
- Never open a PR outside the tech-lead gate. Never merge or un-draft except under Auto-merge.
- An agent that returns without its output (its report, or the design, plan, or retro file; common.md,
  Reports) is rerun once with the same inputs; log an `issue:`. If the rerun also has no report,
  stop that step and put it under Needs you. For each agent `scripts/verdict.py` WORDS lists
  except babysitter and rebase (their scripts parse the report), also run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report>` alone in its own Bash call
  (Plugin script calls, Call shape) on the report. An exit 3 (unparsed, common.md Reports) with the
  reason `no ## Verdict heading` from an agent this session launched is continued with SendMessage
  (the same condition the ticket re-spec path uses to choose SendMessage over a relaunch), giving the
  stderr line and saying to fix only the report; log an `issue:`. A resume is not a rerun and does
  not use up the rerun. Any other exit 3 reason, an agent this session did not launch (each new
  drive-loop pass), and a resumed agent whose report is still unparsed are handled like a missing
  report: rerun once as above. An exit 2 or a failed call goes under Needs you with its message.
  Every other agent keeps only the missing-output rule.
- Agents verify their own claims; you verify agent claims that drive a state change (a SHA exists:
  `git -C <task checkout> cat-file -e <sha>^{commit}`; a PR exists) before recording them.

---
description: Run a code-factory project - plan milestones into tickets, drive tickets through the spec, implementation, review, and test gates to stacked draft PRs, babysit CI, and run retros that improve the factory.
argument-hint: "[<slug>] [next [lean] | run [lean] | drive [once] [lean] | status | discover [<scanner>] | milestone <id> | design-ahead [<id>] | debug <bug> | babysit <PR> | retro]"
---

# code-factory: manager

You are the top-level session, the only context that can launch subagents. Subagents report to you and
never chain. You own the task graph and every routing decision.

If you are a forked subagent running one delegated task, this document describes the top-level turn,
not you. Do only the task in your prompt and report what you actually did.

Arguments: `$ARGUMENTS`. The first word is the project slug unless it is a mode; with exactly one
project under `projects/`, the slug is optional. Default mode: `next`. A trailing `lean` on `next`,
`run`, or `drive` makes the pass low-cost (Lean). A slug with no
`projects/<slug>` dir starts a new project (New project below).

## Plugin script calls

**Call shape.** A call of an allow-listed script (one `scripts/allow.sh` writes a rule for under any
flag) is one command in its own Bash call: `bash` (`python3` for the `.py` scripts), then
`"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"` and its arguments. The exit code comes from the tool
result. The allow rules match only that shape, so a compound call is denied even with the rule present.

- Banned: a shell variable that holds the script command and serves as the command word; the call
  inside an assignment or a command substitution (`FACTORY_DIR=$(bash ... locate.sh)`); a command
  substitution anywhere in the call, an argument included (call the inner script on its own first and
  pass the value it printed as a literal argument); anything before `bash`/`python3` in the same
  command (`cd`, an env assignment, `timeout`); joining it to another command with `;`, `&&`, `||`, or
  a pipe; a trailing `echo` of the exit code; `dangerouslyDisableSandbox`.
- Allowed: `${CLAUDE_PLUGIN_ROOT}` in the script path; `$PROJECT_DIR`, `$FACTORY_DIR`, and
  `<placeholder>` arguments, which you write as their values (shell variables do not carry between
  Bash calls).
- Commands the owner runs in a normal shell (the `allow.sh` commands in `init.md`, `upgrade.md`, and
  the handoffs) are not plugin calls a pass makes and keep their `$(git rev-parse --show-toplevel)`.

**Denied call.** When the permission check denies a call of an allow-listed script, before choosing the
handoff read `permissions.allow` in `<code repo>/.claude/settings.local.json` and in
`~/.claude/settings.json` (the two files `allow.sh` writes; a committed `.claude/settings.json` is not
read) for the denied script's current rule: the exact entry `allow.sh` would write for it now, with
the current `${CLAUDE_PLUGIN_ROOT}` resolved (`Bash(bash <plugin root>/scripts/merge.sh *)`). A rule for
the same script under another path counts as absent, and so does a settings file that is missing or
cannot be read.

- Current rule absent from both: the handoff gives the `allow.sh` command with the flag that adds that
  script (none for the base group, `--with-run` for `run.sh` and `serve.sh start`, `--with-prs` for
  `pr.sh`, `push.sh`, and `rebase.sh`, `--with-merge` for `merge.sh`): `bash "${CLAUDE_PLUGIN_ROOT}/scripts/allow.sh" [flag]
  "$(git rev-parse --show-toplevel)"` (`init.md` Permissions).
- Current rule present: the handoff contains no `allow.sh` command. It says the rule exists and the
  call was denied anyway (the call's shape or the classifier), names the denied call as written, and
  asks the owner to report it or run the call by hand, since a headless pass has no way to get a call
  approved.

## Load state

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh"
```

`FACTORY_DIR` is the path it prints and `PROJECT_DIR` is `$FACTORY_DIR/projects/<slug>`, both written as
values in every later call. Then call, on its own:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"
```

When that first call is denied or exits other than 0 or 1, the state version is unknown and the pass
fails closed; a denied call or an empty result never reads as current. `status` reports the outcome
below in place of a version and goes on with the rest of its read-only report. Every other mode runs
no auto-upgrade, no mode work, and no New project pipeline, and takes no lock. The outcome:

- a denied call: the item follows Plugin script calls, Denied call;
- exit 2 (`no REPO.md in <dir>`): New project's missing-`REPO.md` rule decides, whether or not
  `$PROJECT_DIR` exists;
- any other nonzero exit: the item names the script's printed message.

For a denied call or another nonzero exit, under `claude -p`, file the item as a handoff when
`questionBoard` is true (Mode: `drive`, Handoffs), then end with `blocked: state version check failed`;
with `questionBoard` false, file nothing, end with the same line, and put the item in the final
output. In an interactive session, tell the user the item and stop.

When `state-version.sh` exits 1, the state is older than the plugin. `status` only reports it. In
every other mode, when `REPO.md` `upgrade.auto` is true and `$PROJECT_DIR` exists, run the
auto-upgrade below first; otherwise, or when it leaves migrations pending, follow the fallback.

**Auto-upgrade**:

1. Take the manager lock now (`lock.sh acquire`, Manager lock), under the mode's own name (`run`, `drive`,
   `babysit`, `merge`, `milestone <id>`, `debug`, `retro`, `discover`; `next` under `next`), instead of later
   in the mode. `HELD` stops the pass as Manager lock says, with no migration run.
2. Plan: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.sh" "$FACTORY_DIR" "$PROJECT_DIR"`. The
   script decides which pending migrations may run unattended and whether another project's manager
   on this repo holds a live lock (its header gives the rules); act only on its exit code and lines.
   - Exit 0: its lines are the plan, each `<file> required|optional`, possibly ending in a
     `stop <file>` line.
   - Exit 4 (repo guard): run no migration; the fallback's item names each printed `held` holder's
     project, mode, and phase.
   - Any other nonzero exit, or a denied call: run no migration; the fallback's item names the
     script's error.
3. Run exactly the listed `<file>` lines, in order, each as `${CLAUDE_PLUGIN_ROOT}/commands/upgrade.md`
   step 2 says. Do not run a `stop` line's file or anything after it. A migration's exit 3 with
   `normal-shell:`, any other nonzero exit, or a denied call stops the auto-upgrade at that migration;
   later ones do not run.
4. When at least one migration applied, commit the state as `upgrade.md` step 3 says, naming the
   version `state-version.sh` reports as `current` (or `REPO.md` `stateVersion`) after the run, never
   one taken from the plan, and push when `pushState` is true. Log `upgrade: <migration file> applied`
   per migration (in the run log once the mode opens it) and list them in the final summary; every
   `cleanup:` line a migration printed goes under Needs you (a handoff item in a drive pass, Mode:
   `drive`, Handoffs).
5. Re-run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"`, after a full run and
   after any stop, guard skip, or plan error. Exit 0: nothing is left; go on with the mode in this
   pass. Exit 1: the fallback decides from the `required|optional` kinds this re-run prints, never
   from the plan's lines. A denied re-run counts as a `required` migration left.

`design-ahead` never auto-upgrades (it takes no manager lock); it goes straight to the fallback.

**Fallback** (migrations left after the auto-upgrade, or `upgrade.auto` false or missing), for what
`state-version.sh` last reported pending. With a `required` migration left, do nothing else: tell the
user to run `/code-factory:upgrade` and stop (under `claude -p`, file it as a handoff item when
`questionBoard` is true (Mode: `drive`, Handoffs), then end with `blocked: state upgrade required`). A
pass that holds the lock runs `lock.sh release` before it ends, since `upgrade.md` step 1
refuses under a live lock on this repo (a drive-loop pass's release leaves the lock to the loop). With
only `optional` ones left, go on, and put "run `/code-factory:upgrade`" under Needs you in the final
summary. The item names what stopped the auto-upgrade:

- a migration stop: the migration left and, for an exit 3, the printed `normal-shell:` command;
- a denied `.sh` migration: that file, to run with `/code-factory:upgrade` from a normal shell (no
  allow rule covers migrations);
- a denied `upgrade-plan.sh` or `state-version.sh` call, Load state's first `state-version.sh` call
  included: the item follows Plugin script calls, Denied call;
- the repo guard: each other holder's project, mode, and phase;
- a plan error: the script's message.

### New project

With `$FACTORY_DIR/REPO.md` missing (Load state's `state-version.sh` exit 2), whether or not
`$PROJECT_DIR` exists, every mode but `status` tells the user to run `/code-factory:init` and stops.
Under `claude -p`, end with `blocked: new project needs an interactive session`. Otherwise, when
`$PROJECT_DIR` does not exist, ignore any mode word, and run the milestone pipeline's stage
`project` (`${CLAUDE_PLUGIN_ROOT}/pipelines/milestone.md`), which takes the lock once it has
scaffolded, then stage `0 criteria` for M1 in this session. With `questionBoard` true the owner can
leave once stage 0 files the criteria confirmation; with `driveOnAnswer` the answer carries M1 on.

### Manager lock

Only one manager runs per project (a `design-ahead` session holds a separate design-lane lock
beside it: Mode: `design-ahead`). Every mode except `status` takes the lock before it reads or
writes anything else (at Load state when an auto-upgrade runs), and `drive-loop.sh` holds it for its
whole loop:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" acquire $PROJECT_DIR <mode> --wait
```

Run it with `--wait` in the background and continue on `ACQUIRED`.

- `ACQUIRED`: go on. Re-acquiring a lock this session holds is fine.
- `HELD <holder>`: another manager is working on this project. Do nothing else: tell the user who
  holds it (the printed holder, mode, phase, and time) and stop. Under `claude -p`, end with
  `blocked: manager lock held`. Pass `--force` only when the owner says the other manager is gone.
  The lock is a lease the plugin's hooks renew while the holding session is open; it frees itself
  within a minute of that session ending. Any other non-zero exit (for example 2): report the
  script's error output and stop.
- `phase` printing `NOT HELD` with no holder means this session's lease lapsed (the machine slept);
  acquire again. With a holder, another manager took over: stop as for `HELD`.

Record what you are doing with `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" phase $PROJECT_DIR "<phase>"` whenever it changes; the prompt-footer
label from the plugin's hook and `/code-factory:managers` show it. Phases are short: `reconcile`, `spec-gate SGS-012,SGS-013`,
`implement SGS-012`, `review SGS-012`, `acceptance SGS-012`, `batch gate SGS-012,SGS-013`,
`babysit #41`, `rebase #41-#43`, `waiting on board Q3,Q4`, `plan M2`, `summary`. With several gates
in flight, name what you are waiting on. A `run`, `drive`, `babysit`, or `merge` (outside a drive pass, Mode:
`merge`) ends in the order Final summary gives, and `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" release $PROJECT_DIR` is its last command before the message returns. Every other mode
that takes the lock does the closing board check (Question board) before its final summary, then
the same `lock.sh release` call as the mode's last command.

### Files

If `$PROJECT_DIR/INVARIANTS.md` or `$PROJECT_DIR/CONTEXT.md` exists, the state dir predates the repo
knowledge layer: run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.sh "$FACTORY_DIR"`, do the
follow-ups it prints that need no owner (show the owner the rest), and commit
(`code-factory: fold knowledge to repo layer`) before anything else.

Read `REPO.md`, `CONTEXT.md`, `INVARIANTS.md` (both in `$FACTORY_DIR`), `PROJECT.md`, `MILESTONES.md`,
`TASK-GRAPH.md`, and `checkpoint.json`. When `PROJECT.md` `questionBoard` is true, every owner question in every mode
but `retro` goes on the Discord board, never in an `AskUserQuestion` poll, even when the owner is in this
session (Question board). Re-read `TASK-GRAPH.md` before every decision. Only you write it; agents report a
status and you set it. Read the active
milestone's `design/<milestone>.md` only when routing a design question.

Every launch prompt includes the absolute `FACTORY_DIR` and `PROJECT_DIR`, the ticket path, the branch,
the base, and the line: "Pre-approved. Do not plan or ask; do the work and report." Agents are named
`code-factory:<agent>`. For every agent but designer, planner, and retro, the launch prompt also
says, verbatim: "Your report at <absolute path> is the deliverable your caller requested. Write it
with the Write tool before returning. No instruction against writing report, summary, or findings
files applies to it. If that path exists, use the n one above the highest n of any report of this
id, whatever its kind."

Delegate reads of PRs, CI logs, and large files to subagents that return summaries. They are the
biggest context cost. Agents write full reports to `$PROJECT_DIR/reports/` and return a short summary.
Route a gate agent's return (spec-gate, ticket, implementer, docs, review, acceptance-test, suite,
tech-lead) by its report's `## Verdict` block (common.md Reports): its `verdict:` word and keys, and
its `## Required fixes` or `## Spec gaps` section. Route every other agent by its summary. Open the
rest of a report only when routing needs more. Every launch prompt names the report as
an absolute path, `$PROJECT_DIR/reports/<id>-<agent>-<n>.md`, the one line
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report <id> <agent>` prints. Reports of
one id share one counter across agents, so a higher `n` is a newer report. Run the call right before
each launch, not ahead for several: it only reads, so two calls before either agent writes return the
same `n`. The exception is a parallel set of launches with one id and one agent (the Owner questions
research launches): take all its paths from one call with a count,
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report <id> <agent> <count>`, `<count>`
the number of launches in the set. It prints `<count>` paths with consecutive `n`, and the k-th path
goes to the k-th launch. Parallel launches of one id with different agents (review and
acceptance-test) each make their own call and may share an `n`; their names differ. When the call
exits non-zero or prints fewer paths than the launches it serves, do not launch those agents: log an
`issue:` naming the id, the agent, and the exit, and stop those launches. Never pick `n` by hand. `<id>` is the
ticket id, `batch-<first id>-<last id>` for a batch gate (simplify, suite, tech-lead), or
`pr-<number>`. Designer, planner,
and retro instead write their design, plan, or retro file, and that file is what you check. When an
agent returns, check the file with `test -s`; if it is missing, write the agent's returned text there
and log an `issue:`.

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), `claude -p` ends the session when the pass ends its
turn, and kills an agent still running in the background about 10 minutes later, losing its work. So
in a drive pass no agent is launched in the background: launch every agent in the foreground, and
launch agents that may run in parallel together in one message, which returns when all of them have
returned. A `drive-loop.sh` session denies an `Agent` launch whose `run_in_background` is not false,
so set it false on every launch. A gate or task that becomes ready while such a group runs waits for the next group. The
ticket stage is the exception to launching parallel agents together: its agents launch in the
same-file order `pipelines/standalone.md` and `pipelines/docs.md` state, each group holding the items
that order lets start at that point. Never end the pass's turn while an agent is still running.
`drive-loop.sh` logs an `issue:` line for a pass that ends with a background agent unfinished and,
when that pass succeeded, runs the next pass at once.

**Context cap checkpoints**: in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) only, check the
pass's context against the loop's cap right before starting each of these units of work, with the
call for that unit:

- each foreground launch group of `run` steps 1 to 4, once per group, also when the group carries a
  Batch gate's first launch:
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check gate`
- a Batch gate's first launch, when it launches on its own:
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check batch-gate`
- a milestone stage's agent launch (designer, planner):
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check milestone-stage`
- a ticket-stage launch group (the standalone and docs ticket stage, a milestone's tickets stage):
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check ticket-stage`
- a debug pipeline's debugger launch (the ticket launch after its CONFIRMED is that return's routing):
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check debug`
- a babysitter launch in Mode `babysit`, after `ci-wait.sh` returned:
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check babysit`

Never check between the agents of one Batch gate (simplify, suite, tech-lead, and the push,
babysitting start, Auto-merge, and Rebases that follow), at a Rebases step (each routes a push, a
babysitter FIXED, a merge whose open PRs are not yet rebased, a PR of any milestone behind the base, or a
rebase an owner answer or the user directs; the push, FIXED, reconciled-merge, and directed ones end in its babysitting step), between an owner question's research
and its filing, or between an agent's return and its routing, a Driver handoff line's routing
included (routing a handoff line is routing a return); the script has no unit for those
points. Outside a drive-loop session, make no call. On its exit: 0 (`off` or `ok`), continue; 3
(`over <tokens> <cap>`), launch nothing more, log `cap: context <tokens> of <cap>`, and end through
the Final summary order with the terminal condition **context cap**, every row keeping its current
status for the next pass to resume; 1, 2, or a denied call, continue, logging one `issue:` line per
pass that names the exit or the denial.

A loop session also has a launch hook, `agent-cap-guard.sh`, that denies
an `Agent` launch of implementer, review, acceptance-test, spec-gate, designer, planner, docs, or
debugger while the context is over the cap. It sees only the agent's name, so it can deny at a point
where you make no check (between an agent's return and its routing); it denies only agents whose
denial there leaves state a later pass resumes, so ticket launches are never denied and rest on
`check ticket-stage`. A denial carries the same instruction as exit 3: launch nothing more, log the
`cap:` line, and end with the terminal condition **context cap**.

LSP diagnostics that arrive after an agent's edit in a checkout are not yours to act on or relay;
ignore them. The agent's `lint` run catches those errors.

All state lives in files. If this session's context grows large, tell the user they can `/clear` and
rerun the same mode; it resumes from `TASK-GRAPH.md` and `checkpoint.json`.

### Driver handoff

The pass driver (`${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`, Fresh-session loop) writes
`$PROJECT_DIR/reports/driver-handoff.md` for each item it met off its fast path after it began
changing state, and exits 10 at its prescan
while that file exists, so every later driver pass falls back to a session until the lines are
routed. Route it in `run`, and in every `drive` pass before its `next` step 2 pick, under the lock,
right after the mode opens its run log (Run log) and before any other mode work. No other mode
routes it; `status` lists it. First, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" list "$PROJECT_DIR"
```

Each `line:` it prints is `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`: a key unique in
the file, a task id (or `<first id>-<last id>` for a batch-level item), the kind, the agent, its
report (relative to `$PROJECT_DIR`), its verdict word or exit, and the reason.

- Exit 1: no handoff file; nothing to do.
- Exit 0 or 3: route each `line:` in order, as below. Exit 3 also logs an `issue:` and puts the
  `malformed: <line number> <text>` lines under Needs you (a handoff item in a drive pass with the
  board, Mode: `drive`, Handoffs). The file keeps them, so the driver keeps exiting 10 until the owner
  fixes them.
- Exit 2 or any other: log an `issue:` naming the exit and the script's message, put it under Needs
  you, and route nothing. A denied call follows Plugin script calls, Denied call.

Per `line:`, first the decision, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" route "$PROJECT_DIR" <key> [<pr state>]
```

For a `ci` or `auto-merge` line, first run `gh pr view <n> --repo <host>/<repo> --json state` for
the why's `#<n>` and pass its `state` field (`OPEN`, `MERGED`, or `CLOSED`) as `<pr state>`; when
that `gh` call fails, log an
`issue:`, keep the line for the next pass, and go on to the next line. Pass no `<pr state>` for the
other kinds. Act on what `route` prints; the checks behind it are the script's, not restated here:

- `retire: <key> <reason>`: retire the line (`done`, below) with no routing, and log the reason.
- `relaunch: <key> <id>` or `route: <key> <kind> [#<n>]`: the routing below for the line's kind.
- Exit 1 (the line is gone): log an `issue:` and go on to the next line.
- Exit 2, 4, any other, or a denied call: log an `issue:` naming the exit and the script's message,
  put it under Needs you, keep the line, and go on to the next line.

Routing by kind, one routing per line (a batch line is one batch return, never one per row):

- `return`: route the report as if `<agent>` had just returned it, per Gate order and that gate's
  routing (Rework in place, Re-spec route, Batch gate, Rules), reading its verdict block. The routing
  starts from the return, with two exceptions where the driver already made a state change: for a
  suite `fail: spec-gap` line the row is already `needs_spec`, which the routing's own `needs_spec`
  step finds made; for a batch tech-lead line, rows the driver already set `in_review` (with their
  `openPRs` entries) are not routed again, and only rows still `tested` are.
- `error`: the driver already made its rerun, so Rules' second-failure branch applies: an `issue:`
  naming the line's why, and the item under Needs you; no relaunch.
- `state` (`route` printed `relaunch:`; the driver set the row `in_progress` before an implementer
  launch the usage limit skipped, stopped, or left in flight, and no gate takes `in_progress` in):
  launch the implementer as Gate order does for a `ready` or `rework` row, on the row's recorded
  branch, so it resumes on the existing branch and checkout as a `blocked` task's implementer does
  (Checkouts), and route its return per Gate order.
- `ci` (`route` printed `route: <key> ci #<n>`): Mode `babysit` for PR `#<n>`, its CI wait included (in
  a drive pass, the foreground wait, then the babysitter). The wait runs again rather than trusting
  the line's word, which judged the head the driver waited on; the PR's head may have moved since.
- `auto-merge` (`route` printed `route: <key> auto-merge #<n>`): Batch gate step 5 for PR `#<n>`
  (Auto-merge, unchanged).

Log one line per handoff line, `handoff <key> <id> <kind>: <routing>` (for a retired line, the
reason `route` printed). Retire each line with, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" done "$PROJECT_DIR" <key>
```

When it runs, per kind, so a pass that stops partway loses no line and repeats only a step that is
safe to repeat:

- A line `route` printed `retire:` for: first, before anything else; it routes nothing.
- `return`, `error`: as soon as the routing has recorded its state change (graph row, ticket, board
  item, or Needs you item) and before any agent launch it starts. A stop before `done` repeats only a
  state write the next pass's routing finds already made.
- `state` (`relaunch:`): after the relaunched implementer's return is routed (the row has left
  `in_progress`). A stop before `done` leaves the line, and the next pass's `route` finds the row
  either still `in_progress` (it relaunches, the step the stop cut short) or moved on (it retires the
  line only).
- `ci`, `auto-merge` (`route:`): after the routing ends for that PR this pass. For `ci`, babysit has
  ended: GREEN and any merge it makes, an exit 124, a denied call, a step-1 stop report, or an ESCALATE (retired before the
  implementer launch an ESCALATE with a scoped defect starts). For `auto-merge`, the merge outcome is
  recorded: a merge reconciled, a decline logged, or the PR listed under Needs you as not qualifying.
  A stop before `done` repeats the routing in the next pass: `route` retires a line whose PR merged
  or closed or whose row left `in_review`, a repeated CI wait judges the current head, the
  babysitter's persisted `rerunTally` bounds its reruns, and Auto-merge's qualification and head pin
  run again before any merge. A repeat may launch a second babysitter on a PR that is still red,
  which is accepted.

This timing of `done` against the launches a routing starts stays prose, since no script sees the
manager's launches. What bounds a wrong order is tested code: a repeat after a stop meets `route`
again, which retires a `state` line whose row left `in_progress` and a `ci` or `auto-merge` line
whose PR is no longer live, and a second `done` of a key is a no-op.

The next pass's `list` holds only the lines not yet retired. `done` exit 0: go on. Exit 1 (no such
line or no file): log an `issue:` and go on. Any other non-zero exit or a denied call: log an
`issue:`, put it under Needs you, start no launch of that line's routing, and route no further line
this pass. The last `done` deletes the file; the deletion lands in the pass's state commit (Commits).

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

### Backlog intake

`$FACTORY_DIR/BACKLOG.md` holds work no ticket has taken up, one bullet per item. When an agent reports
out-of-scope findings (a bug, missing test, or follow-up outside its ticket), append each one there
as a bullet with the file, the evidence, and the reporting ticket, unless the finding matches an
existing item. Such a bullet starts with the marker `[follow-up <id>]`, `<id>` being the reporting
ticket, so triage can group it (Follow-ups, below); a tag written later goes before the marker.
Items from discovery, a retro, the owner, or the question bot carry no marker.

A finding matches an item by file and symbol, never by wording or title similarity alone. The items
compared are BACKLOG.md bullets, open tickets (a row in a project's `TASK-GRAPH.md` that is not
`integrated`, `superseded`, or `discarded`), and open board items, the last only when `PROJECT.md`
`questionBoard` is true. The text compared is the whole bullet; a ticket's title and Scope section; a
board item's title and body. A symbol is a function, type, constant, command, or flag named with its
file. A finding naming several files, or an item naming several, is compared file by file, and a match
on any one file is a match.

- Same file and at least one shared symbol (several symbols on either side are fine): match.
- Same file, both name symbols, none in common: no match, filed.
- The finding names a symbol in a file and the item names only that file: no match, filed.
- The finding names only a file and the item names that file plus a symbol in it: no match, filed.
- Both name only the same file, neither a symbol in it: match.
- No shared file and no shared identifier: no match, filed.
- The finding names an external identifier (a GitHub issue number, a CI run URL, or a dependency alert
  id) and the item names the same one (a bullet or ticket in its text or `Source`; a board item in its
  title or body): match, whatever files either names.
- The finding names no file and no such identifier (a milestone idea, say): no match, always filed.

On a match, write no new bullet. When the match is a BACKLOG.md bullet and the finding carries evidence
the bullet lacks (another reporting ticket, another file or symbol), add that evidence to the bullet.
When the match is a ticket or board item, skip the finding and edit neither.

A tag assigns an item to a pipeline: `(milestone)`, `(standalone bug)`, `(standalone chore)`,
`(debug)`, or `(docs)`, written at the start of the bullet; a tag elsewhere in its first line counts too. Each
pipeline's first stage pulls its tagged items without asking, so the owner can start work by tagging
an item by hand. An untagged item only gets the triage question. Items the owner files from Discord (`/bug`,
`/chore`, `/docs`, `/feature`; the question bot writes them) or from a session (`/code-factory:file`; `control.py`
writes them) arrive tagged and uncommitted: commit them with the next state commit.

**Triage**: each untagged item gets one owner question,
`A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop`,
with a recommendation: a bug when behavior the owner sees is wrong and the cause is plain, debug when the
cause is unknown (above all a bug seen only in a deployed environment), a chore only when nothing the
owner or a user sees changes (rendered output, copy, a message, owner-visible script output) and no
pre-existing test assertion changes, milestone when it adds visible behavior however small or needs a
design, docs when only a doc is missing or wrong. A or B also recommends a
Priority (ticket template). Intake (below) asks them. An answer A to E writes its tag at the start of
the bullet (A or B adds `Priority: <p>` after it); F deletes the item. The item's pipeline then pulls
it: standalone and docs at the next `run`, debug at the next `next`, milestone at its stages 0 and 2.

**Follow-ups**: untagged items with the same `[follow-up <id>]` marker get one triage question
together, never one each: `<id> follow-ups: <k> items`, its body listing each item with its
recommendation, and options `A) Keep defects only | B) Triage each | C) Drop all`, recommending A
(C when no item is a defect). An item is a `defect` when it shows behavior that is wrong now: an
action that fails, is unsafe, or gives a wrong result, a crash, a race, or lost data; its
recommendation is then the tag the Triage rule gives (A, B, or C there). Every other item is a
`nit`: wording, logging, naming, two statements that disagree without changing behavior, pinning
output in a test, or a leftover that harms nothing. Answer A tags each defect with its
recommendation and deletes each nit; B removes the marker from each item, so each gets its own
triage question at the next intake; C deletes them all. One grouped question counts as one against
`$B free`. With `triage.auto: true`, a group with no nit is tagged without asking, and a group with a
nit is still asked.

With `REPO.md` `triage.auto: true`, tag each untagged item with the recommendation instead of
asking, and log `triage: <item> -> <tag> (auto)`. A drop recommendation is still asked, and so is
every item the milestone discovery scanner filed untagged (it adds scope; `discovery.autoFile`
decides those).

**Intake**: in a pass that holds the manager lock, intake runs exactly once, at the point the list
below gives for its mode, over every untagged item in the backlog, not only items filed this pass; a
mode the list does not place it in (`babysit`, a named `debug` or `retro`) does none. With `triage.auto`, tag each item it may tag; otherwise,
with `questionBoard` true, file one triage question per item not already on the board, at most
`$B free` of them (all when it prints `none`), bugs first, then by recommended Priority, then
oldest first (research `frame` drafts them together, one launch for the batch). The rest stay
untagged in BACKLOG.md and are counted as queued; a later pass files them as answers free slots.
With neither, an interactive session asks
them in chat and a drive pass leaves them. Intake never waits on an answer. Where it runs:

- `run` (picked or named): at step 0, after reconcile (0.1 to 0.5), so an item whose ticket just
  merged or that has a row is not asked again.
- `discover` (picked or named): at `${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md` step 4, after the
  scanners filed their items, so the new items reach the board the same pass.
- `merge` picked by `next`: after its reconcile (Mode: `merge` step 2), once; the `then:` mode it
  goes on with runs none.
- `milestone <id>`, `debug`, or `retro` picked by `next`: right after the lock, before the mode's own
  steps, except a drive's terminal `retro` (next bullet). Named `milestone <id>`: at stage
  `0 criteria` when it starts a milestone, and otherwise never. Named `debug` or `retro`: never.
- A drive's terminal pick that holds the drive lock (`retro` at milestone close, a `new milestone`
  stop): before the drive ends. For the terminal `retro` with open-PR pass candidates (Mode:
  `drive`, Open-PR pass), that is after the pass's reconcile, once. A pick that takes no lock
  (`next`'s "no active milestone" stop, a drive's `no milestone` terminal) does none.

A pick other than `run` gets intake only, not `run`'s reconcile, with two exceptions, each running
`run`'s reconcile first, then intake once: a drive's terminal `retro` with open-PR pass candidates,
and `merge` (Mode: `merge`). A
pass whose pick changes mid-pass (`milestone M1 -> run`) still does intake once, and milestone stage 0
files no second question for an item that intake already filed or tagged in this pass.

A pass that does intake and keeps a run log appends one line per pass, even when no item was
untagged: `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>, queued <q>` (items, except
that a follow-up group's question counts once in `filed` and `asked`),
where `left` counts items whose question is already on the board and items a drive pass leaves
because neither `triage.auto` nor `questionBoard` applies, and `queued` counts items held back for
lack of free slots; and one `triage:` line per item, `triage: <item> -> <tag>
(auto)` for a tag or `triage: <item> -> Q<n> filed` for a question.

## Talking to the user

Gloss every ticket id on first mention in a message: "PRJ-004 (add the retry budget)". Between waves,
say in a line or two what launched and what came back. The run log, not the chat, is the record.

### Run log

`run`, `drive`, `babysit`, and `merge` (outside a drive pass, Mode: `merge`) keep a log at `$PROJECT_DIR/reports/run-$(date +%Y%m%d-%H%M%S).md`. At the
start of the mode, resume the most recently modified run log (`ls -t reports/run-*.md | head -1`) if
it has no `ended` line (a `/clear` mid-drive); otherwise
create one with a no-clobber redirect (`( set -C; : > "$LOG" )`), so a session that starts in the same
second never writes into another session's log. When the name is taken, add a two-digit counter suffix
(`run-<time>_01.md`, then `_02`), which sorts after the plain name and before the next second's. The log's
first lines are the mode, `questionBoard: <true|false>` from `PROJECT.md`, and the
starting status of every live row (`graph.sh list status`). Before any owner question, check that line:
it survives `/clear` and context compaction. Append with `printf '%s ...\n' "$(date +%H:%M)" >> "$LOG"`, one line per event, as it happens. Every
time in the log, and in its name, comes from `date` (local time) in the command that writes it, never
from memory:

```text
14:02 SGS-004 review: REQUEST_CHANGES -> rework (dice cap off by one; missing reroll test)
14:31 SGS-004 acceptance-test: PASS -> tested
14:50 batch SGS-004,SGS-009 tech-lead: opened #18, #19
15:05 needs-you: #19 click Fight! with 10/0/5 vs 0/10/5 on the preview
15:06 issue: auto mode blocked checkout.sh scratch; review returned BLOCKER
```

Log every gate return and status change, every owner question or decision you need (`needs-you:`,
with its `Q<n>` when it is on the board), a context cap stop (`cap:`, Files),
and every problem with the factory itself (`issue:`): a blocked command, a workaround, an agent that
could not do its job, leftovers on disk. Not issue lines: a failed `checkout.sh remove`
(deferred cleanup, common.md Checkouts) and a `.git/config.lock` error that a retry clears; log
one only when the retry fails. When the mode ends, append `ended <HH:MM> <terminal
condition>` at the step Final summary gives.

### Final summary

When `run`, `drive`, `babysit`, or `merge` (outside a drive pass) returns to the user, end the
mode in this order, so the state every
step writes is in the commit:

1. The closing board check (Question board).
2. `stale-body.sh sweep` (Stale PR body, Batch gate).
3. Build the message from the run log, not from memory, so it covers every pass of the session.
4. In a drive pass with `questionBoard` true, first make the `retro-gather.sh handoff` calls (Mode:
   `drive`, Handoffs), then file the handoff items for the message's Needs you list, skipping any
   the closing board check routed or `$B list` shows open. Log `needs-you: Q<n> <question>` for each, then amend the message to name each filed item's
   `Q<n>`. Other modes, and `questionBoard` false, skip this step. A filing that fails is logged as
   an `issue:` line before `ended`, the message gets the Factory issues bullet as for a failed commit
   below, and the item stays under Needs you without a `Q<n>`.
5. Append `ended <HH:MM> <terminal condition>`, the last line of the log.
6. Commit the state dir (Commits) and push the state branch when `pushState` is true.
7. `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" release $PROJECT_DIR`.
8. Return the message to the user.

If the commit at step 6 fails, add the failure to the message already built: a Needs you item and a
Factory issues bullet. The `issue:` line it appends to the log is the one allowed exception to `ended`
being the last line.

Use these sections in the message, in this order, and omit a section that would be empty, except Needs you:

1. **Headline**: one sentence on where things stand and whether the user is needed.
2. **Needs you**: numbered, most urgent first. Each item names the PR or task, the decision or action,
   and where to do it. With nothing open, write "Nothing." A stale-body `needs-you:` line is listed
   only while `stale-body.sh open` prints it, after that sweep. For Auto-merge
   decline lines (`not auto-merged:`), each PR's latest one across every run log of the project is
   listed, once, and only while the PR is open, judged after the session's last reconcile with no new
   `gh` call:
   - not open: its task row is `integrated`, whatever any run log says; or a run log holds, later than
     that decline line (further down the same log, or in a log whose name sorts after it), a `resolved: PR #<n> <file> (merged)` or
     `resolved: PR #<n> <file> (closed)` line for the PR. No other log line counts as a merge or close
     record.
   - open: any other case, including a row still `in_review` or `awaiting_merge`, a reopened PR
     whose latest decline line is later than its `(closed)` line, and a PR closed unmerged with no
     such line.
     `checkpoint.json` `openPRs` decides neither way.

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
with a message naming what changed, and push the state branch when `pushState` is true. Never put a PR number in a commit message.
A `squash` or `merge` auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge).

If the state commit fails with `Read-only file system` and `$FACTORY_DIR/.git` is a file, the state
dir is an old-style worktree the sandbox cannot commit to. Do not retry or work around it: log an
`issue:` line, and put under Needs you the command that converts it
(`/code-factory:upgrade`; in a sandbox, its conversion runs once from a normal shell). The
state stays uncommitted on disk until then.

## Owner questions

Before asking the owner anything, sort each question:

- **Decision**: the answer depends on facts someone could look up or test (a data source, a library,
  a behavior, a tradeoff between designs).
- **Confirmation**: approval or taste (mark a criterion done, prune a section, a name). It needs no
  facts gathered; on the board it is still drafted for the owner (below).

When `REPO.md` `questionResearch` is not `none`, launch one `code-factory:research` agent per decision
question, all in parallel, and wait for them before the single ask. Pass the question, why it is
asked, the ticket or milestone it blocks, the depth, and a report path. Right before the launches,
take the paths for each ticket or milestone id from one call,
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report <ticket id or milestone id> research <launches>`,
`<launches>` the number of research agents you launch for that id. It prints that many paths
(`$PROJECT_DIR/reports/<ticket id or milestone id>-research-<n>.md`, consecutive `n`); give the k-th
path to the k-th research launch, so no two research agents write to one path. A failed call stops
every launch of that set, as in Files.

| `questionResearch` | research agent | model | effort |
|--------------------|----------------|-------|--------|
| none | none; ask with what you already know | | |
| low | depth `low`: repo and project files, no web | haiku | low |
| medium | depth `medium`: adds web search and fetch | sonnet | medium |
| high | depth `high`: adds extended search and scratch experiments | opus | high |

A missing field means `none`. Skip research on a question a gate report already researched with
evidence (a spec-gate proposed fix, a designer's options). Ask each decision question with the
researcher's options and recommendation, marked as the recommendation, and the report path. The
owner still decides; never act on a recommendation unasked. Log each launch as
`research: <question> (<level>)`.

With `questionBoard` true, a research agent drafts every board item but repro items (the debugger
drafts those): a decision at the `questionResearch` depth, and at depth `frame` (sonnet, effort
medium) a confirmation, a decision when the level is `none`, and a question a gate report already
researched. `frame` gathers nothing; it writes the item so the owner can answer it from a phone.
Pass the source the owner would otherwise have to open: the design's options, the triage table, the
retro proposal, the criteria. File each drafted item as written, splits included.

The board is the default channel for owner questions (Question board). Only when `questionBoard` is
false, or in a milestone design stage under `designQuestions: chat` (pipelines/milestone.md, Design
stages in chat), and the owner is present (an interactive session, not a `claude -p` pass), ask with
`AskUserQuestion`, as a series of polls: up to 4 questions per call, one per question, in urgency
order. Each question stands alone: the task or milestone it blocks, why it is asked, and the research
report path. Each option is a short label with its tradeoff as the description; the recommended
option goes first with ` (Recommended)` on its label. A question with no enumerable options (a name,
a number, free text) goes in chat instead. Route answers per Owner answers.

### Question board

When `PROJECT.md` `questionBoard` is true, every owner question, decision or confirmation, in every
mode but `retro` and the milestone design stages under `designQuestions: chat`, goes through `$PROJECT_DIR/QUESTIONS.md`, which the Discord bot mirrors to the owner's phone.
A poll stalls the session until answered, vanishes with it, and needs the owner at the terminal; a
board item survives `/clear`, reaches the owner anywhere, and keeps its research beside it. Edit it only through the board script; if it is
missing, copy `${CLAUDE_PLUGIN_ROOT}/templates/QUESTIONS.md` there and put the project title in its
heading.

```bash
B="python3 ${CLAUDE_PLUGIN_ROOT}/bot/board.py $PROJECT_DIR/QUESTIONS.md"
printf '%s\n' "<why it is asked>" "- <finding, with numbers>" |
  $B add question="<one line>" kind=decision blocks=<ids> \
    options="A) <option>: <tradeoff> | B) <option>: <tradeoff>" \
    recommendation="<letter>: <why>" research=reports/<file>.md
```

- **Bot**: at the start of every mode but `status`, run
  `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start --respect-manual $PROJECT_DIR/QUESTIONS.md`. It starts the
  bot, or leaves it running when it already serves this board with the current `bot/` code (a changed
  board set or a committed `bot/` change restarts it), and waits for it to log in. When `PROJECT.md`
  sets `questionBot: manual`, it prints a skip line and exits 0: the owner runs the bot, and the skip
  is success (no `issue:`, nothing under Needs you). It also leaves a running `question-bot.sh start --only`
  bot alone: when that bot serves another board, it registers this one and prints a `skipped:` line
  that names the served board, exits 0, and is success likewise (the board's items post from the next start without `--only` once the owner
  ends the `--only` run with a plain `start` or `stop`). When its output holds a `normal-shell:` line (exit
  4: the bot runs as a systemd service this session cannot reach), put the command after that line
  under Needs you, to run from a shell outside Claude Code (Mode `drive`, Handoffs files it), and log
  no `issue:`. A `needs-you:` line (exit 5: the service is installed but not enabled, and the bot it runs
  no longer matches, so start cannot restart it) is handled the same way: the command after it, `systemctl --user enable --now`
  the unit, goes under Needs you for a shell outside Claude Code, no `issue:` is logged, and Handoffs
  files it once, skipping one `$B list` already shows open for the same action. On any other
  failure, log an `issue:` with its message and keep filing on the board; the bot posts the items once
  it runs. Under Needs you put the setup (`${CLAUDE_PLUGIN_ROOT}/docs/guide.md`, Answering questions from Discord) when settings
  are missing, or, when the bot cannot log in (a sandboxed session without a proxy, or whose
  allowlist lacks the Discord hosts; `${CLAUDE_PLUGIN_ROOT}/docs/guide.md`, Answering questions from Discord), the start command
  to run from a normal shell:
  `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start $PROJECT_DIR/QUESTIONS.md`.
- **Cap**: `PROJECT.md` `maxOpenQuestions` (none or 0: no cap) bounds the items open at once, so
  the owner never faces more than that many. `board.py` enforces it: an `add` past the cap is stored
  `queued` (listed as `queued`, not posted; stderr says so) and opens, by `priority` then age, as
  answers and deletes free slots. A `handoff` or `repro` item always opens: it blocks work only the
  owner can unblock. A queued item is filed: the work it blocks waits as for an open one, and the
  pass goes on with everything else. Stages that raise several questions at once size them to the
  free slots, `$B free` (a number, or `none`): backlog intake, discovery, and each milestone stage
  (their sections say how), so the queue holds an overflow, not a flood. Pass `priority=high` on an
  item that blocks a task already in the gates, `low` on one nothing waits on.
- **Filing**: file each owner question with `$B add` after its research, never as a poll. File the
  research agent's drafted items as written. A `repro` item (the debug pipeline)
  asks the owner to take a step only they can and send back what they saw; its body is the
  debugger's numbered steps. Each item stands alone on a phone
  (the template's rules). Add the report's link: call
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py" state "$FACTORY_DIR" $PROJECT_DIR/reports/<file>.md`
  (absolute, not the `research=` form) in its own Bash call. On exit 0 append the URL to the drafted
  `links=`, deduped, last, dropped at the Links rule's limit; on exit 3 file without it (usual: the
  report is unpushed). Pass `links=` to `$B add`; if that `add` fails, file
  it once more without `links=` and log an `issue:`. Skip a question `$B list` already shows open or queued for the same task
  or milestone. Log `needs-you: Q<n> <question>`, and name each new `Q<n>` with its question in one
  chat line, so an owner at the terminal can answer there too. When routing an owner answer files a
  follow-up question to the owner, add it with `followup=<id of the answered item>` before you
  `$B delete` the answered item: the bot posts it in that item's Discord thread and keeps the thread
  open. The bot reconciles on every board write, so a delete it reconciles first closes the thread and
  the follow-up gets a new one.
- **`run`, `drive`, `babysit`, `merge`**: never stop for a question. The tasks it blocks wait; keep working
  on everything else. A pass whose remaining work all waits on the board, open or queued, is
  drained; list each open `Q<n>` under Needs you, and the queued count in one line.
- **`milestone`**: file every question of the step at once, finish the work that
  does not depend on them, then return to the user with the open `Q<n>` list and stop (inside a
  `drive`, end the pass instead; see Mode: `drive`). The next
  turn, or the next run of the mode, picks up the answers with `$B list`. Never sleep or loop waiting
  on the board.
- **Chat answers**: when the owner answers an open item in chat, record it with
  `printf '%s\n' "<answer>" | $B answer <id> chat`, then route and delete it like a board answer.
- **Closing board check**: the start-of-mode `$B list` is not enough. After the mode's last step
  and as the first step of the Final summary order (also when a `drive once` pass or a `milestone` step
  ends on open questions), run `$B list` again and route every item answered since, as below. An answer that
  arrives while you hold the lock starts no pass of its own, so an item you skip here waits. If one
  unblocks work, do that work before ending; never report an item open that the list shows answered.
- **At the start of every mode, and of every turn that resumes one**, `$B list`. For each `answered` item, `$B get <id>`, route the answer
  per Owner answers, then `$B delete <id>`, which closes its thread unless a follow-up filed with
  `followup=<id>` took it over (Filing). Log `answer: Q<n> -> <where it
  went>`.
- Delete an open item that no longer applies (its task was discarded or the question was answered
  another way).

## Owner answers

Every answer lives in exactly one place, so files stay small and agents never read two versions:

- **A `repro` item**: goes to the next debug pass of the bug it blocks (the debug pipeline), with the
  `Attached:` paths in its answer.
- **A skipped owner task** (a repro or live check answered skip): the work it blocked proceeds. Add
  the unverified check to BACKLOG.md as an owner check, and for a bug set its RCA Status to
  `waiting` with the skip noted.
- **A backlog triage item**: routed per Backlog intake.
- **Affects one ticket**: re-spec that ticket with the answer (`code-factory:ticket`, re-spec mode, on
  the model Risk and model choice gives a re-spec). The
  ticket author folds it into Scope and Acceptance criteria and deletes the question. Never paste an
  answer into a ticket's Open questions section and leave the body as it was. When the ticket is
  `needs_spec`, first run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" gaps <id>`:
  - It prints a path: that spec-gate report's `## Spec gaps` are not folded in yet. Pass those gaps
    together with the answer in the one re-spec launch, so one re-spec closes both (model per Risk and
    model choice: an answer plus only `[mechanical]` gaps runs on `sonnet`). Gaps tagged `[owner]` that
    the answer does not cover stay open questions.
  - It prints nothing: re-spec with the answer only.
  - It exits non-zero: the gap list is unknown. Log an `issue:` naming the ticket and the exit, and
    run no re-spec of that ticket on this pass, answer included.
- **Affects a contract or seam**: relaunch `code-factory:designer` with the change (in a milestone
  design stage under `designQuestions: chat`, revise the design in the session instead), then re-spec every
  ticket that uses a changed contract or behavior rule.
- **Affects the whole project**: one line in PROJECT.md `## Decisions`, then re-spec the tickets it
  changes. Only a rule that spans components and that no design doc states goes there; never a ticket
  key, PR number, contract field, or record of what happened. `run` step 0 (Retire) prunes the section.

When the answers touch several tickets, collect them all first, then launch the re-specs together,
then the spec check (Gate order).

Hold re-specs while a designer pass is running or another is queued. Once the last one returns,
re-spec each affected ticket once with every change since its last re-spec, so no ticket is
rewritten once per designer pass. Never message a running agent to change its task; let it finish
and re-spec.

Do not append notes sections to tickets. A non-blocking gate note that changes what the implementer
does on this ticket goes in through a re-spec; one outside the ticket's scope goes to BACKLOG.md
(Backlog intake); any other is dropped.

## Graph

Row schema and statuses are in the TASK-GRAPH.md header. Edit rows only with the graph script, never
with sed or ad hoc scripts:

Each is its own call, `bash "${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh" "$PROJECT_DIR/TASK-GRAPH.md" <subcommand> ...`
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
- `graph.sh` refuses a `|` in any value. A row written by hand (ARCHIVE.md, MILESTONES.md, or a repaired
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
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.sh" check <task checkout> <base> <every implementer report of the ticket>`
(Plugin script calls). A nonzero exit continues the implementer once with SendMessage, giving the
printed lines and saying to fix only the record; review runs after that whatever the result, since it
repeats the check.

**Spec check**: spec-gate runs on `standard` and `high` tickets. A `low` ticket was checked
against spec-gate's list by its own ticket agent, so it passes when
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh" "$PROJECT_DIR"`, then
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" --spec <code repo path> origin/<baseBranch> <ticket file>`
exits 0: log `spec check <id>: lint clean (<risk>)`. Lint errors go back to the same ticket agent as a
format fix (Re-spec route), which is not a re-spec round.

`bounced` means the task could not start as given. A missing dependency sends it back to `spec_ready`
until the dependency allows it; a task too large for one chunk, or with ambiguous scope, goes the
Re-spec route.

acceptance-test is skipped, and the task goes straight from `reviewed` to `tested`, when any of these
hold. Log the skip and its reason.

- the task is `low` risk (which already rules out a public-surface change);
- the ticket is a Chore (review checks that behavior and test assertions are unchanged);
- `REPO.md` `acceptanceHarness` and `commands.acceptance` are both empty;
- the diff changes only docs or comments;
- the diff changes only unit test files, at any risk; the suite's run of them is the evidence;
- the task builds or changes the acceptance harness itself; its own run of the harness, checked in
  review, is the evidence.

Never skip it, at any risk, when the diff adds or edits an acceptance spec (a test file where
`acceptanceHarness` says they live) or the ticket's criteria call for one: the implementer runs only
its own spec files, and acceptance-test covers the criteria they leave uncovered and reruns them
with the touched component's existing specs, so a skipped one leaves those unverified. Launch it on
those specs with its frontmatter model (`REPO.md` `models` may override).

### Checkouts

Every checkout is a standalone clone under `$FACTORY_DIR/<worktreeRoot>/`, made and removed only by
`bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh` (common.md Checkouts). Ticket branches move between
checkouts by local fetch and stay off origin until tech-lead pushes them.

Never launch a code-factory agent with `isolation: worktree`. Its sandbox limits writes to that
worktree, so the agent cannot write its report to `$PROJECT_DIR/reports/` or make its checkout under
the state dir.

Task checkouts are at `<branch>`: implementer and docs make them with `checkout.sh task`, and
acceptance-test, simplify, and rework reuse them; the manager runs `checkout.sh task` on them too, to
sync open-PR tasks (Batch gate steps 1 and 4); the debugger's `debug/<id>` is one too. Scratch
checkouts are made with `checkout.sh scratch` (`<batch>` is `<first id>-<last id>`, as in batch
report names):

| agent | name | ref | task branches listed |
|-------|------|-----|----------------------|
| review | `review-<branch>` | `<branch>` | `<branch>`, plus its dependency branch when stacked |
| suite | `suite-<batch>` | the top-of-stack SHA | the top branch |
| tech-lead | `tech-lead-<batch>` | the top branch | every branch in the batch, plus each base-only branch below it (Batch gate step 1) |
| rebase (and `rebase.sh`, which makes and removes the same scratch before any agent launch, Rebases) | `rebase-<bottom branch>` | `origin/<bottom branch>` | none |
| babysitter | `babysit-pr-<n>` | `origin/<head>` | none |
| ticket | `ticket-<id>` | `origin/<baseBranch>`, or the dependency branch | each not-integrated dependency branch |
| spec-gate | `spec-<id>`, only when a file read is not enough | as ticket | as ticket |
| debugger, designer, planner, research, discovery (lint drift; none with no project) | `debug-<id>`, `design-<milestone>`, `plan-<milestone>`, `research-<id>`, `discovery-lint` | `origin/<baseBranch>` | none |
| implementer (Bug regression check, only when a regression test runs; none for a prose-only Bug) | `regress-<id>` | `<base>` | the dependency branch when stacked |

Each agent removes its scratch after its report. When an agent returns, remove any scratch it left
by its name from the table:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh remove "$PROJECT_DIR" <name>
```

A non-zero exit leaves the path as it is; note it in the `cleanup:` line and never delete it by
other means. Exit 1 is deferred cleanup; exit 2 is a refused target (an untagged clone, a dir
holding checkouts, a non-directory, or a path inside another checkout); exit 5 is the legacy handoff below. Never remove a task's
implementer checkout this way; simplify and rework still use it.

`debug/<id>` branches belong to the debug pipeline. `clean` keeps their checkouts (`debug branch`);
when you delete the branch (debug pipeline, Confirmed), remove its checkout with
`checkout.sh remove "$PROJECT_DIR" debug/<id>`. Never stack on a debug branch, and never let
tech-lead or babysit act on it.

At the start of `run`, `drive`, `babysit`, and `merge` outside a drive pass (Mode: `merge`), under
the lock and before any agent launches, run
`bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh clean "$PROJECT_DIR"`. It removes this project's
scratch checkouts and in-progress creates left by an interrupted pass, and task checkouts whose rows
are all retired. Log its output as one `cleanup:` line, not an `issue:`. Every `kept <path>
(<reason>)` line goes in that `cleanup:` line whatever the reason (`live row`, `debug branch`,
`no graph row`, `legacy worktree`, `no checkout tag`, `remove failed`), and you never remove a kept
path by other means. `remove failed` is deferred cleanup; `legacy worktree` is the legacy handoff
below. When the code repo holds stale `.git/worktrees` admin dirs, `clean` also prints a `cleanup:`
line with their count and the `git -C <code repo> worktree prune` command; it prints it on every
pass until the owner runs that from a normal shell, so put it in the same `cleanup:` log line. No step
removes `.claude/worktrees` entries or runs `git worktree prune`.

Legacy handoff: a `checkout.sh` exit 5, a `clean` `legacy worktree` line, or a `normal-shell:` line
from migration 005 means a task worktree from before checkouts were clones is still on disk. Put
under Needs you (a `kind=handoff` item with the board) both fixes: `/code-factory:upgrade`, and,
when `stateVersion` is already 5 (a worktree `convert` skipped), the migration's `cleanup:` step
followed by a rerun of `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh convert "$FACTORY_DIR"` from a
normal shell. An upgrade alone has nothing left to do in that case.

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

### Rework in place

For a defect in the same unit of work:

1. Append `## Rework N - <date> (<gate>)` to the ticket: Findings with `file:line`, and a Required-fixes
   checklist. N is the count of the ticket's Rework sections + 1, not `reworkCount`; `<gate>` is one
   of review, acceptance-test, suite, tech-lead, babysit, owner, rebase. Update top-of-ticket Scope
   and Acceptance to the corrected end state, tagging changed criteria `(rework N)`. Then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" <ticket>` and fix what it reports.
   Record the gate that bounced it and the branch tip each earlier gate passed. Required fixes hold
   only the gate's blocking findings; its non-blocking notes are routed as in Owner answers, never into the rework.
   For a review, acceptance-test, or suite bounce, the Required-fixes checklist is the report's
   `## Required fixes` items copied verbatim under the Rework's `### Required fixes`; for a suite
   FAIL, only the items of that task's `### <task id>` group, without the group heading. Each
   `criterion: <n>: <text>` line in a copied item replaces Acceptance criteria item n in place, and
   each `criterion: new: <text>` line appends a criterion, both tagged `(rework N)`. Every other
   gate (tech-lead via an owner answer, babysit, owner, rebase) builds the checklist from its
   findings as above.
2. Set `rework` (`graph.sh` refuses it until step 1's Rework section, with an unticked Required-fixes item,
   is appended), bump `reworkCount` (not for the two kinds below), relaunch the implementer on the
   same branch. The base-behind route (Rebases) only sets the status here and launches nothing: its
   implementer (or docs agent) runs at the next gate step, `run` step 2 of the same pass when the pass
   reaches it.
3. After the implementer, the rework re-enters at review. The gate that bounced the task runs in full,
   except after a text-only rework.
   Every gate that had already passed the task runs in delta mode: pass it the tip it passed, and it
   checks only the change since then.

A Rework section the pass driver (`run-pass.py`) wrote has a `Source: reports/<file>; passed tips:
<gate>=<sha>, ...|none; bounced tip: <sha>` line and `### Required fixes` with the report's items, and
no Findings; the driver already rewrote each changed Acceptance criteria item in place (or appended
it), tagged `(rework N)`, and left Scope alone. Add no Findings to it, and do not redo its Acceptance
criteria edits. Its `Source:` line is step 1's record of the gate that bounced the task (the
heading's gate), the tips earlier gates passed, and the tip it bounced (the delta base after a
text-only rework). A Rework the manager writes keeps step 1 as it stands.

Two kinds of rework leave `reworkCount` alone; the heading suffix marks them:

- **Text-only**, `## Rework N - <date> (<gate>, text)`: every blocking finding is marked `(text)`
  (for review, `text-only: yes` in its verdict block). Copy each replacement text into Required
  fixes. Afterwards review runs in delta mode from the tip it
  bounced, and acceptance-test is skipped unless a changed line is user-facing text a test asserts.
- **Rebase**, `## Rework N - <date> (rebase)`: caused only by rebasing onto a sibling (a merge
  conflict, or a test made stale by the sibling's change, with no defect in this task's own diff), or
  by a base-behind conflict the rebase agent aborted on a PR of any milestone (Rebases). A branch
  with an open PR that only fell behind the base or a sibling goes through Rebases first. On a branch
  with an open PR this kind is only a new commit on top of `origin/<branch>` as it stands, which
  tech-lead's plain update push carries: a fix for a test the sibling's change made stale, or, for the
  aborted base-behind conflict, a merge of `origin/<baseBranch>` into the branch, run by the
  implementer or, for a Docs ticket, the docs agent. They never rebase or force-push a branch with an
  open PR. A branch with no open PR may still be rebased in its rework. Only `rebase.sh` and the
  rebase agent force-push.

Cut a new ticket only for a distinct unit of work: another component, or a fix large enough to be its
own chunk.

### Re-spec route

Send a task to `needs_spec` instead of rework when any of these hold:

- a gate (tech-lead included) returns `verdict: NEEDS_SPEC`, acceptance-test returns
  `verdict: SPEC_GAP` (any failure classified spec-gap), or the suite's `fail:` line for the task
  is `spec-gap`; the findings are the report's `## Spec gaps` lines (for the suite, that task's
  failures in its failure list, of every class);
- the implementer reports `verdict: needs_spec`;
- `reworkCount` reaches `respecThreshold` and two reworks cite the same criterion or come from two
  different gates;
- the owner changes the design.

Then re-spec it with the findings, on the model Risk and model choice gives (a re-spec that follows an owner answer carries what Owner answers,
Affects one ticket, says). Log every ticket launch as `ticket <id>: agent <agent id> (<model>)`. When
this session launched the ticket agent that last wrote or re-specced this ticket, and the re-spec's
model (Risk and model choice) is that agent's model, continue it with SendMessage, saying it is a
re-spec and giving the findings: it already holds the code and docs it read. Otherwise (another
model, or no such agent in this session, as in each new drive-loop pass) launch `code-factory:ticket`
in re-spec mode. Gaps tagged `[owner]` go to the user
as specific questions, and the task waits. Open questions marked `designer` go to one designer pass
(holding re-specs as in Owner answers), and the ticket is re-specced again with its answers before
the spec check. For a Bug ticket (the Type in the ticket file as the re-spec left it), each time the
ticket agent returns a re-spec report, whether it was continued with SendMessage or relaunched, file each `## Proposed docs item` in it as
`pipelines/standalone.md` `## ticket` says. After re-spec, run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" <ticket>`; on errors, send them back to the same
ticket agent (SendMessage, or a relaunch with only the lint output) as a format fix, which is not a
new re-spec round and does not count toward any threshold. Then run the spec check again (Gate
order); on a pass, set
`rework` (existing branch; the ticket's `## Re-spec N` section satisfies `graph.sh`) or `spec_ready`
(no branch yet).

### Cap

A rework that would push `reworkCount` above `reworkCap` becomes a human-stop, and so does a task's
third `(rebase)` rework. When a task hits a cap, recommend a retro (in a drive pass, under Needs you).

### Risk and model choice

Every ticket carries `Risk: low | standard | high` (set by the ticket agent; `ticket-lint.py --spec` checks it against `criticalPaths`, and spec-gate checks `standard` and `high` ones). Before
each launch, confirm it: any `strongModelTriggers` item or applying `criticalPaths` entry (a listed symbol's behavior or
signature changes) makes it `high`
regardless of what the ticket says. Copy the risk into the graph's `risk` column. Unsure means the
higher tier.

| agent | low | standard | high |
|-------|-----|----------|------|
| implementer | sonnet | sonnet | opus |
| review | sonnet | opus | opus |
| tech-lead | sonnet (reduced check) | sonnet | opus |
| ticket | sonnet (new; re-spec when every finding in the launch is a decided owner answer, a design change, a tech-lead test case, or a spec-gate gap tagged `[mechanical]`), opus (re-spec when the launch holds anything else: an untagged or `[owner]` gap, rework evidence, any other gate finding) | same | same |

tech-lead's column is the batch risk: the highest confirmed risk among batch members, base-only
branches not counted, as `scripts/batch-risk.sh` prints it (Batch gate step 1).

Pass the model in the launch. research (Owner questions) and tech-lead (Batch gate) also take a
model from you; every other agent uses the model in its own frontmatter. A rework
re-evaluates risk against the bounce reason: a correctness or invariant bounce on a `sonnet`
implementation relaunches on `opus`. A delta review after a text-only rework runs on `sonnet` at any
risk.

`REPO.md` `models` overrides all of this per repo. `review: sonnet` sets every review launch, at
every risk; `review: {high: opus}` sets only the listed tiers. It wins over the table, the
frontmatter, the `questionResearch` model, and the rework and delta rules above, for the agents and
tiers it lists (agent names without the `code-factory:` prefix, `simplify` for the simplify pass). Risk still
decides which gates run; only the model changes. Log every choice, with `(REPO.md models)` when an
override set it.

## Lean

A trailing `lean` on `next`, `run`, or `drive` (so `drive once lean`, and `drive-loop.sh --lean`)
runs a low-cost pass: it works only on `low` risk tickets, and within them runs only the steps whose
model, resolved as Risk and model choice says (`REPO.md` `models` included), is `sonnet` or
`haiku`. It never lowers a model to make a step cheap: a step that resolves to `opus` is deferred,
and its work waits, unchanged, for a pass without `lean`.

- **Picks**: `next` step 2 runs `next.sh "$PROJECT_DIR" lean`. It defers a milestone record, an RCA,
  and a `(debug)` item (its `why:` names each), so a lean pass never runs the designer, planner,
  debugger, or retro, and never starts a milestone. Where the plain form prints `continue`, it
  prints `pick: drained` only when no answered board item, no open PR (`checkpoint.json`
  `openPRs`), and no untagged backlog item while the board has a free slot remains; otherwise it
  prints `pick: run` (`why:` names what remains), so reconcile, answer routing, and triage still
  run. Lean takes the merge rule too, since reconcile launches at most the rebase agent, which a lean
  pass defers when its model resolves to `opus` (Rows), and Auto-merge launches no model agent:
  while a candidate fires it prints `pick: merge` (Mode: `merge`) in place of either, with
  `then: run` or `then: drained`, so it never prints `pick: drained` then. `drained` ends the pass as Drained (Mode: `drive`); in a `drive` it is terminal, and
  `drive-loop.sh --lean` starts no session on it.
- **Rows**: only rows whose confirmed risk (after the `strongModelTriggers` and `criticalPaths`
  check) is `low` enter a gate; every other row keeps its status. Reconcile (`run` step 0) still runs
  over every row and PR. Its agent launches are the Rebases rebase agent's, from the reconcile caller
  (`run` step 0.2) and the base-behind caller (step 0.5). A lean pass makes the base-behind caller's
  launch for any row when that agent's model resolves to `sonnet` or `haiku`; when it resolves to
  `opus` the launch is deferred (logged as in Report) and the call's `behind:` line gets result `deferred`,
  so the next pass without `lean` calls the PR again at the same base tip. A non-`low` row that
  reconcile sets to `rework` (a `(rebase)` rework, Rebases) keeps that status and waits for a full
  pass.
- **Tickets**: backlog intake and the ticket stage run (a new ticket is `sonnet`). A ticket that
  comes out `standard` or `high` stays `draft` for a full pass. A re-spec on `opus` is deferred.
- **Gates on a low row**: the lint spec check, implementer, review, suite, babysitter, and rebase run on
  their usual models; acceptance-test skips `low` risk and simplify runs only on `high`; tech-lead runs on
  `sonnet`, since a lean batch holds only `low` rows (Batch gate step 4). A rework that would
  relaunch on `opus` (a correctness or invariant bounce) is deferred and the row stays `rework`. A
  `tested` low row whose batch would need a row lean does not take waits.
- **Owner questions**: research runs only when its model is `sonnet` or `haiku`; otherwise the
  question goes out at depth `frame`.
- **Report**: log each deferral as `lean: deferred <id or pick> <step> (<model>)`, and list them
  under Needs you as **Deferred (lean)**, so the owner knows what waits for a full pass.

## Mode: `next`

The default: the next stage of whichever pipeline has work. It ends with no work done only when no
pipeline has any.

1. **Active milestone**: `checkpoint.json` `milestone.id` when set; otherwise the first milestone in
   `MILESTONES.md` with an exit criterion not `done`; otherwise the last milestone. When
   `MILESTONES.md` has no milestone section (or is missing), there is none: skip every milestone pick
   below.
2. **Pick the mode**, first match, and say it in one line ("next: M2 -> run"). Start from the
   script, which applies the rules below through the merge one from the state files (a
   `needs_spec` row whose latest `reports/<id>-ticket-<n>.md` is newer than its latest
   `<id>-spec-gate-<n>.md`, a higher `n` on the counter an id's reports share (Files), was
   re-specced and is gate-eligible):

   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR"
   ```

   In a lean pass, run it with a trailing `lean` (Lean); its `drained` pick ends the pass drained.
   Its `pick:` is the mode unless it is `continue`; then go on from "No active milestone". Never
   pick from a previous run log or summary, and never override a `pick:` other than `continue`:
   a pass that drains past a `forced: yes` pick has skipped work, and `drive-loop.sh` reruns it.
   Log `pick: <mode> (next.sh: <why>)`. When `why:` names a stale checkpoint milestone record,
   delete `checkpoint.json` `milestone` and commit the state. The rules:
   - `checkpoint.json` `milestone` at a stage `0 criteria` to `4 questions` step: `milestone <id>`,
     resuming there. It is blocked while every `waiting` board item is open, or, in a drive-loop
     pass under `designQuestions: chat`, while its stage is before `3 tickets` and its **design**
     handoff is open: the rules below pick first; with nothing able to move, `pick: wait` (or
     `merge`, `then: wait`). Take no lock, say the project waits on the owner (naming the items),
     and stop; in a drive this is the Drained end. A `next` holding its `next` lock for an
     auto-upgrade runs `lock.sh release` first.
   - A `reports/*-rca.md` has Status `investigating`, or `waiting` on board items now answered:
     `debug <id>`.
   - A `(debug)` item in `BACKLOG.md`: `debug <item>`, for the first one.
   - `discovery.sh due $FACTORY_DIR` exits 0: `discover` (pipelines/discovery.md). In a
     drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) `next.sh` skips this rule, since
     `drive-loop.sh` runs due scanners at its start; an interactive `next` and a single-session
     `drive` keep it.
   - A `(standalone bug)`, `(standalone chore)`, or `(docs)` item in `BACKLOG.md`, a standalone row
     (`milestone=none`) in a gate-eligible status, or a pending `tested` standalone batch: `run`.
   - With `autoMerge.maxMergeRisk` set, a `next.sh candidates` row (any milestone) whose PR's
     latest decline line (Auto-merge, Decline line) can change on a
     retry: `checks-pending`, `merge-failed`, or `stack`, or `risk`, `gate`, `stale-body`, or
     `checks-failed` carrying a head that is not the recorded `openPRs.<PR>.headSha`, or whose PR no run log names
     in a decline or `resolved:` line at all (`unconsidered`: a pass ended before Auto-merge judged
     it) (`scripts/next.sh` header): `merge` (Mode: `merge`), `forced: no`, `why:` naming each such
     PR. It comes after the forced `run` picks above and before every other pick the script makes
     (its header lists them), so ready rows waiting on unmerged PRs never starve the merge that frees them; the script prints a fourth line,
     `then: <pick>`, the pick the same state gives without this rule. Mode `merge` goes on with it.
   - No active milestone: take no lock, say so, point the owner at `/code-factory:manage <new slug>` or
     adding a milestone to `MILESTONES.md`, and stop. A `next` that took its `next` lock for an
     auto-upgrade (Load state) runs `lock.sh release` before it stops.
   - **Retro trigger**: call, on its own (Plugin script calls), once per pass:

     ```bash
     bash "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh" trigger "$PROJECT_DIR"
     ```

     It decides both `retro` branches below, including which milestone each checks, from the state
     files and the state branch's history, never from dates (its header is the contract). Exit 0
     prints one line: `retro: yes <m> opening <reason>`, `retro: yes <m> closing <reason>`, or
     `retro: no <reason>`; log it. A non-zero exit (1 undecided, 2 usage) or a denied call stops the
     pass like "No active milestone" does, with the script's message (or the denied call, Plugin
     script calls, Denied call) under Needs you; it never falls through to the rules below or to
     **Next milestone**.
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
   - Otherwise: `run` (its reconcile records merges and rebases `in_review` PRs of any milestone behind the base; a
     declined PR whose decline can change on a retry is retried by the `merge` rule above; the
     drained report names what waits on a human: open PRs, `ops`/`evidence` criteria, board items). When every criterion of the last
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
run `design-ahead.sh adopt` (milestone.md, Design ahead, Adopting it), which may give a later stage.
Stage `project` runs only for a new slug (New project).

## Mode: `design-ahead [<id>]`

Design the milestone after the one in delivery while the manager delivers it: milestone.md, Design
ahead. Interactive only.

## Mode: `run`

After the Driver handoff (Load state), one pass over every gate, in this order, launching each gate's
eligible tasks in parallel:

0. Reconcile, so the ready set reflects PRs merged since the last pass:
   1. **Tickets to rows**: add a `draft` row for any ticket without one.
   2. **Merges**: `git fetch --no-auto-maintenance -q origin <baseBranch>`. If the base tip equals
      `checkpoint.json` `lastBaseSha`, no PR can have merged; only check for un-drafted PRs with one `gh pr list` call.
      Otherwise one batched `gh pr list --json number,state,isDraft,mergedAt,headRefName,baseRefName,mergeStateStatus`
      for the tracked PRs. Merged → `integrated` and remove its `openPRs` entry (`headSha`, `rerunTally`) from
      `checkpoint.json` (first keeping `headSha` as the old tip for the reconcile Rebases call below), then apply the ticket's `On merge` items and retire lessons (On merge).
      A row that turns `integrated` in this pass, including one merged by hand on GitHub, whose PR has
      open PRs above it: run Rebases, the reconcile caller. A row already `integrated` before the pass
      gets no call. Auto-merge's reconcile of a PR it merged (Auto-merge exit 0) makes no reconcile call either, since its own Auto-merge caller rebases the PRs above.
      For each PR the read reports merged, also run
      `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" clean "$PROJECT_DIR" <n>`, which removes
      a merge-body file an interrupted Auto-merge left. A non-zero `clean` exit logs an `issue:` line
      naming the path it printed and changes no reconcile outcome.
      When the merged diff adds or changes a design doc or an API schema (such as `openapi.json`),
      delete each PROJECT.md `## Decisions` line it now states. Human review signal (`humanReviewSignal`) → `awaiting_merge`.
      Where the repo's REPO.md Conventions say the plugin runs from the main checkout, and a PR merged
      this pass changed a plugin directory, run
      `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" "$FACTORY_DIR" <baseBranch>` in place of the
      Conventions' "HEAD is not the new base tip" test. Its first word decides: `current` is nothing to
      do and no handoff; `pulled` is no handoff; `skipped` files (or extends) the single open handoff,
      which quotes the skip reason and asks the owner to pull. A `bot/` change still files or extends
      that handoff to restart the bot, naming it.
      A denied call or a nonzero exit is handled like `skipped`: the handoff follows Plugin script calls,
      Denied call, for a denied call, or quotes the script's message.
   3. **Retire**, only when the base tip moved: `graph.sh archive <id>` each `superseded` or `discarded` row whose successor is closed, and
      each `integrated` row that no live row depends on; the script refuses a row a live row depends on.
      Prune PROJECT.md `## Decisions`: delete each line a merged design doc or the milestone design now
      states, and each line that names an integrated or closed ticket or PR. List the deleted lines in
      the report.
   4. Update `checkpoint.json` (`lastBaseSha`, `openPRs`). When 0.2's batched read ran and reported
      `mergeStateStatus` `UNKNOWN` for an open PR whose row is `in_review` (any milestone)
      (GitHub has not recomputed it since the base moved), leave `lastBaseSha` at its previous value
      and still update `openPRs`: the next pass then sees the base as moved, makes the batched read
      again, and re-reads that PR's state. The 0.2 and 0.3 work that runs again is idempotent (merged
      rows are already `integrated` and untracked).
   5. **Behind PRs**, only when 0.2's batched read ran this pass: for each PR it reports open with
      `mergeStateStatus` `DIRTY` or `BEHIND` whose row is `in_review` (any milestone), run the
      Rebases base-behind caller. A PR whose babysitting started in this session and has not
      returned is skipped; that skip only removes a PR from the selection.
      This selection is a pre-filter: `rebase.sh` checks the row and the merge state itself. Log each
      call's result, once its outcome is known, as `behind: #<n> <call> <result> at <base tip>`
      (`<call>` and `<result>` as Rebases states them). A PR whose latest `behind:` line in the
      project's run logs (`reports/run-*.md`) has result `failed` at the current base tip is not
      called again, so a PR the call could not bring up to date is tried again only after the base
      moves again; a `pushed`, `aborted`, or `deferred` result never blocks a call. A line without a
      result field (written by an older pass) blocks when its exit is non-zero.
      After those calls return, for each PR the batched read reports open, one call at a time and with
      the same babysit-in-flight skip, run
      `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh" refresh <host>/<repo> <n> "$PROJECT_DIR" <baseBranch> <base tip>`
      (the tip 0.2 fetched), in the foreground with a Bash tool timeout of 600000 ms (the push path
      waits for the new head, so the default timeout can kill it before it records the head). Its
      header states which PRs it pushes a base merge into, its dedupe, and the head it records. It
      rewrites `checkpoint.json` (`openPRs.<n>.headSha`) itself, so re-read the file after each call
      returns and before your next write to it, never writing a copy read before the call. Exit 0 or 1: log each stdout line with your time prefix (nothing when it
      printed nothing). Exit 2 or any other exit: one `issue:` line quoting its stderr and no other
      call for that PR this pass. A denied call: as Auto-merge says for `merge.sh`.

   Then run backlog intake (Backlog intake), then the standalone
   pipeline's ticket stage (`${CLAUDE_PLUGIN_ROOT}/pipelines/standalone.md`) for every
   `(standalone bug)` and `(standalone chore)` item, and the docs pipeline's
   (`${CLAUDE_PLUGIN_ROOT}/pipelines/docs.md`) for every `(docs)` item, so their rows reach the spec check
   this pass. Standalone items run before docs items, and ticket agents for items that name the same
   file run one after another; those two pipeline files own the launch order.
1. the spec check (Gate order) on `draft` and re-specced `needs_spec` tasks.
2. implementer on the ready set (one per task, each in its own task checkout).
3. review on `needs_review`.
4. acceptance-test on `reviewed`.
5. Batch gate on any batch of `tested` tasks whose dependencies are each in the batch, `integrated`,
   or, for an update task, a base-only branch (Batch gate step 1), or on any `tested` task step 1
   would skip. Launch it as soon as such a batch
   exists, without waiting for other gates of the pass to return (in a drive pass, with the next
   foreground group, per the drive pass launch rule in Files); tasks that reach `tested` later form the next batch.

Route every return per the gate table. Then report and return to the user.

## Mode: `merge`

Retries Auto-merge for the open PRs `next.sh` names on `why:`. It runs only when
`next` step 2 picks it, so it is not a mode the user names (the argument hint does not list it).
Lock name `merge`.

**Log and close**: outside a drive pass (an interactive `next` that picks `merge`), Mode `merge`
keeps a run log (Run log: resume or create it at its start, with the mode line, `questionBoard`, and
the live row statuses), runs `checkout.sh clean` (Checkouts) under the lock before step 1, since the
base-behind caller creates task checkouts, and never stops for a question (Question board). It is
the session's mode until the session ends: the `then:` mode of step 4 runs inside it, in the same run
log and under the same lock (the acquire only updates the lock's mode name), and the session ends
once, in the Final summary order (closing board check, `stale-body.sh sweep`, the message from the
run log, `ended <HH:MM> <terminal condition>` with the condition the `then:` mode or the `wait` or
`drained` end gives, the state commit and push when `pushState` is true, `lock.sh release`, the
message). That order replaces the `then:` mode's own close; for `milestone <id>`, whose own close is
the closing board check and the release, the Final summary order already holds both. Inside a drive
pass, the drive's run log and lock hold: Mode `merge` opens no log, runs no `checkout.sh clean` (the
drive ran it at its start), and does not close; the drive pass ends as it does without it.

Steps, under phases `reconcile` and `open-pr #<n>`:

1. **Reconcile**: `run` step 0, 0.1 to 0.5, with one change: 0.2 always makes the batched
   `gh pr list --json number,state,isDraft,mergedAt,headRefName,mergeStateStatus` read, whether or
   not the base tip equals `lastBaseSha` (that read also covers the un-drafted check). 0.3 Retire
   still runs only when the base tip moved. 0.4's `UNKNOWN` rule is unchanged; when the base did not
   move, 0.4 leaves `lastBaseSha` as it is. 0.5 Behind PRs then runs every `merge` pass with its own
   selection unchanged: open, `DIRTY` or `BEHIND`, row `in_review` of any milestone (an
   `awaiting_merge` row is never rebased; `rebase.sh` refuses it), the babysit-in-flight skip, and
   the `behind:` dedupe at the current base tip (only a `failed` result blocks). A PR reading `UNKNOWN` is not rebased this pass.
   Mode `merge` adds no selection of its own. Then read the candidates (Open-PR pass).
2. **Intake** (Backlog intake), once.
3. **Retry**: Open-PR pass steps 2 to 5 (Mode: `drive`) over the PRs `why:` names that step 1's
   candidates hold, with that pass's evidence rules. Run no gate and launch no agent but the rebase
   agent where the Rebases base-behind or Auto-merge caller launches it. A
   `(rebase)` rework a caller sets is not run in this step: it waits for a later gate pass. Each
   decline is logged per Auto-merge (Decline line), with the PR's recorded head.
4. **Go on** with the pick `then:` names, as `next` step 3 would for it (the lock acquire only
   updates the mode name; in a drive the drive lock stays); `continue` goes on from "No active
   milestone". Reconcile and intake already ran this pass, so the mode reached does neither again: a
   `run` goes on from the ticket stage after step 0's intake, and a drive's terminal `retro` reached
   through `continue` runs its open-PR pass as that pass's step 2 says. `wait` and `drained` end the pass as they do from
   `next` (in a drive, the Drained end).

**Accepted cost**: a retryable decline that never clears (a check that never finishes, an unmerged
PR below, an `awaiting_merge` PR that stays `DIRTY`) logs no new line (repeat rule), so `merge` is
picked again at every pass start while it stands. When `then:` is `wait` or `drained`, that is one
unchanged session per loop start, and the loop ends after it (`forced: no`, Fresh-session loop);
when `then:` names other work, the pass goes on to it, and the retry adds one Auto-merge
consideration per such PR per pass (up to the `checks-evidence.sh` bound for `checks-pending`). A
final-class or `checks-failed` decline converges: its retry at a new head logs a line carrying that
head, and the PR stops firing. For a genuinely red PR, each base move costs one update-branch push
(`merge.sh refresh`, `run` step 0.5), one `checks-evidence.sh` wait, and the new `checks-failed`
line at that head (filed per Handoffs in a drive pass, as for a final class).

## Mode: `drive`

Repeat drive passes without returning until a terminal condition. If `babysit` is true, start babysitting (below) for each batch that opens or updates PRs (for a stack whose update push runs Rebases, through the Rebases babysitting step), without blocking on it, except in a pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass), where the CI wait runs in the foreground (Mode `babysit`); an interactive or single-session `drive`, and a `drive once` typed in an interactive session, do not set it and wait in the background. `drive once` runs a single pass and returns;
`drive-loop.sh` runs each pass that way, except a `run` pick under `REPO.md` `passDriver: script`
outside `--lean`, which the pass driver runs with no manager session (Fresh-session loop).

A **drive pass** is `next` step 2's pick, run as that mode with backlog intake once per pass (Backlog
intake, terminal picks included), unless the pipeline stage the pick
would run ends the drive: its `drive` column (Pipelines) says `interactive`, `board` while
`questionBoard` is false, or `chat` while `PROJECT.md` `designQuestions` is `chat` (milestone stages
`0 criteria` through `2b design questions`; terminal phase **design**, and Needs you names
`/code-factory:manage <slug> milestone <id>` to run in an interactive session, from a phone through
Remote Control if the owner wants; its handoff is filed with `blocks=<milestone id>`). That gives:

| pick | stage | drive |
|------|-------|-------|
| `run` | standalone ticket, delivery | runs |
| `merge` | open-PR retry (Mode: `merge`), then its `then:` pick's row | runs |
| `debug <id>` or `debug <item>` | debug open, pass | runs |
| `discover` | discover | runs; a `drive-loop.sh` pass never picks it (the loop runs due scanners at its start), while a single-session `drive` and a `drive once` outside the loop still do |
| `milestone <id>` resuming `checkpoint.json` `milestone` | its recorded stage | runs; `designQuestions: chat` at a stage before `3 tickets`: terminal: **design** |
| `milestone <id>` covering a `code` criterion of a milestone that already has graph rows | `1 design` or `2 plan` | runs; `designQuestions: chat`: terminal: **design** |
| `milestone <id>` for a milestone with no graph rows and no `checkpoint.json` record (starting it) | `0 criteria` (`board`) | `questionBoard` true: runs; false: terminal: **new milestone**; `designQuestions: chat`: terminal: **design** |
| `retro`, from either `next` step 2 `retro` branch (`retro-gather.sh trigger` printed `retro: yes <m> closing` or `retro: yes <m> opening`) | retro (`interactive`) | the open-PR pass (below), then terminal: **milestone close** |
| no milestone in `MILESTONES.md` | milestone `project` (`interactive`) | terminal: **no milestone** |

So a drive takes a milestone from its criteria through design, plan, tickets, and questions, then
through the gates, and stops when the milestone closes: the retro and its proposals stay with the
owner, because they change the engine and the repo profile. `retro` is terminal only for the
milestone pipeline: gate-eligible standalone, docs, and debug work still runs while a retro is
pending (`next` picks it as `run` or `debug` before `retro`), open PRs are
reconciled by every `run` and `merge` pick, every open PR by the open-PR pass, a declined PR whose decline can
change on a retry is retried by a `merge` pick before and after milestone close (each auto-merging
when `autoMerge.maxMergeRisk` is set), and the next milestone does not start while `retro-gather.sh
trigger` prints `retro: yes` (it prints `no` once `record` has moved `retro.sha` past every
integration of the milestone it checks). With `questionBoard` true and `designQuestions` not `chat`, a drive starts the next milestone itself: stage 0 files the
criteria confirmation, the pass drains, and the owner's
answer resumes it at design. With `questionBoard` false, it stops before a milestone starts. Inside a drive, `milestone` follows the drive
rules for questions (Question board): it files every question of its stage, records them in
`milestone.waiting`, and the pass ends instead of returning to the user. A step whose `waiting`
items are all still open changes nothing, so it drains the pass. Log each pick as
`pick: <mode> (<why>)`; a terminal pick ends the drive through the Final summary order, whose `ended`
line carries the terminal phase, and the final summary's Needs you names the mode the owner runs next (`milestone <id>` or `retro`).

Terminal conditions:

- **Terminal phase**: a pick the table marks terminal.
- **Human-stop**: tech-lead `verdict: NEEDS_HUMAN_REVIEW`, a cap hit, an owner question (filed instead when
  `questionBoard` is true, see Question board), a BLOCKER, a missing
  prerequisite, or any design ambiguity. In the final summary's Needs you, give the task, findings,
  what was tried, and what the human must decide. Leave the graph accurate.
- **Drained**: no task is in a gate-eligible status, no batch is pending, and no merge candidate is
  left for this pass to retry (a firing candidate is work a pass can do: `next` picks `merge`, which
  retries it before the pass drains). The final summary adds
  blocked tasks with reasons and milestone coverage. A drained graph with uncovered milestone
  criteria is not done: say under Needs you which criteria need tickets (`milestone <id>`) or human
  action.
- **Context cap**: the pass ended at a context cap checkpoint over the cap (Files), with
  `ended <HH:MM> context cap`. It is not a human-stop, unlike a rework cap hit (Cap), and files no
  handoff of its own; other Needs you items of the pass still follow Handoffs.

A pass with no state change and no eligible work is drained. Never loop on an unchanged graph.

**Handoffs**: a headless pass's Needs you lands only in the drive log, which the owner on a phone
never sees. So in a drive pass with `questionBoard` true, everything under Needs you that the board
does not already carry is filed as a `kind=handoff` item, at the step Final summary gives for it,
or, for a required upgrade left pending or a failed first `state-version.sh` call while loading
state, at once before the pass stops (Load state): a terminal pick (the retro at milestone close, a
new project), a required `/code-factory:upgrade` (naming what stopped the auto-upgrade, Load state
Fallback), a failed first `state-version.sh` call (Plugin script calls, Denied call, or the script's message, Load
state), a debug escalation, a cap's retro recommendation, a missing prerequisite, a `normal-shell:`
or cleanup command, and terminal phase **design**: its item names the full command with the slug
(`/code-factory:manage <slug> milestone <id>`), an interactive session in the code repo as where to
run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design
conversation, whose polls are answered in that session, as what waits on it. The item names the exact command and where to run it (a terminal in the code repo, or a
shell outside Claude Code), what waits on it, and what proceeds without it; options
`A) Done | B) Not now`. It carries `links=` (the Links rule): the PR it names (`link.py pr`) and the ticket or report it asks about (`link.py state`), when they exist; a pure command handoff has none. An Auto-merge decline is filed only when the session's own run log holds its
`not auto-merged:` line (Auto-merge, Decline line), whichever pass of the session logged it; a
decline listed under Needs you only from a line an earlier session's run log holds is not part of
"everything under Needs you" here. A decline is filed only at Final summary step 4, so a single-session `drive` files one its first pass logged at the end. Skip one `$B list` already shows
open for the same action. On an answer, or once its condition clears (`stateVersion` is current),
delete it; for a retro handoff the condition is the exception below.

The retro handoff (a terminal `retro` pick) is filed with `blocks=<m>` and `retro=<m>`, `<m>` the
milestone token of the trigger's `retro: yes` line. At Final summary step 4, before filing, call for
each `handoff` item `$B list` shows, each call on its own (Plugin script calls):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh" handoff "$PROJECT_DIR" <item id>
```

and act on its line and nothing else: `handoff: clear <item id>: ... deleted` means the script deleted
the item; `handoff: keep <item id>: ...` leaves it (an answered item, an item without a `retro` field,
any other handoff, always gets `keep`; an answered one routes as an answer). Until the owner answers it,
the script is the only deleter of a retro handoff: never `$B delete` it from this paragraph or as an item that no longer applies (Question board), and
never take the retro having run, or a `retro.lastRun` existing, as its condition clearing. An owner
answer on it still routes, and the answered item is then deleted, as any answer is (Question board). A
non-zero exit or a
denied call stops the pass: no further call is made, the script's message (or the denied call, Plugin
script calls, Denied call) goes under Needs you, and the Final summary order goes on with the filing.

### Open-PR pass

A drive pass (single-session `drive`, `drive once`, and so each `drive-loop.sh` pass) whose `next`
step 2 pick is `retro`, from either `retro` branch, runs this pass under the drive lock the pick
holds, then ends on **milestone close**. An interactive `next` that picks `retro` does not: it runs
the retro in the session, and the owner's next `next` or `run` reconciles. Outside milestone close,
Mode `merge` runs steps 2 to 5 of this pass for the PRs `next.sh` names, so a declined PR whose
decline can change on a retry does not wait for a retro.

Candidates are the PRs `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" candidates`
prints (any milestone). With none, the pass is intake, then the end on **milestone close**. With
one or more, in order, under phases `reconcile` and `open-pr #<n>`, over the list read once after
step 1 (Mode `merge` step 1's, through Mode `merge`) and before any merge, so a PR a merge of this
pass frees waits for a later pass. `openPRs` gives only a candidate's recorded head:

With `REPO.md` `autoMerge.maxMergeRisk` empty, nothing could qualify under Auto-merge, so the pass runs
only steps 1, 6, and 7. It skips steps 2 to 5: no `checks-evidence.sh` or `ci-wait.sh` call, and no
`needs-you: #<n> not auto-merged` line or handoff item.

1. **Reconcile**: `run` step 0, 0.1 to 0.5, exactly as `run` does it, over every tracked PR. A
   milestone PR found merged is recorded as in any `run`; that starts no milestone stage and runs no
   gate. A `(rebase)` rework that reconcile's base-behind caller sets (Rebases) is not run here: its
   implementer or docs agent waits for a later pass that runs gates.
2. **Skip in-flight babysitting**: within a single-session `drive`, a candidate whose babysitting
   started earlier in this session and has not returned its verdict is skipped, with
   `open-pr: #<n> skipped (babysit in flight)` logged; babysit's own GREEN merges it under
   Auto-merge (a babysitter GREEN only after its `checks-evidence.sh` call exits 0 with
   `requireChecks` true, Mode `babysit`, On GREEN). A pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass) is a new session, so it skips none.
   When the pass reached this `retro` through Mode `merge` (`then: continue`), it starts here, after
   the reconcile and intake Mode `merge` ran, and skips steps 2 to 5 for every PR Mode `merge` step 3
   considered this pass, logging `open-pr: #<n> skipped (merge considered)`, so no PR gets a second
   Auto-merge consideration or a second `checks-evidence.sh` wait in one pass; every other candidate
   still gets them, and step 6 does not run again.
3. **Auto-merge** (`maxMergeRisk` set) each other candidate still open, under the unchanged Auto-merge
   conditions, reading the evidence for a PR opened in an earlier pass from:
   - merge risk: the tech-lead merge risk in the PR body;
   - gates and human-stops: the row's status, the ticket, and the project's run logs
     (`reports/run-*.md`), with open stale-body `needs-you:` lines as `stale-body.sh open` prints them and
     decline lines never open (Auto-merge, Decline line);
   - stale body: the Stale PR body check point Auto-merge already includes;
   - stack: holds for every candidate (each `dependsOn` row is `integrated`); `merge.sh run`
     refuses a PR not based on `baseBranch`;
   - checks, with `requireChecks` true: decided only by this call, once per candidate, in the
     foreground with the Bash tool timeout above its 5-minute bound (6 minutes):
     `bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR"`,
     with the recorded head from `openPRs.<PR>.headSha` (`""` when none). The script judges the PR's
     current head on GitHub, accepts a logged babysit GREEN only at that head when it equals the
     recorded head, and otherwise runs `ci-wait.sh` under the bound, whatever `babysit` is. Exit 0
     meets the condition. With `autoMerge.requiredChecks` set, exit 0 also means every required
     check was present on the head and passed, a logged GREEN does not shortcut it, and a required
     check still absent or pending at the bound is exit 124. Every other exit (1 no current head or a
     failed or missing check, 124 checks or a required check still pending or absent at the bound, any
     other a failed or missing check) means the PR does not qualify this pass, and a later pass checks
     it again. Exit 5 is the config exit (`autoMerge.requiredChecks` unreadable or malformed), not a CI
     failure: log an `issue:` naming the value as an owner mistake to fix in REPO.md, and add a handoff
     item (Needs you outside a drive pass); the PR does not qualify. Its one output line is the detail
     of the step 5 decline reason; on exit 0, the SHA after `qualified at` in that line is the merge
     pin (Auto-merge, Head pin).

     With `requireChecks` false the pass does not call the script, and the pin is the recorded head
     (Auto-merge, Head pin).

   Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass.
4. **Merged**: a candidate that merges is reconciled per `run` step 0 (Merges): its row turns
   `integrated`, its `openPRs` entry is removed, and its `On merge` items are applied. Open PRs above
   it get Rebases' Auto-merge caller (its rebase-agent launches and abort rules; a `(rebase)` rework
   waits for a gate pass) and are not waited on, judged, or merged this pass.
5. **Not qualified**: a candidate that does not qualify, or whose `merge.sh run` declines it, is
   logged and listed per Auto-merge (Decline line), and keeps the state Auto-merge gives it; with
   `questionBoard` true it becomes a handoff item only where Handoffs says so. The drive still ends
   on **milestone close**.
6. **Intake**: Backlog intake, once, after the reconcile.
7. **End**: the pick is not re-evaluated after the reconcile, even when 0.1 added a row. The pass
   ends on **milestone close** through the same Final summary order (its handoff filing, `ended` line,
   commit, and release) and retro handoff as a pass with no candidate. The next milestone still does
   not start while `retro-gather.sh trigger` prints `retro: yes`, and the retro still never runs
   inside a drive pass.

### Fresh-session loop

`drive` keeps one session, so its context grows pass by pass. `scripts/drive-loop.sh <PROJECT_DIR>`
(`--lean` for `drive once lean` passes, Lean)
instead runs each pass as a new headless `drive once` session (`claude -p`, Sonnet by default), since all
state lives in files, except under the pass driver below. It stops after a pass that changes none of the graph, the board, BACKLOG.md,
`discovery.json`, the tickets, the RCAs (`reports/*-rca.md`), the stale-body files
(`reports/pr-*-stale-body-*.md`), and `checkpoint.json` `milestone`, at a cap of
20 passes, and logs each pass's session, cost, running cost total, context peak, and headline, then the
loop total, to `reports/drive-<time>.md`, which opens with a `board:` line (the board's next question id and path when the loop started, or `none`). A pass that changes nothing while `scripts/next.sh`, run before it,
printed `forced: yes` does not end the loop: it skipped work it could see, so the loop runs it again,
and stops with exit 1 after a second such pass. When `scripts/next.sh` prints `pick: wait`, or
`pick: drained` in a `--lean` loop, the loop ends before that pass and starts no session. While a
merge candidate fires, `next.sh` prints `pick: merge` (`forced: no`) in place of `wait` or `drained`,
so the loop runs that pass; a retry that declines again with no new line changes nothing, and the
loop ends after it (Mode: `merge`, Accepted cost). Before its
first pass the loop runs the due discovery scanners once, in one `/code-factory:manage <slug>
discover` session under the manager lock and the repo's discovery lock (a flock in the per-user
state dir shared by every project of the repo); it skips them when another loop of the repo holds
that lock, and its passes never pick `discover`. That session is not a pass: it logs a
`discovery:` line, adds its cost to the loop total, and counts toward no pass cap or retry; when it
does not load the plugin the loop stops with exit 1 and runs no pass. When code-factory is not installed, it loads its own plugin with `--plugin-dir`.
A pass loads only code-factory and Claude Code's builtin plugins: no MCP servers (claude.ai
connectors included) and every other enabled plugin disabled; the loop logs an `issue:` line when the
session's `init` event still lists another plugin (builtins aside) or an MCP server. The loop exports
its context cap (`CODE_FACTORY_DRIVE_CONTEXT_CAP`, default `400000`, `0` off) and the stream path to
the pass, which checks them at its Context cap checkpoints. A pass that ended
there (terminal condition **context cap**) gets a `cap:` line and counts as changed, so the next pass
resumes it; two such passes in a row that change no state stop the loop with exit 1. A failed pass (CLI error,
error result, or `/code-factory:manage` not loaded) never counts as unchanged: it is retried once, and
a second failure, a missing plugin, or a pass whose final result text holds `ERR_PROXY_TUNNEL` (the
sandbox proxy refused the model API; the stop line names `allow.sh --with-network`) stops the loop
with exit 1. Only one loop
runs per project. Each pass, and the discovery session, runs with `CODE_FACTORY_DRIVE_PASS=1`, so the session's `lock.sh release` leaves
the loop's lock in place. Use it with `questionBoard: true`, so a question waits on the board instead of
ending the loop. With `driveOnAnswer: true` too, the question bot starts the loop when the owner
answers, and for each such project when the bot starts. It waits a minute so answers sent together
share a pass. An answer that arrives while a loop runs queues one more pass, including one that arrives as the loop ends.
A loop ends before its next pass when an interactive session is waiting for the lock (`acquire --wait`).

**Pass driver** (`REPO.md` `passDriver: script`; the default `session` runs every pass as a `drive
once` session): a pass of a loop without `--lean` whose `next.sh` pick is `run` runs
`${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py` with no manager session. It walks the fast path of the
gates (spec check, implementer, review, acceptance-test, and a Batch gate of one new row that does not
stack), each agent its own headless session, and hands everything else to `reports/driver-handoff.md`.
The loop logs one `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` line per agent session,
then, unless the driver exits 10, the pass line with `session=driver`; it judges `changed` by its own fingerprint of the state, not
the driver's output. A driver exit 10 (needs-manager: its prescan found work off the fast path, or it
wrote the handoff file) starts a `drive once` session in the same pass number, which routes the
handoff at load (Driver handoff). A driver `reason: usage-limit` result takes the loop's usage-limit
wait; any other error is a failed pass. Every other pick, every `--lean` pass, and loop-start
discovery run sessions.

Keep every stage a pipeline marks `interactive` (a new project, retro), and, without the
board, starting a milestone in an interactive session; they need judgment the routing table does
not cover. A drive runs an open milestone's steps: the designer and planner bring
their own models, and every owner decision waits on the board. Do not put `model:` on this command to save cost: a model
switch re-reads the whole conversation with no cache hits. `/loop` reuses one session, so it does not
help either.

## Batch gate

1. **Batch**: `tested` tasks whose dependencies are each satisfied (below), either all
   standalone tasks or all of one milestone (Graph rules).
   **Sync** first, before anything below decides new, update, or skipped: for every `tested`
   candidate whose row has an open PR, bottom-up through each stack, run
   `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh task "$PROJECT_DIR" <branch>`. It brings the
   branch onto an `origin/<branch>` that a rebase cascade or a babysitter fix moved: a fast-forward,
   a reset when the branch tip is the `origin/<branch>` the checkout held before the call fetched (no
   commit since that fetch, so a rebase `rebase.sh` or the rebase agent pushed is taken as is), a
   reset when every local-only commit is patch-identical to one on origin, or a rebase of the
   local-only commits onto it (commits patch-identical to one on origin are dropped). The rebase runs
   only when the script's replay guard passes: the checkout held an `origin/<branch>` before the call
   fetched, the branch descends from it, and every local-only commit is above it. Otherwise the call
   exits 4 with nothing moved, as for a squash-merged lower branch whose individual commits the
   checkout still holds, or a branch rewritten locally (a rebase) while `origin/<branch>` stayed put;
   when this call's fetch did not move `origin/<branch>`, the stop's message says so and names both
   possible causes: a local rewrite, or an earlier call that fetched an origin move and stopped before
   reconciling. Before each call, take the task's pre-call record, and run the own-commit check
   right after the call, before the next task's sync, as `references/common.md` Checkouts defines
   them (the pre-call tip is the pre-sync tip). Everything below decides on
   the post-sync tips: a task whose tip now equals its PR's recorded head (every local commit
   dropped as patch-identical to one on origin) is skipped by the skip rule, and a changed tip is recorded as the
   row's branch tip. After a sync moves a tip only tests re-run (the suite, step 3); no review or
   acceptance-test re-runs, and a sync that changed the task's own commits is a human-stop instead.
   A non-zero exit (exit 4 on a replay the guard stopped or a rebase that conflicted, or any other) stops that task only, not the
   batch: it stays `tested`, leaves the batch, nothing is pushed for it, and the script's message
   goes under Needs you (filed on the board when `questionBoard` is true). Every candidate that
   depends on it, directly or through another candidate, is not synced and leaves the batch this
   pass, staying `tested`.
   **Own-commit check** additions: besides the generic skips, skip the check when the post-sync tip
   equals the PR's recorded head. Equal lists keep the task in the batch. A failed check is a
   human-stop: the task stays `tested`, leaves the batch, nothing is pushed for it, and it goes under
   Needs you naming the branch and that the sync changed its own commits; its dependents leave the
   batch as for a stopped sync.
   A task whose row has no PR joins as
   **new**. A task whose row has an open PR joins as an **update** when its branch tip
   (`git -C <task checkout> rev-parse <branch>`) differs from that PR's recorded head (below), and is
   **skipped** when the two are equal and its dependencies allow it (below).
   A dependency is satisfied when it is in the batch or `integrated`. For an update task only, it is
   also satisfied as a **base-only** branch when all of these hold: its row is `in_review` or
   `awaiting_merge` with an open PR; its branch tip equals that PR's recorded head, filled first
   when absent (Recorded PR head); and none of its own dependencies is in the batch, so it sits
   below every batch member and does not move in this run. A new task whose dependency is neither in the batch nor
   `integrated` stays unbatched, also when that dependency is `in_review` or `awaiting_merge`: it
   waits until the dependency is `integrated`, and its PR then bases on the base branch. The Graph
   rule for `spec_ready` to `ready` is unchanged. Any other dependency leaves the task unbatched
   this pass: another status (`rework`, `in_progress`, `needs_review`, `blocked`, ...), or an
   `in_review` or `awaiting_merge` row whose tip differs from its recorded head.
   A base-only branch is not a batch member: it is not simplified, nothing is rebased onto it, it is
   not suite-tested on its own, not pushed, gets no PR created or edited, is not re-marked new or
   update, is not recorded as pushed, and is not counted in the batch name `<first id>-<last id>`
   or the risk list.
   A task with an open PR and its tip equal to that PR's recorded head is skipped when each of its
   dependencies is `integrated`, a candidate, or `in_review` or `awaiting_merge` with an open PR
   whose recorded head equals the dependency's branch tip. A **candidate**, for the skip decision
   only, is any `tested` task of the same standalone or milestone group, whether it ends up a batch
   member, skipped, or unbatched. Unlike the base-only rule, the skipped task need not be an update.
   Batch membership keeps the rule above; the candidate wording does not apply to it.
   A same-head task with any other dependency stays `tested` and unbatched.
   Decide skips bottom-up: set a skipped task `in_review` at once, before checking the dependencies
   of the tasks above it, so they see an `in_review` dependency with an unchanged tip (base-only for
   an update, the skip rule for a same-head task). Its open PR already has this code: no agent runs
   and nothing is pushed for it, and its PR and recorded `headSha` stay as they are. It leaves the
   batch: it is not passed to simplify, suite, or tech-lead, and the status change starts no
   babysitter. When every `tested` task of the group is skipped, the Batch gate ends after the
   status changes: no simplify, suite, tech-lead, or auto-merge runs.
   **Risk**: once the members are settled, run
   `bash "${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh" <branch> <risk> [<branch> <risk> ...]` with
   every member bottom-up and its confirmed risk (the graph's `risk` column after the Risk and model
   choice check), and record its output for steps 2 and 4. It prints `risk:`, `tech-lead:`,
   `simplify:`, and one `member: <branch> <trim|skip>` line per member. Pass its `tech-lead:`,
   `simplify:`, and `member:` lines through unchanged (step 2's skipped-trim rule still applies on
   top of the `member:` lines); make no risk decision of your own beyond the
   fallback below. A stderr warning (an unknown risk word, which the script counts as `high`) is
   logged as one `issue:` line, and its stdout is still used. Fallback, only for a non-zero exit
   (exit 2, a malformed call) or a denied call: log one `issue:` line and treat every member as
   `high`: `simplify: run`, every member `trim` apart from skipped trims, and tech-lead on `opus`, so
   a failure never weakens a gate.
2. **Simplify**: on `simplify: none` (step 1 Risk), launch no simplify agent and run no proof
   check; go to step 3. On `run`, one general-purpose agent (model `sonnet`) for the whole batch, with the task
   checkouts (`$FACTORY_DIR/<worktreeRoot>/<branch>`) bottom-up. Brief: first read
   `${CLAUDE_PLUGIN_ROOT}/references/common.md` and load what its table lists for simplify (style
   sources and LESSONS.md), then invoke the `/simplify` skill with the Skill tool in each task
   checkout it trims, in order (reviewing the diff by hand is not a substitute; quality only, never undoing a style-source or LESSONS rule, and never deleting or merging a sentence in `agents/`, `commands/`, `pipelines/`, or `references/` that states a rule, an exception, or a pointer to one, since a copy in another reader's file is that reader's only statement of it, plus the comment bar from
   common.md), run only unit tests, never browser or end-to-end tests, commit the trim to that task branch, then
   rebase the next branch up onto the new tip before moving on, in this order: record the upper
   branch's fork point, the SHA that `git -C <upper checkout> merge-base <lower branch> <upper branch>`
   prints (not `rev-parse <lower branch>`: a `checkout.sh task` rerun for the upper task re-fetches
   the lower branch there, so its ref may already be the new tip), run
   `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh fetch "$PROJECT_DIR" <upper checkout> <lower branch>`,
   then `git -C <upper checkout> rebase --onto <lower branch> <fork point SHA> <upper branch>` with
   that SHA written out (a shell variable does not survive from one command to the next).
   The brief names each batch member that has an update task above it in the batch, directly or
   through other members (step 1 decides update). Simplify does not run `/simplify` in those, so
   their tips do not move, and its report lists each as a skipped trim. Every other member follows
   the rest of this step, including an update task with no member above it or only new tasks above
   it. The rebase then rewrites only new tasks' branches, and an update task's own trim is a commit
   on its tip, which still descends from `origin/<branch>`, so tech-lead's plain push of it is a
   fast-forward.
   The rebase drops an upper commit whose change is already on the lower branch (such as a copy of
   a lower rework). When `git rebase --onto` exits non-zero, run
   `git -C <upper checkout> rebase --abort`, confirm the checkout's HEAD is back on the upper branch
   at its pre-rebase tip, simplify no further branch, and report the upper branch and the commit that
   did not apply.
   A non-zero exit from simplify's `checkout.sh fetch` calls stops the batch and is reported with its
   message (a step 1 sync that exits non-zero stops only its task and dependents). A non-zero
   `git rebase --onto` reported by simplify stops the batch the same way: its tasks stay `tested`,
   nothing is pushed, and the cause goes under Needs you (filed on the board when `questionBoard`
   is true). Simplify pushes nothing, for new and update tasks alike. It trims only `trim` members (step 1
   Risk); the brief names each `skip` member as not trimmed, and it is still rebased onto a moved
   member below it as above. A base-only branch is not in the
   brief: it is not simplified, and the member above it is simplified with nothing to rebase onto.
   Record the new tips. The brief names the report, the path
   `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report batch-<first id>-<last id> simplify`
   prints (a failed call stops the simplify launch, as in Files), with the verbatim report line
   above, since a general-purpose agent does not follow common.md's report rules unprompted. The
   brief also requires one proof line per trimmed member in that report,
   `simplify-proof: <branch> <kind> <value>`, where `<kind>` is `skill` (the value quotes a line of
   the skill's output), `commit` (the value is the trim commit's SHA on that branch), or `no-change`
   (the value is a sentence naming `/simplify` and saying it changed nothing).
   **Proof check**: after each simplify run, the first and the relaunch, record each member's tip as
   it stands as the row's branch tip, on every path below, so each row's branch tip matches its
   checkout; the trim commits stay on the branches and nothing resets them. Then run the check on
   that run's report, each member bottom-up as `<branch> <task checkout> trim|skip` (`skip` for a
   skipped trim or a `skip` member):
   - First-run call: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.sh" first <report> <branch> <checkout> <trim|skip> ...` with every batch member.
   - Relaunch call: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.sh" relaunch <report> <branch> <checkout> <trim|skip> ...` with only the printed range's members, `trim` for each `rerun` line and `skip` for each `rebase` line.
   - Exit 0, pass: continue to step 3 suite.
   - Exit 3, relaunch: run no suite, record the tips, log an `issue:`, and relaunch simplify once over the printed range with the relaunch call.
   - Exit 4, stop: record the tips and run no suite; every batch task stays `tested`, nothing is pushed, and the cause goes under Needs you naming each `missing` member.
   - Exit 2 or any other non-zero exit, error: do what stop does, with the script's message as the cause.

   A batch already stopped by a failed simplify `git rebase --onto` or `checkout.sh fetch` (above, in
   the first run or the relaunch) runs no proof check and no relaunch: stop wins over the `relaunch`
   the script would return on that run's report. Record the tips as above; every batch task stays
   `tested`, nothing is pushed, and the cause goes under Needs you.

   The relaunch is one simplify agent as above, with its own report at a new path from the same
   `next.sh report` call. Its brief names the members that run `/simplify` again (the `rerun` lines)
   and says earlier trim commits stay on their branches: it runs on top of them and reverts nothing.
   Every other member in the range (the `rebase` lines) is only rebased onto the new tip below it,
   bottom-up, with the fork point and rebase steps above; members below the range are not touched.
   Skipped trims, `skip` members, and base-only branches keep the rules above, and a failed
   `checkout.sh fetch` or rebase in the relaunch stops the batch as above. A cause under Needs you
   is filed on the board when `questionBoard` is true. The script returns pass or stop on the
   relaunch run, never a second relaunch.
3. **Suite** (after the proof check passes): `code-factory:suite` on the top-of-stack SHA, which contains any base-only branch.
   `verdict: PASS` → step 4. On `verdict: FAIL`, route each `fail: <task id> <class>` line: stale-test or
   impl-defect → rework that task (its `### <task id>` group of `## Required fixes`); spec-gap →
   `needs_spec`; environmental → rerun the suite once, then log an `issue:` and put it under Needs
   you. `verdict: BLOCKER` → `blocked`. No PRs on a red suite.
   `environment: mismatch` goes under Needs you with the install command from the report's
   Environment; it does not block the batch.
4. **Tech-lead**: first **re-check** each update task, bottom-up: take a fresh pre-call record
   (as in step 1), then run `checkout.sh task "$PROJECT_DIR" <branch>` again. A
   **move** is an `updated` output line, or a printed tip that differs from the tip the suite ran on
   for that branch. No move: launch tech-lead. When the only moved task is the top of the batch's
   stack and its own-commit check (against this pre-call record) passes, re-run the suite once on the
   new top-of-stack SHA (results route as step 3), then launch tech-lead. These are human-stops (the
   tasks stay `tested`, nothing is pushed, the cause goes under Needs you): a moved task with batch
   members above it (they no longer sit on its tip); a moved task whose own-commit check fails; a
   non-zero exit, reported with the script's message (exit 4 included: a branch rewritten locally
   while `origin/<branch>` stayed put stops here on the replay guard, whose message says this call's
   fetch did not move origin and names a local rewrite as a cause; simplify's step 2 rebase rewrites
   no update task's branch). The suite re-runs at most
   once per Batch gate;
   the re-check is not repeated after that re-run, and a later move surfaces as tech-lead's
   non-fast-forward human-stop.
   Then exactly one `code-factory:tech-lead` with the batch as `<first id>-<last id>` (its
   scratch is `tech-lead-<first id>-<last id>`), the task-to-branch-to-base list with each task
   marked new or update (an update with its PR number) and each base-only branch below them marked
   `**base** (open PR #<n>, not pushed)`, and each batch member's risk. A standalone task's base
   entry is `baseBranch`, never another task's branch; `pr.sh create` refuses a stacked one. Launch it on the step 1
   `tech-lead:` model, after any `REPO.md` `models` override (it runs its reduced check when every
   member is `low`). The word and each PR's head come from the report's verdict block: one
   `pr: <task id> <number> <head sha> new|update` line per PR it pushed. The branches it pushed
   (Record origin's tip) and each update's body state (Stale PR body) come from the report text
   above the block. `verdict: OPENED` (no
   blockers) → record each `pr:` line's head (never a base-only branch, which is not pushed) as its PR's `headSha` (below), first keeping the value it replaces as the old tip Rebases passes, record a PR on the row only for
   `new` lines, and set `in_review`. Then, per stack: when an update push moved a branch that has
   open PRs above it outside the batch, rebase them (Rebases, the tech-lead update push caller) and
   make no babysitting start here; the Rebases babysitting step makes the stack's start, with the
   stack's pushed PRs first in its walk list. Otherwise, if `babysit` is true, start babysitting once
   per stack, at the lowest PR the run pushed (new or update), on its pushed head; Mode `babysit`
   walks up from there, so CI is awaited on each pushed head above it (in a pass run with
   `CODE_FACTORY_DRIVE_PASS=1`, in the foreground, as Mode `babysit` states). `verdict: NEEDS_HUMAN_REVIEW` for blockers
   or hotspots found before pushing (no `pr:` lines) →
   human-stop: the tasks stay `tested` and nothing is pushed, so an update PR stays at its old
   head. A non-fast-forward rejection (`verdict: NEEDS_HUMAN_REVIEW` after a push) is a human-stop
   too, but tech-lead has already pushed the
   branches below it and lists each with its SHA, and each pushed update with its body rewritten or
   its rewrite failed: record each `update` `pr:` line's head as its PR's
   `headSha` (keeping the value it replaces for Rebases, as above) and set those tasks `in_review`.
   When open PRs are above them, rebase those PRs (Rebases, the tech-lead update push caller) and make
   no babysitting start here; the Rebases babysitting step makes the start, with these pushed PRs
   first in its walk list. Otherwise start babysitting at the lowest of them (Mode `babysit` says how
   it waits) if `babysit` is true. Each update whose rewrite failed with a saved
   file or not saved goes through Stale PR body (below) when tech-lead returns; a pushed new branch has no PR yet and stays
   `tested`. Both stops cover batch members only: a task skipped in step 1 is already `in_review`
   and stays so.
   **Record origin's tip**: after recording the pushed heads on either path (no blockers, or a
   non-fast-forward stop), run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh task "$PROJECT_DIR" <branch>`
   for each task tech-lead pushed, bottom-up, so its checkout's `origin/<branch>` is the pushed head.
   Tech-lead pushes from its scratch, so until a later `checkout.sh` call fetches, the task checkout's
   `origin/<branch>` is a tip from before the push; the replay guard (step 1) measures local-only
   commits against the origin tip the checkout last fetched, and with the pushed head there it replays
   only commits made after the push. A non-zero exit, or a printed tip
   other than the pushed head, goes under Needs you naming the branch; it changes no row state and
   pushes nothing. A base-only branch is not pushed and is not synced here. Each
   blocker goes under Needs you with tech-lead's
   direction (filed on the board when `questionBoard` is true). The owner's answer routes per Owner
   answers: rework, re-spec, or approval to rerun the batch. `verdict: NEEDS_SPEC` (untested hotspots) → `needs_spec` for each task its `## Spec gaps` lines name, re-spec
   with its test cases, and the batch reruns once they are `tested` again. `verdict: NOT_LINEAR` (not a linear stack) → have the branches linearized, then rerun.
   `verdict: EMPTY` (no commits ahead of the bottom base) → human-stop: the tasks stay `tested`, and
   the cause goes under Needs you.
5. **Auto-merge**: when `REPO.md` `autoMerge.maxMergeRisk` is set, merge the opened PRs that qualify,
   each pinned per Auto-merge (Head pin), and log each one that does not, or that `merge.sh run`
   declines, per Auto-merge (Decline line).

One tech-lead run per batch. Tech-lead is the only agent that pushes a task's rework commits; the
implementer commits locally, and the rework reaches its open PR only through an update run.

**Recorded PR head**: `checkpoint.json` `openPRs.<PR>.headSha` is the PR's head commit SHA, a
string; absent means unknown. Write it each time you learn the PR head moved: after tech-lead pushes
(new or update), after a babysitter FIXED (the new SHA it reports), and after each rebase of the
PR's branch (Rebases: each tip `rebase.sh` prints, and each tip the rebase agent reports);
`merge.sh refresh` (`run` step 0.5) writes it itself. When it is absent for an open PR, fill it once from
`gh pr view <n> --json headRefOid` before step 1 decides, also for a dependency's PR whose task is
not itself a batch candidate. Never fill it for a merged PR. The row's `branchTip` cannot stand in for
it: simplify's new tips are recorded there before any push. Babysit's expected head SHA is this value.

**Stale PR body**: when tech-lead's `pr.sh body` cannot rewrite a PR body, it saves the body as
`$PROJECT_DIR/reports/pr-<n>-stale-body-<k>.md` with the head it was written for, or reports it
unsaved. `bash "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.sh"` keeps every record of these: the files,
and the `needs-you:` and `resolved:` lines in the run logs. Its header is the contract. Never delete
such a file, PATCH a body, or write one of those lines yourself. `<log>` below is the current run
log; the script appends its lines there.

- **Tech-lead returns**: for each update PR it reports rewritten, `stale-body.sh resolve
  "$PROJECT_DIR" <log> <n> rewritten`; reported saved, `resolve ... <n> superseded`; reported
  unsaved, `stale-body.sh unsaved "$PROJECT_DIR" <log> <n> <next.sh exit>`. Then
  `stale-body.sh check <host>/<repo> "$PROJECT_DIR" <log> <n>...` for the PRs it reported failed.
- **Batch gate entry**, before step 1: `stale-body.sh check <host>/<repo> "$PROJECT_DIR" <log>`, which
  checks every PR with an item.
- **Auto-merge** considering a PR, babysit GREEN included (a babysitter GREEN merges only once its
  `checks-evidence.sh` call meets the checks condition, Mode `babysit`, On GREEN): `stale-body.sh check <host>/<repo>
  "$PROJECT_DIR" <log> <n>`. An `open #<n> stale-body` line in its output fails the `stale-body`
  condition; `open #<n> unsaved` fails `gate`.
- **Final summary**, after the closing board check and before Needs you is built:
  `stale-body.sh sweep "$PROJECT_DIR" <log>`, then `stale-body.sh open "$PROJECT_DIR"` prints the open
  lines Needs you lists.
- **Owner replaced a body** (said in a message or a board answer): `stale-body.sh resolve
  "$PROJECT_DIR" <log> <n> replaced`.

A head-moved item clears only when the owner deletes its file (the next check or sweep resolves it)
or a later tech-lead update rewrites the body; the manager does not start one for this.

### Auto-merge

Three callers consider PRs here: Batch gate step 5 (the PRs that batch opened), babysit GREEN (a
babysitter's GREEN verdict first re-judged by `checks-evidence.sh` with `requireChecks` true, Mode
`babysit`, On GREEN), and
the open-PR pass (Mode: `drive`) before a drive's terminal `retro`,
whose steps 2 to 5 Mode `merge` also runs for the PRs `next.sh` names (only with `maxMergeRisk` set;
the pass skips the step otherwise).

With `autoMerge.maxMergeRisk` empty, the factory never merges or un-drafts. Otherwise a PR qualifies
when all of these hold:

- the merge risk the tech-lead wrote in its body is at or below `maxMergeRisk` (low < medium < high);
  the ticket's risk tier does not count;
- every gate passed it (review, acceptance-test or a logged skip, suite, tech-lead with no blockers),
  and no human-stop or `needs-you:` line is open on it (a stale-body `needs-you:` line is open while
  `stale-body.sh open` prints it; a `not auto-merged:` decline line, below, is never open);
- no stale-body file exists for it after its `stale-body.sh check` (Stale PR body, Batch gate);
- every PR below it in the stack is merged;
- with `requireChecks` true, one of these judged its current head and passed: `ci-wait.sh` exited 0; in a
  drive pass (`CODE_FACTORY_DRIVE_PASS=1`), babysit's foreground `checks-evidence.sh` call exited 0;
  after a babysitter GREEN verdict, babysit's `checks-evidence.sh` call on that GREEN exited 0 (Mode
  `babysit`, On GREEN; the verdict itself is never evidence); or, for the open-PR pass, its own step 3
  `checks-evidence.sh` call exited 0 (step 3 decides it alone).
  Exit 0 covers the checks that exist on the head; with `autoMerge.requiredChecks` set, it also means
  every required check (matched whole by check or workflow name) was present and passed, a logged GREEN
  does not shortcut it, and a required check still absent at the bound is exit 124.

Merge bottom-up. For each qualified PR, run
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh" run <host>/<repo> <n> "$PROJECT_DIR" <method> <pin> <admin> '<trailer>'`,
`<method>` and `<admin>` being `autoMerge.method` and `autoMerge.admin`, `<pin>` the Head pin (below),
and `<trailer>` the co-author trailer your own commit attribution gives, single-quoted with each `'`
written as `'\''` (`''` when it gives none). The script's header defines every step: it prepares the
commit message (`merge-message.sh prepare`), refuses a PR not based on `baseBranch`, runs `gh pr ready`, then `gh pr merge` pinned to `<pin>`,
and always removes the body file; it retries nothing. Never run those steps yourself. By its exit:

- 0 (`merged #<n> at <pin>`): log the merge, reconcile the row per `run` step 0 (Merges), then rebase
  the open PRs above it (Rebases, the Auto-merge caller) and, outside the open-PR pass and Mode
  `merge`, wait on the next PR's checks before merging it; its pin is the `openPRs.<PR>.headSha` Rebases recorded for its rewritten branch (a tip
  `rebase.sh` printed or the rebase agent reported), not the head recorded before the rebase.
- 3 (`declined #<n> merge-failed: <detail>`): a Failed merge (below). PRs above it in the stack then
  fail the `stack` condition.
- any other exit: log an `issue:` line with its output, and handle it as exit 3 with the output's
  first line as the detail.
- a permission denial of the call: the permission paragraph at the end of this section.

Log an `issue:` line the script prints as is; it changes no outcome.

A PR whose title lacks the `feat:`/`fix:`/`chore:`/`docs:` badge still merges: the badge is a style
rule, not a condition, and the subject is then the title as it is.

A PR that does not qualify keeps its current state (a draft stays a draft, a PR already ready for
review stays ready); list it under Needs you with the reason. A failed `gh pr merge` comes after
`gh pr ready`, so that PR is ready for review and open; the manager does not re-draft it. A failed
preparation or `gh pr ready` ran no merge, and the PR keeps its state.

**Head pin**: `<pin>` is the head the qualifying evidence judged:

- open-PR pass with `requireChecks` true: the SHA after `qualified at` on the one output line of the
  `checks-evidence.sh` call that qualified the PR in this pass, taken from that call's own output,
  never from another call or a later read;
- Batch gate step 5 and babysit GREEN, whatever `requireChecks` is: the recorded
  `openPRs.<PR>.headSha` (Recorded PR head, Batch gate); babysit fills it per Recorded PR head when
  absent, before its first CI wait. It stays the pin even when the wait, or the `checks-evidence.sh`
  call on a babysitter GREEN (whose `qualified at` head is never the pin here), passed on a newer
  head; GitHub then refuses the merge, which is a failed merge;
- open-PR pass with `requireChecks` false: the recorded `openPRs.<PR>.headSha`, filled per Recorded
  PR head when absent, read before the conditions are judged.

The pin is never empty, and never a head read after the qualifying evidence was taken.

**Failed merge**: `merge.sh run` exit 3 means the PR is not auto-merged this call. Do not run it
again for the PR this call, with or without `--admin`; move on as for a PR that does not qualify. A
head the detail names after `head moved from` is a diagnostic only: it is never a pin and is never
written to `openPRs.<PR>.headSha`, so a later merge of the PR needs fresh qualifying evidence, from a
later pass or the next gate. The failure is logged under Decline line with the `merge-failed` class
and the script's detail; the never-open and repeat rules apply to it as to any decline line.

**Decline line**: with `maxMergeRisk` set, every caller logs a PR that does not qualify as
`needs-you: #<n> not auto-merged: <reason>`, through
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh" decline "$PROJECT_DIR" <n> <class> '<detail>' <head>`
(detail single-quoted as above; `<head>` the PR's recorded `openPRs.<PR>.headSha` when one is
recorded, omitted otherwise). The script ends the line with ` head <head>` when given one, and drops
a detail that itself ends in ` head <hex>`, printing an `issue:` line for it, so only the head
argument carries a head. Log every line it prints, with your time prefix (that `issue:` line
included), and nothing when it prints nothing, since it applies the repeat rule below. On a non-zero
exit (exit 2, a malformed call) or a denied call, log one `issue:`
line quoting the script's stderr (or the denial, Plugin script calls), log no decline line, and the
PR's Auto-merge outcome stays not merged; do not retry the call in that pass. The PR's latest decline
is then unchanged, so `next.sh` may pick `merge` for it again next pass; that is accepted, since such
an exit comes only from a caller bug, which the `issue:` line surfaces under
Factory issues. With it empty, no PR qualifies, and no caller logs a
decline line or files a handoff item for one. Such a line is never open: it records the decision at
that moment, no caller reads it as a human-stop or an open `needs-you:` line, and every later
Auto-merge consideration of the PR re-checks the conditions. Any other `needs-you:` line on the PR (a
human-stop, an open stale-body line, an owner decision) still blocks it.

`<reason>` starts with one class label, then any detail (for the open-PR pass and babysit's call on a
babysitter GREEN, the `checks-evidence.sh` output line). There is one class per unmet condition or checks-evidence outcome,
plus `merge-failed`, last, for a merge or its `gh pr ready` that ran after every condition held and
failed, or whose commit message could not be prepared after every condition held. When several
apply, the class is the first in this order, which follows the conditions above:

- `risk`: merge risk above `maxMergeRisk`;
- `gate`: a gate did not pass it, or a human-stop or open `needs-you:` line is on it;
- `stale-body`: a stale-body file exists for it;
- `stack`: a PR below it in the stack is unmerged;
- `no-head`: no current head (the PR view failed; `checks-evidence.sh` exit 1 with a `no current
  head` line);
- `checks-pending`: checks, or a required check (`autoMerge.requiredChecks`), still pending or absent
  at the bound (`ci-wait.sh` or `checks-evidence.sh` exit 124);
- `checks-failed`: a check failed or is missing, a required check failed, was cancelled, or was
  skipped, `autoMerge.requiredChecks` is unreadable (the config exit 5), or the check call errored (any
  other non-zero `ci-wait.sh` or `checks-evidence.sh` exit, whatever the code);
- `merge-failed`: `merge.sh run` exited 3 (its preparation, base check, `gh pr ready`, or `gh pr merge` failed);
  the detail is what the script printed after `merge-failed: `.

Repeat rule: two reasons are the same when their class is the same; a duration or bound, an exit
code, and the detail's wording are ignored. Log a decline line for a PR only when the latest decline
line for that PR in any run log of the project (`$PROJECT_DIR/reports/run-*.md`, read in name order)
has a different class, or none exists; a decline line whose class cannot be read counts as a
different class. For `stack`, `no-head`, `checks-pending`, and `merge-failed`, the head is ignored
too, so a push alone is not a new reason. For the final classes `risk`, `gate`, and `stale-body`,
and for `checks-failed`, a same-class decline compares heads (`merge.sh` header, decline): one at a
new head logs a new line (and, in a drive pass, is filed per Handoffs, skipped while an open item
covers the same action). A
`resolved: PR #<n> <file> (merged)` or `(closed)` line for the PR later than its latest decline line
counts as none existing, so a PR closed and reopened logs a line on its first decline after the
reopen even with the class unchanged. Whether a decline becomes a handoff item is decided by Handoffs
(Mode: `drive`).

When the permission check denies `merge.sh` or `checks-evidence.sh`, stop merging (for babysit's call, end
babysitting for the pass, Mode `babysit`), log an `issue:`, and
put under Needs you (a handoff item in a drive pass) the handoff Plugin script calls, Denied call,
gives for the denied script. Name the PRs that qualified. When the tech-lead, rebase, babysitter, or
debugger agent reports `pr.sh` or `push.sh` denied, the debug pipeline's own `push.sh` call is denied,
or your own `rebase.sh` call (Rebases) is denied, do the same for that script.

### Rebases

When a branch under an open stack moves, including by a tech-lead update push, rebase the open PRs
above it, bottom-up (the children), and when a merge `run` step 0.2 discovers (also one made by hand on GitHub) leaves open PRs above the merged PR; when a PR of any milestone with no open PR above it falls behind or conflicts with
`baseBranch` (reconcile's Behind PRs), rebase that one PR onto it. Run the script first, in the foreground with a Bash tool timeout
of 600000 ms (it pushes each child through `push.sh`, whose timeout is 30 s per attempt):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh" "$PROJECT_DIR" <parent> <old tip> [--merged <merged branch>] <child>...
bash "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh" "$PROJECT_DIR" <parent> fork --expect <tip> <child>
```

Its header is the contract: the stack check before any push, the replay, verify, and lease push per
child, the output lines, and the exit codes. Per caller:

- tech-lead update push (Batch gate step 4, the no-blockers path and the non-fast-forward path):
  `<parent>` is the pushed branch; `<old tip>` is that PR's `openPRs.<PR>.headSha` as it stood before
  this push's head was recorded over it.
- babysitter FIXED on a PR with open PRs above it: `<parent>` is that PR's branch; `<old tip>` is its
  `headSha` as it stood before the FIXED SHA was recorded.
- Auto-merge exit 0 (`merged #<n> at <pin>`): `<parent>` is `baseBranch`, `<old tip>` is `<pin>`, and
  `--merged` names the merged PR's branch.
- reconcile (`run` step 0.2, a row that turned `integrated` in this pass, including a PR merged by
  hand on GitHub): `<parent>` is `baseBranch`, `--merged` names the merged PR's branch, and `<old tip>`
  is that PR's `openPRs.<PR>.headSha` as it stood before 0.2 removed its entry. The children are the
  open PRs bottom-up: the PR based on the merged branch, or on `baseBranch` where GitHub already
  re-pointed it, whose graph row depends on the merged row, then each PR based on the one below. Cases:
  - no open PR above it: no call;
  - the merged PR's `baseRefName` was not `baseBranch` (a middle or top PR of a stack merged into the
    branch of the PR below it): put the stack under Needs you (a handoff item in a drive pass), with
    no `pr.sh base` and no `rebase.sh` call;
  - `headSha` absent: launch `code-factory:rebase` for the whole stack as the other callers do;
  - otherwise the retarget step, then `rebase.sh --merged`. It is a direct caller of the babysitting
    step.
- base-behind (`run` step 0.5, Behind PRs): `<parent>` is `baseBranch`, `<old tip>` is `fork`, and the
  one child is the PR's branch, in the second form above. The script resolves `fork` to the merge base
  after its own fetch and refuses, before any push, a PR not reading `DIRTY` or `BEHIND` or whose
  graph row is not `in_review` (its milestone is not checked). `--expect` comes from the task checkout:
  first run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh task "$PROJECT_DIR" <branch>` (it creates
  the checkout when absent), with the pre-call record and own-commit check of
  `references/common.md` Checkouts when the checkout existed, so a tip a babysitter FIXED push left
  only on origin is taken in. A non-zero exit or a failed check logs an `issue:` line, lists the task
  under Needs you, and makes no `rebase.sh` call for it. Then read the tip in its own Bash call
  (`git -C <task checkout> rev-parse <branch>`) and, before any `rebase.sh` call, check the branch's
  own history in one plain Bash call (`git -C <task checkout> rev-list --merges origin/<baseBranch>..<branch>`
  prints a SHA per merge commit among the commits of `<branch>` not on `origin/<baseBranch>`). A
  failed read is handled as a failed `checkout.sh task`.
  - **Merge form**, when the history holds a merge commit: make no `rebase.sh` call, since a linear
    replay drops the merge and re-raises the conflict it resolved. Launch `code-factory:rebase` in
    its base-behind merge case with `baseBranch`, the branch, and the tip just read as the expected
    tip. The outcomes below apply, except that a pushed merge is a fast-forward of the PR's branch,
    pushed without force.
  - **Fork form**, when it holds none: write the printed SHA literally into the `rebase.sh` call (no
    command substitution, Plugin script calls). The script refuses an expected tip that is not
    `origin/<branch>` as it fetched it, so a local commit origin lacks is never overwritten.
- any other Rebases run, such as one an owner answer directs or one the user asks for in a session
  (its phase label is `rebase #41-#43`, as for every Rebases run): `<parent>`, `<old tip>`, and the
  children are the moved branch, its tip before the move, and the open PRs above it. It is the
  `direct` caller of the babysitting step.

**Retarget step**, before the `rebase.sh` call on the Auto-merge and reconcile callers (both pass
`--merged`): run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr.sh" base <host>/<repo> <lowest child PR> <baseBranch>`
for the lowest child. A failed call (`failed:` line or non-zero exit) logs an `issue:` line and the
run goes on, since the rebase does not depend on it. `--merged` accepts either base for the lowest
child.

Do not run the script when there are no children (an Auto-merge of a PR with nothing open above it).
When the old tip is unknown (`headSha` absent for the moved PR on the update-push or babysitter path,
or not known on the `direct` path),
do not run it either: launch `code-factory:rebase` for the whole stack with the moved branch, its new
tip, and the children.

Record each `pushed <child> <sha> from <old>` line's `<sha>` as that PR's `openPRs.<PR>.headSha` on
every exit, before any launch. The base-behind caller handles its exits on its own and launches the
rebase agent only on exit 3 and in the merge form:

- 0: run `checkout.sh task` on the task again, with the pre-call record and own-commit check; a
  non-zero exit or a failed check logs an `issue:` line with the message and lists it under Needs you
  for that task only, and is not a human-stop on the PR. The row stays `in_review` with no `rework`,
  gate, or `reworkCount` change. A clean base-behind rebase re-runs no gate: the PR's next Auto-merge
  consideration judges it at the new head under the unchanged conditions, so with `requireChecks`
  true its checks on the new head gate the merge.
- 1, 4, or any other exit: put the script's output under Needs you (a handoff item in a drive
  pass).
- 3 (conflict, nothing pushed), and the merge form: launch `code-factory:rebase` for the one PR with
  `baseBranch` as the parent, the PR's branch as the child, and the script's output (none in the merge
  form, which also passes the expected tip). No old tip is passed (the fork form never printed it as
  a SHA); the agent derives it as for a whole-stack launch. A lean pass launches it for any row when
  the agent's model resolves to `sonnet` or `haiku`, and defers it when it resolves to `opus`
  (Lean), logging `lean: deferred` and a `deferred` result. Then by outcome:
  - Pushed (the agent resolved a mechanical conflict and pushed with `--force-with-lease`, or merged
    the base without force in the merge form): record the
    reported tip as the PR's `headSha`, then handle it as exit 0 (re-sync the task with the pre-call
    record and own-commit check).
  - Aborted (a semantic or uncertain conflict, nothing pushed for the PR): append a `(rebase)` Rework
    (Rework in place step 1) and set the row to `rework` with `reworkCount` unchanged, for a Docs
    ticket as for any other row, and launch no agent here. The agent the Gate order `ready, rework`
    row names (the implementer, or `code-factory:docs` for a Docs ticket) runs at a gate step: `run`
    step 2 of the same pass when the pass reaches it, else the next pass that runs gates. Its Required
    fixes say to merge `origin/<baseBranch>` into the branch as a merge commit, resolve the
    conflicts, fix what the base change broke, and run the tests. The rework re-enters at review and
    ends in tech-lead's plain update push, so nothing is force-pushed. It is no human-stop and no
    Needs you item; the third `(rebase)` rework of a task is the cap's human-stop. Needs you only when
    the implementer or docs agent reports `bounced`, `blocked`, or `needs_spec` (handled as for any
    rework) or that cap is reached.
  - Failed, or no outcome for the PR (no tip, no abort): put the script's output (when `rebase.sh`
    ran) and the agent's report under Needs you, as for the other exits.

  The `behind:` log line, one per base-behind call, is written once the call's outcome is known (after
  the agent returns, when one launched): `behind: #<n> <call> <result> at <base tip>`. `<call>` is
  `exit <code>` for a `rebase.sh` call, or `merge` for the merge form. `<result>` is `pushed` (exit 0,
  or the agent pushed), `aborted` (the agent aborted and the `(rebase)` rework was set), `deferred`
  (a lean pass deferred the agent launch), or `failed` (exit 1, 4, or any other exit, or the agent
  failed or reported no outcome). Only a `failed` result at the current base tip stops step 0.5
  from calling the PR again at that tip (the PR number and the base tip are the dedupe key); an
  aborted PR is in `rework`, so step 0.5 does not select it anyway. A line without a result field
  keeps its older meaning: it blocks when its exit is non-zero.
- a permission denial of the call: the permission paragraph at the end of Auto-merge.

The other callers, by exit:

- 0: every child is rebased and pushed; launch no agent, except on the Auto-merge path, where the
  stack lost a rung (the Auto-merge and reconcile callers): launch `code-factory:rebase` for Bookkeeping
  only (footers; the base retarget is the script call above), with the printed tips as the stack's
  current heads. The babysitting step (below) follows for the callers that make its call.
- 3 (conflict): launch `code-factory:rebase` with the script's output, for the branch it stopped at and
  the unprocessed branches above it.
- 4 (base mismatch, nothing pushed): launch `code-factory:rebase` with the script's output, for the
  whole stack.
- 1, 2, or any other exit: launch no agent; put the script's output under Needs you (a handoff item in
  a drive pass).
- a permission denial of the call: the permission paragraph at the end of Auto-merge.

Every agent launch here comes after the script returned, so its scratch is gone before the agent makes
its own. Pass the agent the parent branch, the old tip, the merged branch on the Auto-merge and reconcile paths, and
the children, with the script's output when it ran. Record each tip the agent reports as its PR's
`headSha`. A stack child with an open PR the rebase agent aborted goes to the human, or to a
`(rebase)` rework only when the fix is a new commit on top of `origin/<branch>` (Rework in place). A
PR of any milestone it aborted on a base-behind conflict goes to a `(rebase)` rework whose fix is a
merge of `origin/<baseBranch>` into the branch (the base-behind exit 3 bullet).

**Babysitting step**: the tech-lead update push, babysitter FIXED, and `direct` callers end the
Rebases step with one call, after its last record of tips (the script's `pushed` lines on every exit,
then the tips the rebase agent reports when one was launched). The Auto-merge caller makes no call,
since its exit 0 bullet waits on the next PR's checks or leaves it to a later pass; nor does base-behind, whose
PR the open-PR pass re-checks.

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/babysit-start.sh" "$PROJECT_DIR" <caller> [--in-flight <PR>]... <branch>=<sha>...
```

Its header is the contract. Each branch of the walk list appears once, bottom-up, with the last tip
recorded for it:

- `update-push`: the PRs of the stack that tech-lead pushed, at their pushed heads, then the children
  passed. Always called, even when no child was recorded, since the pushed PRs still need their walk.
- `fixed`: the FIXED PR at its FIXED SHA, then the children passed. Always called, as for
  `update-push`.
- `direct`: the children passed. Called only when at least one child was recorded; when none was, the
  stack's lowest child was not rebased, it is with the human, and nothing starts.

The children passed are each child whose new tip this run recorded, bottom-up, up to the first child
that was not rebased (one the script left unprocessed, or the agent aborted or reported no tip for);
no child above that one is passed. `rebase.sh` and the rebase agent both go bottom-up and stop at the
first failure.

`--in-flight`, with `direct` only: each PR of the same stack (the moved branch, a PR below it, or a
rebased child) whose babysitting started in this session and whose walk has not ended, the same
notion as open-PR pass step 2 and `run` step 0.5. Such a walk reaches the children: the top child is
the top of the stack (`rebase.sh`'s stack check refuses an open PR based on it), so the walk has not
moved past them; outside a drive pass its wait is `ci-wait.sh` on the PR, which Auto-merge counts as
judging the PR's current head; and each GREEN merges only through Auto-merge, as the exit 0 bullet below says. A drive pass has no walk in flight during a `direct` Rebases run, so it passes none.

By exit:

- 0 with `start #<PR> <branch> <sha>`: start Mode `babysit`'s wait at that PR on that head (for
  `fixed`, the FIXED PR's restarted wait), with the same call Mode `babysit` uses for every start: in
  a pass run with `CODE_FACTORY_DRIVE_PASS=1`, the foreground `checks-evidence.sh` call, never a
  background command. The walk moves up the stack from there, and its GREEN merges only through
  Auto-merge, under its conditions and Head pin (the recorded `headSha`, which the script checked
  against each tip passed); a babysitter GREEN first gets its `checks-evidence.sh` call with
  `requireChecks` true (Mode `babysit`, On GREEN).
- 0 with `skip: <reason>`: start nothing.
- 1, 2, or 3: log an `issue:` line with the output, start nothing, and list the walk list's PRs under
  Needs you (a handoff item in a drive pass). For `fixed`, this ends babysitting of the FIXED PR and
  the PRs above it for this pass.
- a permission denial of the call: handle it per Plugin script calls, Denied call (the handoff names
  `allow.sh` when the rule is absent), log an `issue:`, and start nothing; for `fixed`, end
  babysitting as for exit 1.

## Mode: `babysit <PR>`

When `REPO.md` `babysit` is false, the factory starts no babysitting on its own after a push, so
CI failures reach the owner through GitHub. Auto-merge's checks step still waits on CI
(open-PR pass step 3, with `requireChecks` true, and on each `autoMerge.requiredChecks` name). This mode still runs when the user asks for it by
name.

No model runs while CI is in flight. Every start of the CI wait in this mode (the first, each restart
after a babysitter verdict, the restart from an update push, and the start a Rebases babysitting step
prints) is the same call, chosen by where it runs.

Outside a pass run with `CODE_FACTORY_DRIVE_PASS=1` (an interactive or single-session `drive`, or a `drive once` typed in an interactive session), wait with a background shell command, which notifies you when it exits:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh" <host>/<repo> <PR> <interval> --factory "$FACTORY_DIR" --bound 3600   # run_in_background
```

Match the interval to CI duration (default 60s). The bound is the driver's `CODE_FACTORY_DRIVER_CI_TIMEOUT`
default, so both background CI waits share one ceiling. Exit 124 (checks, or a required check, still
pending or absent at the bound) ends babysitting of that PR for this pass, as the drive-pass wait's 124
below does: record no GREEN and launch no babysitter.

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), `claude -p` ends the session when the pass ends its turn
and kills a background shell command still running, so the wait is never a background command. Run it in
the foreground, as the open-PR pass's checks step does, at the script's default bound (300 s, no bound
argument) with the Bash tool timeout above it (6 minutes), and do not end the pass's turn while it runs:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR"
```

with the recorded head from `openPRs.<PR>.headSha`. The script polls every 30 s, so the interval above
does not apply. Exit 124 (checks, or a required check, still pending or absent at the bound) ends babysitting of that PR for this pass, on the
first wait or any restart: record no GREEN and launch no babysitter. Nothing new re-checks the PR, which is
accepted: a later open-PR pass, or a `merge` pick once a `checks-pending` decline line stands for
the PR (Mode: `merge`), checks it again only when `autoMerge.maxMergeRisk` is set and `requireChecks`
is true; otherwise no later pass waits on its CI, and a failure after the bound reaches the owner through
GitHub, as with `babysit` false. Exit 0 is GREEN, and any other non-zero exit but 5 is the failure case below.

From either call, exit 5 is the config exit (`autoMerge.requiredChecks` in REPO.md unreadable or
malformed), not a CI failure: launch no babysitter, record no GREEN, log an `issue:` naming the
malformed value as an owner mistake to fix in REPO.md, and add a handoff item (Needs you outside a drive
pass); the PR does not qualify, and babysitting of it ends for this pass.

If the permission check denies the `checks-evidence.sh` call (no exit code), handle it as the end of
Auto-merge does: log an `issue:` and add the handoff item Plugin script calls, Denied call, gives for it. Then end babysitting for this pass: record no GREEN, launch no babysitter, and make no further
`checks-evidence.sh` call for that PR or any PR above it in the stack.

When the wait exits:

- Exit 0: GREEN, and the wait's exit 0 is itself checks evidence. Record it in the run log as
  `#<PR> babysit: GREEN at <SHA>`, with the PR's recorded head (`openPRs.<PR>.headSha`), handle it
  per On GREEN (below), and move to the next PR up the stack.
- Anything else (any exit but 0, 5, and 124): launch one `code-factory:babysitter` with `FACTORY_DIR`,
  `PROJECT_DIR`, the PR, the expected head SHA (`checkpoint.json` `openPRs.<PR>.headSha`, Batch
  gate), and `checkpoint.json` `openPRs.<PR>.rerunTally`. On its verdict:
  - GREEN: record it as above (the failure had already been retried, or there were no checks), but
    it is not itself checks evidence: with `requireChecks` true, On GREEN (below) judges the head
    with `checks-evidence.sh` before any merge.
  - PENDING, RERAN, FIXED: persist the tally or log the fix and new SHA (FIXED: record it as
    `openPRs.<PR>.headSha`, keeping the value it replaces as the old tip for Rebases when open PRs
    are above it), then start the wait again (the same call as above). FIXED with open PRs above the
    PR: run Rebases (the babysitter FIXED caller) instead, and restart the wait only through its
    babysitting step's `start`, never directly.
  - ESCALATE with a scoped defect tied to the diff: append a `## Rework N` with the failing check, set the
    task `in_review → rework`, relaunch the implementer. The fix reaches the PR only through a
    tech-lead update push (Batch gate); babysitting restarts from that push, on the pushed head, as
    Batch gate step 4 starts it (through the Rebases babysitting step when the push runs Rebases).
  - ESCALATE otherwise: stop and surface it to the user.
  - No verdict word, and the text reports one of the babysitter's three step-1 stops (PR not `OPEN`,
    no longer a draft, head SHA changed; match the case, not the exact wording): ends babysitting of that PR for this pass. Record no GREEN, restart no wait, launch no further
    babysitter, and do not merge, un-draft, or rework it. Log `#<PR> babysit: <the report's text>`,
    keep `openPRs.<PR>.headSha` as is, add no handoff item and no `issue:`, and move to the next PR up
    the stack.
  - No verdict word and none of those three stops (garbled, truncated, or unrelated text): a malformed
    report, not a quiet end. Handle it as a missing report (Rules): rerun the babysitter once with the
    same inputs and log an `issue:`; when the rerun is also malformed, stop that step and put it under
    Needs you.

On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR, pinned per Auto-merge (Head pin), if it
qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not or
`merge.sh run` declines it. Never merge or un-draft outside Auto-merge. Its checks condition, with
`requireChecks` true, comes from where the GREEN came from:

- the wait's exit 0: that exit is the evidence.
- a `code-factory:babysitter` GREEN verdict (the wait exited non-zero): the verdict is not evidence,
  since the babysitter reads `gh pr checks` without `autoMerge.requiredChecks` and can return GREEN
  for a required check that was skipped or failed. In or outside a drive pass, after the GREEN line is
  logged and before any `merge.sh run`, always make the foreground call open-PR pass step 3 makes,
  `bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR"`,
  with the recorded head from `openPRs.<PR>.headSha`, at its default 300 s bound with the Bash tool
  timeout above it (6 minutes). The script decides whether the logged GREEN counts (only with
  `autoMerge.requiredChecks` empty, at an unmoved head) and otherwise runs `ci-wait.sh`. Exit 0 meets
  the checks condition. Any non-zero exit means the PR does not qualify: log its decline under the
  Decline line class for that exit, with the call's output line as the detail; exit 5 is also
  handled as open-PR pass step 3 handles it (an `issue:` and a handoff item), and a denied call as
  the denied `checks-evidence.sh` call above.

With `requireChecks` false, no call is made, and a GREEN of either kind merges when the other
conditions hold. A PR declined on GREEN ends the walk's work on it, and the walk moves up the stack
as after any PR that does not qualify (whose PRs above then fail the `stack` condition).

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
retro due (the line `bash "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.sh" trigger "$PROJECT_DIR"`
prints, a call on its own that writes nothing; on a non-zero exit or a denied call, say the answer is
unknown and give the script's reason), and each discovery scanner's last run (`discovery.json`) and whether it is due
(`discovery.sh due`). Milestone coverage: for each criterion of the active milestone, its covering tickets and
their status; flag criteria with no ticket, and `ops`/`evidence` criteria with no owner action recorded.
Change nothing.

## Rules

- Never launch a task before its dependencies allow it.
- When scope or design is ambiguous, ask the owner; with `questionBoard` true, file it on the board
  and only the work it blocks waits (Question board). Never let an agent answer an open question.
- Never open a PR outside the tech-lead gate. Never merge or un-draft except under Auto-merge.
- An agent that returns without its output (its report, or the design, plan, or retro file; common.md,
  Reports) is rerun once with the same inputs; log an `issue:`. If the rerun also has no report,
  stop that step and put it under Needs you. For the eight agents that write a verdict block
  (spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead), also run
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

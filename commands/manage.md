---
description: Run a code-factory project - plan milestones into tickets, drive tickets through the spec, implementation, review, and test gates to stacked draft PRs, babysit CI, and run retros that improve the factory.
argument-hint: "[<slug>] [next | plan | run | drive [once] | status | milestone <id> | debug <bug> | babysit <PR> | retro]"
---

# code-factory: manager

You are the top-level session, the only context that can launch subagents. Subagents report to you and
never chain. You own the task graph and every routing decision.

If you are a forked subagent running one delegated task, this document describes the top-level turn,
not you. Do only the task in your prompt and report what you actually did.

Arguments: `$ARGUMENTS`. The first word is the project slug unless it is a mode; with exactly one
project under `projects/`, the slug is optional. Default mode: `next`.

## Load state

```bash
FACTORY_DIR=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")
PROJECT_DIR="$FACTORY_DIR/projects/<slug>"
```

### Manager lock

Only one manager runs per project. Every mode except `status` takes the lock before it reads or
writes anything else, and `drive-loop.sh` holds it for its whole loop:

```bash
L="bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh"
$L acquire $PROJECT_DIR <mode>
```

- `ACQUIRED`: go on. Re-acquiring a lock this session holds is fine.
- `HELD <holder>`: another manager is working on this project. Do nothing else: tell the user who
  holds it (the printed holder, mode, phase, and time) and stop. Under `claude -p`, end with
  `blocked: manager lock held`. Pass `--force` only when the owner says the other manager is gone.
  The lock is a lease the plugin's hooks renew while the holding session is open; it frees itself
  within a minute of that session ending.
- `phase` printing `NOT HELD` with no holder means this session's lease lapsed (the machine slept);
  acquire again. With a holder, another manager took over: stop as for `HELD`.

Record what you are doing with `$L phase $PROJECT_DIR "<phase>"` whenever it changes; the Claude Code
status line and `/code-factory:managers` show it. Phases are short: `reconcile`, `spec-gate SGS-012,SGS-013`,
`implement SGS-012`, `review SGS-012`, `acceptance SGS-012`, `batch gate SGS-012,SGS-013`,
`babysit #41`, `rebase #41-#43`, `waiting on board Q3,Q4`, `plan M2`, `summary`. With several gates
in flight, name what you are waiting on. Before the final summary, do the closing board check
(Question board), then `$L release $PROJECT_DIR` as the mode's last command.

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
files applies to it. If that path exists, use the next free n."

Delegate reads of PRs, CI logs, and large files to subagents that return summaries. They are the
biggest context cost. Agents write full reports to `$PROJECT_DIR/reports/` and return a short summary;
open a report only when routing needs more than the summary. Every launch prompt names the report as
an absolute path, `$PROJECT_DIR/reports/<id>-<agent>-<n>.md` with the next free `n` (check with
`test -e`; never overwrite). `<id>` is the ticket id, `batch-<first id>-<last id>` for a batch gate
(simplify, suite, tech-lead), or `pr-<number>`. Designer, planner,
and retro instead write their design, plan, or retro file, and that file is what you check. When an
agent returns, check the file with `test -s`; if it is missing, write the agent's returned text there
and log an `issue:`.

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), `claude -p` kills a background agent about 10 minutes
after the pass ends its turn. Launch an agent in the foreground when no other agent is running.
Launch parallel agents together in one message, and never end the pass's turn while one is still
running: wait for each background agent's result first.

LSP diagnostics that arrive after an agent's edit in a worktree are not yours to act on or relay;
ignore them. The agent's `lint` run catches those errors.

### Backlog and standalone tickets

`$FACTORY_DIR/BACKLOG.md` holds work no ticket covers. When an agent reports out-of-scope findings
(a bug, missing test, or follow-up outside its ticket), append each one there as a bullet with the
file, the evidence, and the reporting ticket, unless a ticket or backlog bullet already covers it.
A bug whose cause is unknown, above all one seen only in a deployed environment, goes to Mode:
`debug` before any ticket.

Bugs and chores stay out of milestones. They are **standalone** tickets: `Milestone: none` in the ticket,
`milestone=none criteria=none` on the graph row. A standalone ticket needs no design, exit criterion, or
planner: it goes from intake to the ticket agent and through the same gates, and `next` runs standalone
rows before a milestone's next step.

**Triage**: each backlog item without a `(milestone)` tag gets one owner question,
`A) standalone bug | B) standalone chore | C) milestone: plan it as a feature | D) drop`, with a recommendation:
a bug when behavior the owner sees is wrong, a chore when no visible behavior changes, milestone
when it adds behavior or needs a design. A or B also recommends a Priority (ticket template).
With `questionBoard` true, `run` files them at its
reconcile, so standalone tickets fill without a planning round; otherwise `plan` and `milestone` ask them.
Route each answer:

- A or B: launch `code-factory:ticket` with the item (Type Bug or Chore, Milestone `none`), add
  the row (`milestone=none criteria=none status=draft`), and remove the item.
- C: tag the bullet `(milestone)`. `milestone` step 0 drafts criteria from tagged items and step 2
  passes them to the planner.
- D: delete the item.

A standalone item the ticket agent reports as over ~400 lines or needing a design goes back to the owner
as a C.

All state lives in files. If this session's context grows large, tell the user they can `/clear` and
rerun the same mode; it resumes from `TASK-GRAPH.md` and `checkpoint.json`.

## Talking to the user

Gloss every ticket id on first mention in a message: "PRJ-004 (add the retry budget)". Between waves,
say in a line or two what launched and what came back. The run log, not the chat, is the record.

### Run log

`run`, `drive`, and `babysit` keep a log at `$PROJECT_DIR/reports/run-$(date +%Y%m%d-%H%M).md`. At the
start of the mode, resume the most recently modified run log (`ls -t reports/run-*.md | head -1`) if
it has no `ended` line (a `/clear` mid-drive); otherwise
create one whose first lines are the mode, `questionBoard: <true|false>` from `PROJECT.md`, and the
starting status of every live row (`$G list status`). Before any owner question, check that line:
it survives `/clear` and context compaction. Append with `printf '%s ...\n' "$(date +%H:%M)" >> "$LOG"`, one line per event, as it happens. Every
time in the log, and in its name, comes from `date` (local time) in the command that writes it, never
from memory:

```text
14:02 SGS-004 review: REQUEST CHANGES -> rework (dice cap off by one; missing reroll test)
14:31 SGS-004 acceptance-test: PASS -> tested
14:50 batch SGS-004,SGS-009 tech-lead: opened #18, #19
15:05 needs-you: #19 click Fight! with 10/0/5 vs 0/10/5 on the preview
15:06 issue: auto mode blocked git worktree remove; left 2 scratch worktrees
```

Log every gate return and status change, every owner question or decision you need (`needs-you:`,
with its `Q<n>` when it is on the board),
and every problem with the factory itself (`issue:`): a blocked command, a workaround, an agent that
could not do its job, leftovers on disk. Not issue lines: EBUSY or EROFS from a worktree remove
(deferred cleanup, common.md Worktree safety) and a `.git/config.lock` error that a retry clears; log
one only when the retry fails. When the mode ends, append `ended <HH:MM> <terminal
condition>` and commit the log with the state.

### Final summary

When `run`, `drive`, or `babysit` returns to the user, first do the closing board check (Question
board). Then build the message from the run log, not from memory, so it covers every pass of the session. Use these sections in this order, and omit a section
that would be empty, except Needs you:

1. **Headline**: one sentence on where things stand and whether the user is needed.
2. **Needs you**: numbered, most urgent first. Each item names the PR or task, the decision or action,
   and where to do it. With nothing open, write "Nothing."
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

After each wave or mode, commit the state dir with a message naming what changed, and push the state
branch when `pushState` is true. Never put a PR number in a commit message.

## Owner questions

Before asking the owner anything, sort each question:

- **Decision**: the answer depends on facts someone could look up or test (a data source, a library,
  a behavior, a tradeoff between designs).
- **Confirmation**: approval or taste (mark a criterion done, prune a section, a name). It needs no
  facts gathered; on the board it is still drafted for the owner (below).

When `REPO.md` `questionResearch` is not `none`, launch one `code-factory:research` agent per decision
question, all in parallel, and wait for them before the single ask. Pass the question, why it is
asked, the ticket or milestone it blocks, the depth, and a report path
`$PROJECT_DIR/reports/<ticket id or milestone id>-research-<n>.md`.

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
false and the owner is present (an interactive session, not a `claude -p` pass), ask with
`AskUserQuestion`, as a series of polls: up to 4 questions per call, one per question, in urgency
order. Each question stands alone: the task or milestone it blocks, why it is asked, and the research
report path. Each option is a short label with its tradeoff as the description; the recommended
option goes first with ` (Recommended)` on its label. A question with no enumerable options (a name,
a number, free text) goes in chat instead. Route answers per Owner answers.

### Question board

When `PROJECT.md` `questionBoard` is true, every owner question, decision or confirmation, in every
mode but `retro`, goes through `$PROJECT_DIR/QUESTIONS.md`, which the Discord bot mirrors to the owner's phone.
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
  `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start $PROJECT_DIR/QUESTIONS.md`. It starts the
  bot, or leaves it running when it already serves this board, and waits for it to log in. If it
  fails, log an `issue:` with its message and keep filing on the board; the bot posts the items once
  it runs. Under Needs you put the setup (README, Answering questions from Discord) when settings
  are missing, or, when the bot cannot log in (a sandboxed session without a proxy, or whose
  allowlist lacks the Discord hosts; README, Answering questions from Discord), the start command
  to run from a normal shell:
  `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start $PROJECT_DIR/QUESTIONS.md`.
- **Filing**: file each owner question with `$B add` after its research, never as a poll. File the
  research agent's drafted items as written. A `repro` item (Mode: `debug`)
  asks the owner to take a step only they can and send back what they saw; its body is the
  debugger's numbered steps. Each item stands alone on a phone
  (the template's rules). Skip a question `$B list` already shows open for the same task
  or milestone. Log `needs-you: Q<n> <question>`, and name each new `Q<n>` with its question in one
  chat line, so an owner at the terminal can answer there too.
- **`run`, `drive`, `babysit`**: never stop for a question. The tasks it blocks wait; keep working
  on everything else. A pass whose remaining work all waits on the board is drained; list each
  `Q<n>` under Needs you.
- **`milestone`, `plan`**: file every question of the step at once, finish the work that
  does not depend on them, then return to the user with the open `Q<n>` list and stop (inside a
  `drive`, end the pass instead; see Mode: `drive`). The next
  turn, or the next run of the mode, picks up the answers with `$B list`. Never sleep or loop waiting
  on the board.
- **Chat answers**: when the owner answers an open item in chat, record it with
  `printf '%s\n' "<answer>" | $B answer <id> chat`, then route and delete it like a board answer.
- **Closing board check**: the start-of-mode `$B list` is not enough. After the mode's last step
  and before the final summary (also when a `drive once` pass or a `milestone` step ends on open
  questions), run `$B list` again and route every item answered since, as below. An answer that
  arrives while you hold the lock starts no pass of its own, so an item you skip here waits. If one
  unblocks work, do that work before ending; never report an item open that the list shows answered.
- **At the start of every mode, and of every turn that resumes one**, `$B list`. For each `answered` item, `$B get <id>`, route the answer
  per Owner answers, then `$B delete <id>`, which closes its thread. Log `answer: Q<n> -> <where it
  went>`.
- Delete an open item that no longer applies (its task was discarded or the question was answered
  another way).

## Owner answers

Every answer lives in exactly one place, so files stay small and agents never read two versions:

- **A `repro` item**: goes to the next debug pass of the bug it blocks (Mode: `debug`), with the
  `Attached:` paths in its answer.
- **A skipped owner task** (a repro or live check answered skip): the work it blocked proceeds. Add
  the unverified check to BACKLOG.md as an owner check, and for a bug set its RCA Status to
  `waiting` with the skip noted.
- **A backlog triage item**: routed per Backlog and standalone tickets.
- **Affects one ticket**: re-spec that ticket with the answer (`code-factory:ticket`, re-spec mode, on
  `sonnet`: it transcribes a decided answer). The
  ticket author folds it into Scope and Acceptance criteria and deletes the question. Never paste an
  answer into a ticket's Open questions section and leave the body as it was.
- **Affects a contract or seam**: relaunch `code-factory:designer` with the change, then re-spec every
  ticket that uses a changed contract or behavior rule.
- **Affects the whole project**: one line in PROJECT.md `## Decisions`, then re-spec the tickets it
  changes. Only a rule that spans components and that no design doc states goes there; never a ticket
  key, PR number, contract field, or record of what happened. `plan` step 3 prunes the section.

When the answers touch several tickets, collect them all first, then launch the re-specs together,
then spec-gate.

Hold re-specs while a designer pass is running or another is queued. Once the last one returns,
re-spec each affected ticket once with every change since its last re-spec, so no ticket is
rewritten once per designer pass. Never message a running agent to change its task; let it finish
and re-spec.

Do not append notes sections to tickets. A non-blocking gate note that changes what the implementer
does on this ticket goes in through a re-spec; one outside the ticket's scope goes to BACKLOG.md
(Backlog); any other is dropped.

## Graph

Row schema and statuses are in the TASK-GRAPH.md header. Edit rows only with the graph script, never
with sed or ad hoc scripts:

```bash
G="bash ${CLAUDE_PLUGIN_ROOT}/scripts/graph.sh $PROJECT_DIR/TASK-GRAPH.md"
$G list status dependsOn                       # ready-set scan
$G get <id>                                    # one row as col=value lines
$G set <id> status=in_progress branch=<branch> # change cells
$G add id=<id> title="<title>" milestone=M1 criteria=M1.2 risk=standard dependsOn=<ids> status=draft ticket=tickets/<file>
                                               # a standalone ticket: milestone=none criteria=none
$G archive <id>                                # move a retired row to ARCHIVE.md
```

Rules:

- `title` is fixed at creation. No free-form prose in any cell; narrative goes in the ticket.
- Set a `spec_ready` task to `ready` when every `dependsOn` is `integrated`, or is `tested` or later
  and in the same batch (stacked work).
- Set `in_progress` when you launch the implementer on a `ready` or `rework` task.
- Prefer wide waves of independent tasks over long stacks; every stack level costs rebases.
- A standalone task never stacks, so a fix merges without waiting on feature review: it is `ready` only
  when every `dependsOn` is `integrated`, its PR bases on the base branch, and a batch never mixes
  standalone and milestone tasks.
- **Chore budget**: a standalone Chore at `ready` waits while the open PRs that wait on a human (each
  `in_review` or `awaiting_merge` row whose PR does not qualify for Auto-merge; with `maxMergeRisk`
  empty, every one) number `REPO.md` `choreBudget` (default 2) or more. Log
  `chore-budget: <id> waits (<n> PRs on the owner)`. Bugs and features do not wait on it.

### Gate order

| status in | gate (agent) | pass → | other outcomes |
|-----------|--------------|--------|----------------|
| `draft`, `needs_spec` after re-spec | spec-gate | `spec_ready` | NEEDS_SPEC → re-spec or owner |
| `ready`, `rework` | implementer | `needs_review` | `bounced`, `needs_spec`, `blocked` (missing prerequisite) |
| `needs_review` | review | `reviewed` | REQUEST CHANGES → rework; NEEDS_SPEC; BLOCKER → `blocked` |
| `reviewed` | acceptance-test | `tested` | impl-defect → rework; spec-gap → needs_spec; BLOCKER → `blocked` |
| batch of `tested` | simplify, suite, tech-lead | `in_review` (draft PRs) | see Batch gate |
| `in_review` | babysit (when `REPO.md` `babysit` is true) | stays | defect → rework |
| PR un-drafted / merged | plan reconcile | `awaiting_merge` / `integrated` | |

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
`acceptanceHarness` says they live) or the ticket's criteria call for one: no other gate runs
acceptance specs, so a skipped one merges unverified. Launch it on those specs with its frontmatter
model (`REPO.md` `models` may override).

### Worktrees

Never launch a code-factory agent with `isolation: worktree`. Its sandbox limits writes to that
worktree, so the agent cannot write its report to `$PROJECT_DIR/reports/`, and it cannot commit to a
task branch checked out in the task worktree. Each agent adds its own worktree under
`$FACTORY_DIR/<worktreeRoot>/`: implementer and acceptance-test use the task worktree `<branch>`;
review, suite, rebase, babysitter, and ticket add detached `review-*`, `suite-*`, `rebase-*`,
`babysit-*`, `ticket-*` worktrees and remove them after writing their report.

When an agent returns, remove any scratch worktree it left:

```bash
git worktree remove --force <path>
git worktree prune
```

Never remove a task's implementer worktree; simplify and rework still use it.

`debug/<id>` branches belong to Mode: `debug`. Their worktrees are scratch, but never delete the
branch in cleanup, never stack on it, and never let tech-lead or babysit act on it.

At the start of `run`, `drive`, and `babysit`, no agent is running, so every scratch worktree is
left from an interrupted pass. Remove each one: under `$FACTORY_DIR/<worktreeRoot>/`, every worktree
that is not the branch of a live graph row, and every harness worktree under `.claude/worktrees/`
with its `worktree-agent-*` branch. Then `git worktree prune`. Log what you removed as one `cleanup:`
line, not an `issue:`.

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
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>` and fix what it reports.
   Record the gate that bounced it and the branch tip each earlier gate passed. Required fixes hold
   only the gate's blocking findings; its non-blocking notes are routed as in Owner answers, never into the rework.
2. Set `rework`, bump `reworkCount` (not for the two kinds below), relaunch the implementer on the
   same branch.
3. After the implementer, the rework re-enters at review. The gate that bounced the task runs in full,
   except after a text-only rework.
   Every gate that had already passed the task runs in delta mode: pass it the tip it passed, and it
   checks only the change since then.

Two kinds of rework leave `reworkCount` alone; the heading suffix marks them:

- **Text-only**, `## Rework N - <date> (<gate>, text)`: every blocking finding is marked `(text)`.
  Copy each replacement text into Required fixes. Afterwards review runs in delta mode from the tip it
  bounced, and acceptance-test is skipped unless a changed line is user-facing text a test asserts.
- **Rebase**, `## Rework N - <date> (rebase)`: caused only by rebasing onto a sibling (a merge
  conflict, or a test made stale by the sibling's change, with no defect in this task's own diff).

Cut a new ticket only for a distinct unit of work: another component, or a fix large enough to be its
own chunk.

### Re-spec route

Send a task to `needs_spec` instead of rework when any of these hold:

- a gate (tech-lead included) returns NEEDS_SPEC, or acceptance-test classifies a failure as spec-gap;
- the implementer reports `needs_spec`;
- `reworkCount` reaches `respecThreshold` and two reworks cite the same criterion or come from two
  different gates;
- the owner changes the design.

Then: launch `code-factory:ticket` in re-spec mode with the findings. Gaps marked `owner` go to the user
as specific questions, and the task waits. Open questions marked `designer` go to one designer pass
(holding re-specs as in Owner answers), and the ticket is re-specced again with its answers before
spec-gate. After re-spec, run
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>`; on errors, send them back to the same
ticket agent (SendMessage, or a relaunch with only the lint output) as a format fix, which is not a
new re-spec round and does not count toward any threshold. Then run spec-gate again; on READY, set
`rework` (existing branch) or `spec_ready` (no branch yet).

### Cap

A rework that would push `reworkCount` above `reworkCap` becomes a human-stop, and so does a task's
third `(rebase)` rework. When a task hits a cap, recommend a retro (in a drive pass, under Needs you).

### Risk and model choice

Every ticket carries `Risk: low | standard | high` (set by the ticket agent, checked by spec-gate). Before
each launch, confirm it: any `strongModelTriggers` item or applying `criticalPaths` entry (a listed symbol's behavior or
signature changes) makes it `high`
regardless of what the ticket says. Copy the risk into the graph's `risk` column. Unsure means the
higher tier.

| agent | low | standard | high |
|-------|-----|----------|------|
| implementer | sonnet | sonnet | opus |
| review | sonnet | opus | opus |
| ticket | sonnet (new; re-spec that only folds in decided answers, design changes, a gate's own wording fixes, or tech-lead test cases), opus (re-spec that must resolve gate findings or rework evidence) | same | same |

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

## Mode: `next`

The default: run standalone tickets, else do the next step on the active milestone. It ends with no work
done only when the project has no standalone work and no milestone at all.

1. **Active milestone**: `checkpoint.json` `milestone.id` when set; otherwise the first milestone in
   `MILESTONES.md` with an exit criterion not `done`; otherwise the last milestone. When
   `MILESTONES.md` has no milestone section (or is missing), pick `run` when a standalone row is
   gate-eligible; otherwise take no lock, say so, point the owner at `/code-factory:new-project` or
   adding a milestone to `MILESTONES.md`, and stop.
2. **Pick the mode**, first match, and say it in one line ("next: M2 -> run"):
   - `checkpoint.json` `milestone` is set: `milestone <id>`, resuming at its step.
   - A `reports/*-rca.md` has Status `investigating`, or `waiting` on board items now answered:
     `debug <id>`.
   - A standalone row (`milestone=none`) is in a gate-eligible status, or a `tested` standalone batch is
     pending: `run`.
   - No graph row has `milestone=<id>`: `retro` when the previous milestone has every criterion
     `done` and `retro.lastRun` predates its last row reaching `integrated`; otherwise `milestone <id>`
     from step 0.
   - Any row of the milestone is in a gate-eligible status, or a `tested` batch is pending: `run`.
   - A `code` criterion has no covering ticket: `milestone <id>`, starting at step 2 (plan) when
     `design/<id>.md` exists, else step 1.
   - Every criterion is `done`, and `retro.lastRun` predates the last row reaching `integrated`:
     `retro`.
   - Otherwise: `run` (its reconcile picks up merges; the drained report names what waits on a
     human: open PRs, `ops`/`evidence` criteria, board items).
3. Take the lock under the chosen mode's name and follow that mode exactly, as if it had been asked
   for by name. A `drive` pass keeps its `drive` lock and stops at terminal picks (Mode: `drive`).

## Mode: `milestone <id>`

The milestone's exit criteria must be confirmed by the owner first. Every approval and question in
this mode goes through Owner questions: on the board when `questionBoard` is true.

**Step record**: this mode spans several owner waits, so it records where it is in `checkpoint.json`
`milestone`: `{"id": "<milestone>", "step": "<step>", "waiting": ["Q<n>", ...]}`, with `step` one
of `0 criteria`, `1 design`, `1b design approval`, `2 plan`, `2b design questions`, `3 tickets`, `4 questions`.
Write it, and commit the state, on every step change and whenever `waiting` changes, before
returning to the user. At the start of the mode, when `milestone.id` matches, resume at that step:
route answered items first, then say in one line "resuming <milestone> at step <step>; waiting on
<Q ids>", never restart from step 0. Delete `milestone` when step 4 finishes.

0. **Criteria**: read the milestone's section in `MILESTONES.md`. When its exit-criteria table has no
   filled row, draft criteria (id, criterion, kind) from its outcome, its delivery sequence, and the
   `(milestone)` items in `BACKLOG.md`, and write them there. A fix or debt item (a bug, missing
   tests, cleanup) is never an exit criterion; it becomes a standalone ticket (Backlog and standalone tickets). Ask the
   owner to confirm the criteria (Owner questions drafts them as items the owner can tap), together with the triage
   question for each untriaged backlog item and any open design choice a backlog item raises, and
   record their ids in `milestone.waiting`. On approval, go to step 1; on a reply asking for a change, edit
   the criteria as stated, then go to step 1 (the design approval shows the owner the result).
1. **Design**: launch `code-factory:designer` for the milestone. Present the contracts, extension
   points, criteria map, and owner decisions. Defaults ride in the design approval: one item whose
   lines list them, so approving the design approves them in one answer; only Owner decisions get
   items of their own. Write the owner's answers into the design (relaunch the
   designer if they change a contract) and get approval before planning (`1b design approval`). Ask
   the triage questions in step 0's round when they have not been asked, so the owner has one wait,
   not two.
2. **Plan**: launch `code-factory:planner` with the `(milestone)` backlog items the criteria cover
   as required outlines, and remove them from BACKLOG.md. The moment it returns, before anything else and even
   if the session is about to end, file each spec gap, each owner-only design question, and each outline's
   `blocked-on:` question on the board (Question board) and record their ids in `milestone.waiting`. Then present outlines,
   coverage, design questions, spec gaps, and human actions. Spec gaps go to the owner before their
   tickets are written; a `blocked-on:` outline gets its ticket once its question is answered.
   **Design questions** (`2b design questions`): when the plan lists any, relaunch the designer once
   with all of them before any ticket is written. Owner decisions it returns go to the owner with the
   spec gaps; write the answers into the design.
3. **Tickets**: on approval, launch `code-factory:ticket` per outline (Type Feature, or Chore for
   an outline that changes no visible behavior; Milestone `<id>`). Outlines that share a contract
   with an outline they depend on wait for that ticket, so they read its final names; independent
   outlines run in parallel. When ticket agents still raise questions for the designer, wait for the
   rest of the wave, then run one designer pass for all of them before the next wave starts. Add
   `draft` rows with the graph script and fill the milestone's `covered by` column.
4. **Questions**: collect every ticket's Open questions, ask the owner once, and route the answers per
   Owner answers before the first spec-gate.

## Mode: `plan`

Reconcile, triage the backlog, report. Change nothing else.

1. **Tickets to rows**: add a `draft` row for any ticket without one.
2. **Merges**: `git fetch -q origin <baseBranch>`. If the base tip equals `checkpoint.json`
   `lastBaseSha`, no PR can have merged; only check for un-drafted PRs with one `gh pr list` call.
   Otherwise one batched `gh pr list --json number,state,isDraft,mergedAt,headRefName` for the tracked
   PRs. Merged → `integrated`, then apply the ticket's `On merge` items and retire lessons (On merge).
   When the merged diff adds or changes a design doc or an API schema (such as `openapi.json`),
   delete each PROJECT.md `## Decisions` line it now states. Human review signal (`humanReviewSignal`) → `awaiting_merge`.
3. **Retire**: `$G archive <id>` each `superseded` or `discarded` row whose successor is closed, and
   each `integrated` row that no live row depends on; the script refuses a row a live row depends on.
   Prune PROJECT.md `## Decisions`: delete each line a merged design doc or the milestone design now
   states, and each line that names an integrated or closed ticket or PR. List the deleted lines in
   the report.
4. **Milestone coverage**: for each criterion in the active milestone, its covering tickets and their
   status. Flag criteria with no ticket and `ops`/`evidence` criteria with no owner action recorded.
5. **Backlog**: ask the triage question (Backlog and standalone tickets) for each untriaged `BACKLOG.md`
   item not already open on the board, and route the answers.
6. Report: graph table, ready set, in-review versus awaiting-merge split, a PR table with full URLs in
   stack order, milestone coverage, standalone rows, backlog items left, retro due or not. Write the report to `/tmp/code-factory-plan-<slug>-<timestamp>.md`.
7. Update `checkpoint.json` (`lastBaseSha`, `openPRs`).

## Mode: `run`

One pass over every gate, in this order, launching each gate's eligible tasks in parallel:

0. Reconcile: `plan` steps 1 and 2 (new tickets, merges and their `On merge` items), so the ready set
   reflects PRs merged since the last pass. With `questionBoard` true, file the triage question for
   each untriaged backlog item not already on the board (Backlog and standalone tickets); never wait on one.
1. spec-gate on `draft` and re-specced `needs_spec` tasks.
2. implementer on the ready set (one per task, each in its own worktree).
3. review on `needs_review`.
4. acceptance-test on `reviewed`.
5. Batch gate on any dependency-closed batch of `tested` tasks. Launch it as soon as such a batch
   exists, without waiting for other gates of the pass to return; tasks that reach `tested` later
   form the next batch.

Route every return per the gate table. Then report and return to the user.

## Mode: `drive`

Repeat drive passes without returning until a terminal condition. If `babysit` is true, start babysitting (below) for each
batch that opens PRs, without blocking on it. `drive once` runs a single pass and returns;
`drive-loop.sh` runs each pass that way.

A **drive pass** is `next` step 2's pick, run as that mode, unless the pick is a terminal phase:

| pick | drive |
|------|-------|
| `run` | runs |
| `debug <id>` | runs |
| `milestone <id>` resuming `checkpoint.json` `milestone` | runs, from its recorded step |
| `milestone <id>` covering a `code` criterion of a milestone that already has graph rows | runs |
| `milestone <id>` for a milestone with no graph rows and no `checkpoint.json` record (starting it) | `questionBoard` true: runs from step 0; false: terminal: **new milestone** |
| `retro` (every criterion `done`) | terminal: **milestone close** |
| no milestone in `MILESTONES.md` | terminal: **no milestone** |

So a drive takes a milestone from its criteria through design, plan, tickets, and questions, then
through the gates, and stops when the milestone closes: the retro and its proposals stay with the
owner, because they change the engine and the repo profile. With `questionBoard` true, a drive starts
the next milestone itself: step 0 files the criteria confirmation, the pass drains, and the owner's
answer resumes it at design. With `questionBoard` false, it stops before a milestone starts. Inside a drive, `milestone` follows the drive
rules for questions (Question board): it files every question of its step, records them in
`milestone.waiting`, and the pass ends instead of returning to the user. A step whose `waiting`
items are all still open changes nothing, so it drains the pass. Log each pick as
`pick: <mode> (<why>)`; a terminal pick ends the drive with `ended <HH:MM> <terminal phase>`, and
the final summary's Needs you names the mode the owner runs next (`milestone <id>` or `retro`).

Terminal conditions:

- **Terminal phase**: a pick the table marks terminal.
- **Human-stop**: tech-lead NEEDS HUMAN REVIEW, a cap hit, an owner question (filed instead when
  `questionBoard` is true, see Question board), a BLOCKER, a missing
  prerequisite, or any design ambiguity. In the final summary's Needs you, give the task, findings,
  what was tried, and what the human must decide. Leave the graph accurate.
- **Drained**: no task is in a gate-eligible status and no batch is pending. The final summary adds
  blocked tasks with reasons and milestone coverage. A drained graph with uncovered milestone
  criteria is not done: say under Needs you which criteria need tickets (`milestone <id>`) or human
  action.

A pass with no state change and no eligible work is drained. Never loop on an unchanged graph.

### Fresh-session loop

`drive` keeps one session, so its context grows pass by pass. `scripts/drive-loop.sh <PROJECT_DIR>`
instead runs each pass as a new headless `drive once` session (`claude -p`, Sonnet by default), since all
state lives in files. It stops after a pass that changes none of the graph, the board, and
`checkpoint.json` `milestone` (a terminal pick changes none of them), at a cap of
20 passes, and logs each pass's session, cost, and headline to `reports/drive-<time>.md`. When
code-factory is not installed, it loads its own plugin with `--plugin-dir`. A failed pass (CLI error,
error result, or `/code-factory:manage` not loaded) never counts as unchanged: it is retried once, and
a second failure, or a missing plugin, stops the loop with exit 1. Only one loop
runs per project. Each pass runs with `CODE_FACTORY_DRIVE_PASS=1`, so the pass's `$L release` leaves
the loop's lock in place. Use it with `questionBoard: true`, so a question waits on the board instead of
ending the loop. With `driveOnAnswer: true` too, the question bot starts the loop when the owner
answers. It waits a minute so answers sent together share a pass. An answer that arrives while a
loop runs queues one more pass, including one that arrives as the loop ends.

Keep `plan`, `retro`, and (without the board) starting a milestone in an interactive session; they need judgment the
routing table does not cover. A drive runs an open milestone's steps: the designer and planner bring
their own models, and every owner decision waits on the board. Do not put `model:` on this command to save cost: a model
switch re-reads the whole conversation with no cache hits. `/loop` reuses one session, so it does not
help either.

## Batch gate

1. **Batch**: `tested` tasks whose dependencies are all in the batch or `integrated`, either all
   standalone tasks or all of one milestone (Graph rules).
2. **Simplify**: one general-purpose agent (model `sonnet`) for the whole batch, with the task worktrees
   bottom-up. Brief: first read `${CLAUDE_PLUGIN_ROOT}/references/common.md` and load what its table
   lists for simplify (style sources and LESSONS.md), then run `/simplify` in each worktree
   in order (quality only, never undoing a style-source or LESSONS rule, plus the comment bar from
   common.md), run only unit tests, never browser or end-to-end tests, commit the trim to that task branch, then
   `git rebase` the next branch up onto the new tip before moving on. No PRs exist yet, so nothing is
   pushed. Skip `low` risk tasks. Record the new tips. The brief names the report,
   `$PROJECT_DIR/reports/batch-<first id>-<last id>-simplify-<n>.md`, with the verbatim report line
   above, since a general-purpose agent does not follow common.md's report rules unprompted.
3. **Suite**: `code-factory:suite` on the top-of-stack SHA. stale-test or
   impl-defect → rework that task; spec-gap → `needs_spec`; BLOCKER → `blocked`; environmental →
   rerun the suite once, then log an `issue:` and put it under Needs you. No PRs on a red suite.
   A runtime mismatch under Environment goes under Needs you with the install command; it does not
   block the batch.
4. **Tech-lead**: exactly one `code-factory:tech-lead` with the task-to-branch-to-base list and each
   task's risk. When every task is `low`, launch it on `sonnet` (it runs its reduced check). No
   blockers → record each PR on its row, set `in_review`, start babysitting the bottom PR if `babysit` is true. Blockers →
   human-stop: the tasks stay `tested`, and each blocker goes under Needs you with tech-lead's
   direction (filed on the board when `questionBoard` is true). The owner's answer routes per Owner
   answers: rework, re-spec, or approval to rerun the batch. NEEDS_SPEC (untested hotspots) → `needs_spec` for each named task, re-spec
   with its test cases, and the batch reruns once they are `tested` again. Not a linear stack → have the branches linearized, then rerun.
5. **Auto-merge**: when `REPO.md` `autoMerge.maxMergeRisk` is set, merge the opened PRs that qualify.

Skip tasks that already have a PR. One tech-lead run per batch.

### Auto-merge

With `autoMerge.maxMergeRisk` empty, the factory never merges or un-drafts. Otherwise a PR qualifies
when all of these hold:

- the merge risk the tech-lead wrote in its body is at or below `maxMergeRisk` (low < medium < high);
  the ticket's risk tier does not count;
- every gate passed it (review, acceptance-test or a logged skip, suite, tech-lead with no blockers),
  and no human-stop or `needs-you:` line is open on it;
- every PR below it in the stack is merged;
- with `requireChecks` true, `ci-wait.sh` exited 0 on its current head.

Merge bottom-up: `gh pr ready <n>`, then `gh pr merge <n> --<method>`, adding `--admin` when `admin`
is true. Log each merge, reconcile the row per `plan` step 2, then rebase the next PR up (Rebases)
and wait on its checks before merging it. A PR that does not qualify stays draft; list it under
Needs you with the reason.

### Rebases

When a branch under an open stack moves, launch `code-factory:rebase` with the
moved branch, its new tip, and the stack above it. Record new tips. Aborted
branches go to rework or the human.

## Mode: `babysit <PR>`

When `REPO.md` `babysit` is false, the factory never watches CI on its own: PRs stay `in_review` until a
human acts, and CI failures reach the owner through GitHub. This mode still runs when the user asks for
it by name.

No model runs while CI is in flight. Wait with a background shell command, which notifies you when it
exits:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh" <host>/<repo> <PR> <interval>   # run_in_background
```

Match the interval to CI duration (default 60s). When it exits:

- Exit 0: GREEN. Record it, move to the next PR up the stack.
- Anything else: launch one `code-factory:babysitter` with `FACTORY_DIR`,
  `PROJECT_DIR`, the PR, the expected head SHA, and `checkpoint.json` `openPRs.<PR>.rerunTally`. On
  its verdict:
  - GREEN: as above (the failure had already been retried, or there were no checks).
  - PENDING, RERAN, FIXED: persist the tally or log the fix and new SHA, then start `ci-wait.sh` again.
  - ESCALATE with a scoped defect tied to the diff: append a `## Rework` with the failing check, set the
    task `in_review → rework`, relaunch the implementer. Restart babysitting after it clears the gates.
  - ESCALATE otherwise: stop and surface it to the user.

On GREEN, merge the PR if it qualifies under Auto-merge. Otherwise never merge or un-draft.

## Mode: `retro`

Recommend it when a task hits its cap and at milestone close. It runs only in an interactive session
with the owner present: in a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), do not run it; put `retro
recommended: <why>` under Needs you and end the pass. Its questions never go on the board, even
with `questionBoard` true: the owner weighs proposals against the evidence, which a phone item cannot
carry.

1. Launch `code-factory:retro` with the window (default: since `checkpoint.json` `retro.lastRun`).
2. Present the metrics and numbered proposals grouped by layer, each with its confidence. A proposal
   whose confidence `REPO.md` `retro.autoFile` lists for its layer is filed without asking (step 3);
   absent `retro.autoFile` means `engine` and `repo` take `[high, standard]` and `project` takes `[]`.
   Discuss the rest with the owner in this session, in chat, one proposal at a time with its
   evidence. List `low` proposals without asking about each; they stay in the report unless the owner
   picks one, and a pattern that recurs in the next retro comes back with higher confidence.
3. Apply approved and auto-filed proposals:
   - **project** and **repo** layers, approved: edit the files in the state dir (or a style source,
     lint config, or exemplar in the code repo, which goes through a normal ticket and PR).
   - **repo** layer, auto-filed: add a `BACKLOG.md` item (Backlog) with the file, the exact edit,
     the evidence, and `retro <date>, <confidence>`. Log `retro-backlog: <title>`.
   - **engine** layer, approved or auto-filed: file the report's issue draft:
     `gh issue create -R <repo> --title "<title>" --body-file <draft>`, where `<repo>` is the `OWNER/REPO` of
     `git -C ${CLAUDE_PLUGIN_ROOT} remote get-url origin` and is `NicholasKChoi/code-factory` when
     the plugin has no git remote. Log `engine-issue: <URL> <title>`. Never edit plugin files from a
     project session, even when the fix is one line. If `gh` fails, put the draft under Needs you.
   List every auto-filed proposal in the final summary so the owner sees what was filed.
4. Set `retro.lastRun` to today and the state-branch SHA, commit.

## Mode: `debug <bug>`

For a bug whose cause is unknown, typically one that shows only in a deployed environment. `<bug>` is
a BACKLOG.md entry, a description with what the owner saw, or the id of an open RCA. The loop's state
is `$PROJECT_DIR/reports/<id>-rca.md` (template `${CLAUDE_PLUGIN_ROOT}/templates/RCA.md`); with
`questionBoard` true each owner step waits on the board, and with `driveOnAnswer` the answer starts
the next pass.

1. **Open**: for a new bug, take the next ticket id (the fix ticket reuses it) and remove its
   BACKLOG.md entry once the RCA holds the symptom and evidence.
2. **Pass**: launch `code-factory:debugger` (Opus) with the id, the RCA path, the symptom and evidence
   for a new bug, and every `repro` answer since the last pass with its `Attached:` paths. Delete
   each answered item once passed (Question board). Route the verdict:
   - **CONFIRMED**: launch `code-factory:ticket` (Type Bug, Milestone `none`, Source the RCA path),
     then add the standalone row (`$G add ... milestone=none criteria=none status=draft`) and spec-gate as usual. Delete the diagnostic branch
     (`git push origin --delete debug/<id>`, `git branch -D debug/<id>`; its preview goes with it) and
     write the ticket path into the RCA's `Ticket` line. Log `debug: <id> confirmed -> <ticket>`.
   - **NEXT**: run another pass.
   - **WAITING**: file the drafted question (`$B add ... kind=repro blocks=<id>`), write its `Q<n>`
     into the RCA Status (`waiting Q<n>`), and end the mode; in `drive` the pass drains on it.
     Without the board, ask it in chat and stop.
   - **ESCALATE**: set Status `escalated` and put the RCA under Needs you.
3. **Caps**: 6 debugger passes and 3 `repro` round trips per bug, counted in the RCA header. At
   either cap, set Status `escalated` and put the RCA, what it rules out, and the top hypothesis
   under Needs you.
4. Commit the state after every pass.

Agents never sign in anywhere. A step that needs credentials, production, or the owner's device is a
`repro` item. Anything that would change production (promote, redeploy, a production env var or
data) is a `confirmation` item the owner approves and runs; the debugger never does it.

## Mode: `status`

Read-only: graph table, ready set, standalone rows, untriaged backlog items, open human-stops, milestone
coverage, a `milestone` mode in
progress (`checkpoint.json` `milestone`: its step and the `Q<n>` it waits on), retire-eligible rows,
retro due.
Change nothing; recommend `plan` when cleanup is due.

## Rules

- Never launch a task before its dependencies allow it.
- When scope or design is ambiguous, ask the owner; with `questionBoard` true, file it on the board
  and only the work it blocks waits (Question board). Never let an agent answer an open question.
- Never open a PR outside the tech-lead gate. Never merge or un-draft except under Auto-merge.
- An agent that returns without its output (its report, or the design, plan, or retro file; common.md,
  Reports), or whose summary has no verdict, is rerun once with the same inputs; log an `issue:`. If the rerun also has no report,
  stop that step and put it under Needs you.
- Agents verify their own claims; you verify agent claims that drive a state change (a SHA exists, a PR
  exists) before recording them.

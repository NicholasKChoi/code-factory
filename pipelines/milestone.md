# Pipeline: milestone

New behavior that needs exit criteria and a design. A project's first milestone starts at `project`
(`manage <slug>` for a new slug); every later one starts at `0 criteria` (`manage milestone <id>`, or
`next`).

Intake: `(milestone)` items in `$FACTORY_DIR/BACKLOG.md` feed the criteria (stage 0) and the planner
(stage 2).

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| discover | discovery (`milestone`; `discovery.md`) | none; its items get triage unless `discovery.autoFile` takes them | runs |
| `project` | | interview, invariants (in chat) | interactive |
| `0 criteria` | research (frame) | confirm the exit criteria; any triage question intake has not filed | `board` when it starts a milestone; `runs` when resumed; `chat`* |
| `1 design` | designer | the design's owner decisions | runs; `chat`* |
| `1b design approval` | | approve the design and its defaults | runs; `chat`* |
| `2 plan` | planner | spec gaps, `blocked-on:` questions | runs; `chat`* |
| `2b design questions` | designer | owner decisions it returns | runs; `chat`* |
| `3 tickets` | ticket | | runs |
| `4 questions` | | the tickets' open questions | runs |
| delivery | the gates (manage.md Gate order) | per gate | runs |
| close | | | interactive: the retro pipeline |

**Question budget**: the owner answers at most `PROJECT.md` `maxOpenQuestions` items at once
(manage.md Question board, Cap). Each stage below that files questions sizes them to the free slots,
`$B free` when it starts (at least 1; `none`: no limit): it passes the number to its agent as
`questionSlots`, and the agent settles the rest as stated defaults the approval item lists, or, when
a milestone needs more owner decisions than that, proposes a split. A split moves whole criteria to a
new `M<n+1>` section; the confirmation item says which. Anything filed past the slots still queues
(board.py), so a slip costs time, not a flood.

The milestone's exit criteria must be confirmed by the owner first. Every approval and question goes
through Owner questions: on the board when `questionBoard` is true.

**Design stages in chat** (`chat`* above): when `PROJECT.md` `designQuestions` is `chat`, stages
`0 criteria` through `2b design questions` ask every owner question in chat (manage.md Owner
questions, the `AskUserQuestion` polls) even when `questionBoard` is true, file nothing on the board
for them, and record no `milestone.waiting` ids; the step record still tracks the stage. They run
only with the owner present: a drive pass, or any session with no owner at the terminal, stops
before them (manage.md Mode: `drive`, terminal phase **design**). Stage `3 tickets` on asks per
`questionBoard` again, so stage 4's ticket questions go to the board. A missing field means `board`.

In these stages the session does the designer's work itself instead of launching
`code-factory:designer`, so an ambiguity costs one question, not a guess or an owner decision held
for the end. Follow `${CLAUDE_PLUGIN_ROOT}/agents/designer.md` (Explore, Write, Check before
reporting) as your own instructions and write `design/<milestone>.md`. Ask the owner as soon as a
question comes up whose answer would change a contract, a seam, or a criterion's scope, a few at a
time per Owner questions; settle the rest as Defaults. Send broad code reading (where a seam lives,
who calls a function, how a module is laid out) to an `Explore` agent with a narrow question and
keep only its answer, so the design does not fill the session's context. Run the
`check milestone-stage` context check (manage.md) before starting the design as before a launch.
The planner (stage 2) is still launched as an agent.

**Step record**: the pipeline spans several owner waits, so it records where it is in
`checkpoint.json` `milestone`: `{"id": "<milestone>", "step": "<stage>", "waiting": ["Q<n>", ...]}`,
for stages `0 criteria` through `4 questions`. Write it, and commit the state, on every stage change
and whenever `waiting` changes, before returning to the user. At the start of the mode, when
`milestone.id` matches, resume at that stage: route answered items first, then say in one line
"resuming <milestone> at step <stage>; waiting on <Q ids>", never restart from stage 0. Delete
`milestone` when stage 4 finishes.

## project

Runs only from `manage <slug>` for a slug with no project yet, in an interactive session: no `PROJECT_DIR` and no
board exist yet, so every question here is asked in chat. `PROJECT_DIR` is
`$FACTORY_DIR/projects/<slug>`.

1. **Interview.** Ask in small groups, and accept a pasted design doc or link in place of answers.
   Read any doc they point at before asking more.
   1. Title, one-paragraph purpose, owner, components involved.
   2. Ticket id prefix and branch prefix (suggest from the title).
   3. Invariants: show `$FACTORY_DIR/INVARIANTS.md` (rules every project already shares) and ask what
      this project adds. For each, the paths it guards and the likely way it gets broken.
   4. Key surfaces beyond those in `$FACTORY_DIR/CONTEXT.md`: schemas, APIs, metrics, config with
      exact names.
   5. This project's out of scope, and open questions the owner has not decided.
   6. First milestone: outcome, delivery sequence, safety concerns. Do not ask for exit criteria;
      stage 0 drafts them.

   Do not invent answers. Leave a section with a TODO marker when the owner has none yet. If
   `$FACTORY_DIR/BACKLOG.md` has items, show them and ask which belong to this project; tag those
   `(milestone)` (manage.md Backlog intake).
2. **Scaffold.** Copy `PROJECT.md`, `MILESTONES.md`, and `TASK-GRAPH.md` from
   `${CLAUDE_PLUGIN_ROOT}/templates/` into `$PROJECT_DIR/` and fill them; purpose, decisions, open
   questions, and this project's out of scope go in the PROJECT.md body. M1 gets its outcome,
   delivery sequence, and safety notes, with an empty exit-criteria table. Create `tickets/`,
   `plans/`, `design/`, `retros/`, `reports/`, and `checkpoint.json` containing
   `{"openPRs": {}, "retro": {}, "milestone": {"id": "M1", "step": "0 criteria", "waiting": []}}`.

   What is true of the code goes in the repo layer, shared with every project: append the new
   invariants to `$FACTORY_DIR/INVARIANTS.md`, key surfaces and design docs to
   `$FACTORY_DIR/CONTEXT.md`, and repo-wide out of scope to its Out of scope section. Copy any of
   these, or `spec-checklist.md`, from the templates first if missing. Give each new invariant a
   `Paths:` line, and turn each into a `$FACTORY_DIR/spec-checklist.md` item phrased as something
   checkable in a diff, with the same `Paths:`.

   Show the user the invariants you added and ask them to confirm.
3. **Board.** When `~/.config/code-factory/discord.env` exists, set `questionBoard: true` in
   PROJECT.md: from stage 0 on, the first milestone asks on the board like any other, so the owner
   can leave the terminal now. Without the file, leave it false and mention `${CLAUDE_PLUGIN_ROOT}/docs/guide.md`, Answering
   questions from Discord.
4. **Commit** the state dir (`code-factory: new project <slug>`) and push if `pushState` is true.
   Then take the manager lock (manage.md Manager lock) and go on to stage 0 in this session.
5. **First milestone discovery**, unless `REPO.md` `discovery.milestone` is `""`: launch the
   `milestone` discovery scanner in the background (`discovery.md`, First runs) while stage 0 runs,
   so its web research does not hold up the interview's follow-through. When it returns, file and
   record its items (`discovery.md` steps 2 and 3); they are asked at the next triage, so ideas that
   belong in M1 can still join its criteria.

## 0 criteria

When `MILESTONES.md` has no section for the milestone (`next` picked the next milestone after the
last one closed), append one first, in the template's form
(`${CLAUDE_PLUGIN_ROOT}/templates/MILESTONES.md`): `## <id>: <outcome in one line>`, the
**Outcome**, and an exit-criteria table with no filled row, all drawn from the `(milestone)` items
in `BACKLOG.md`. When those items pull in different directions, take the one the milestone scanner
or the owner ranked first and leave the rest for a later milestone; the criteria confirmation shows
the owner which items it took.

Read the milestone's section in `MILESTONES.md`. When its exit-criteria table has no filled row,
draft criteria (id, criterion, kind) from its outcome, its delivery sequence, and the `(milestone)`
items in `BACKLOG.md`, and write them there. Size the milestone to the question budget: criteria
whose design is likely to need no more owner decisions than `maxOpenQuestions`, so later stages fit;
leave further items for the next milestone. A fix or debt item (a bug, missing tests, cleanup) is
never an exit criterion; it becomes a standalone ticket (`standalone.md`). Ask the owner to confirm
the criteria (Owner questions drafts them as items the owner can tap), together with any triage
question backlog intake has not already filed or tagged this pass (manage.md Backlog intake; a named
`milestone <id>` that starts a milestone runs intake here) and any open design choice a backlog item
raises, so the owner has one wait, and record
their ids in `milestone.waiting`. On approval, go to stage 1; on a reply asking for a change, edit
the criteria as stated, then go to stage 1 (the design approval shows the owner the result).

## 1 design, 1b design approval

Launch `code-factory:designer` (under `designQuestions: chat`, write the design in the session:
Design stages in chat) for the milestone with `questionSlots` (Question budget, above;
the design approval itself takes one slot, so pass one less, at least 1). Present the contracts, extension points, criteria
map, and owner decisions. Defaults ride in the design approval: one item whose lines list them, so
approving the design approves them in one answer; only Owner decisions get items of their own. Write
the owner's answers into the design (relaunch the designer if they change a contract) and get
approval before planning (`1b design approval`). Design approval asks no triage question; backlog
intake (manage.md Backlog intake) files, tags, or asks them.

## 2 plan, 2b design questions

Launch `code-factory:planner` with the `(milestone)` backlog items the criteria cover as required
outlines and `questionSlots` (Question budget, above), and remove them from BACKLOG.md. The moment it returns, before anything else and even if
the session is about to end, file each spec gap, each owner-only design question, and each outline's
`blocked-on:` question on the board (manage.md Question board; in chat instead under `designQuestions: chat`) and record their ids in
`milestone.waiting`. Then present outlines, coverage, design questions, spec gaps, and human
actions. Spec gaps go to the owner before their tickets are written; a `blocked-on:` outline gets its
ticket once its question is answered.

**Design questions** (`2b design questions`): when the plan lists any, relaunch the designer once
with all of them before any ticket is written (under `designQuestions: chat`, answer them in the
session instead, asking the owner as they come up). Owner decisions it returns go to the owner with the
spec gaps; write the answers into the design.

## 3 tickets

On approval, launch `code-factory:ticket` per outline (Type Feature, or Chore for an outline that
changes no visible behavior; Milestone `<id>`). Assign ids `<idPrefix>-<nnn>` upward in dependency
order. Outlines that share a contract with an outline they depend on wait for that ticket, so they
read its final names; independent outlines run in parallel. When ticket agents still raise questions
for the designer, wait for the rest of the wave, then run one designer pass for all of them before
the next wave starts. Add `draft` rows with the graph script and fill the milestone's `covered by`
column.

## 4 questions

Collect every ticket's Open questions, ask the owner once, and route the answers per Owner answers
before the first spec-gate. File at most `$B free` items, bundling questions the owner would answer
alike (template rules); the rest queue (board.py) and their tickets wait for them.

## delivery and close

The tickets go through the shared gates (manage.md `run`, Gate order, Batch gate). When a merge marks
the last exit criterion `done`, the milestone closes: `next` picks `retro` (`retro.md`), which a
drive leaves to the owner. Once `retro-gather.py trigger` no longer prints `retro: yes` (the retro's
`record` moved `retro.sha` past every integration of the milestone), `next` starts the next milestone
at stage 0 when `BACKLOG.md` holds a `(milestone)` item (manage.md Mode: `next`, Next milestone); stage 0 writes its
section.

## Design ahead

`manage design-ahead [<id>]` runs stages `0 criteria` through `1b design approval` for the milestone
after the one in delivery, while the manager (an interactive session or a drive) keeps delivering it.
It needs the owner at the terminal: under `claude -p` or `CODE_FACTORY_DRIVE_PASS=1`, end with
`blocked: design-ahead needs an interactive session`. `next` never picks it.

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/design-ahead.py" start $PROJECT_DIR [<id>]` names the
   milestone and its step (its header is the contract). `refused:` (exit 3): tell the owner the
   reason and stop; any other non-zero exit: report its error and stop.
2. Take the design-lane lock: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" acquire --lane design
   $PROJECT_DIR "design-ahead <id>"`, with no `--wait`. It never waits on the manager lock and the
   manager never waits on it. `HELD`: another design-ahead session runs; stop as Manager lock says.
   Record phases and release the same way, each with `--lane design` after the subcommand; release
   is the mode's last command.
3. Run the stages above for `<id>` from the printed step, with these differences, since the manager
   still owns the rest of the project's state:
   - Every owner question goes in chat, as in Design stages in chat, whatever `designQuestions`
     says: file nothing on the board, and write the design in the session.
   - Write only `MILESTONES.md` (the `<id>` section) and `design/<id>.md`. Run no backlog intake and
     ask no triage question; read the `(milestone)` items for the criteria, and leave them in
     `BACKLOG.md`. Never write `checkpoint.json`, `TASK-GRAPH.md`, `PROJECT.md`, or `QUESTIONS.md`.
   - Record each stage change with `design-ahead.py record $PROJECT_DIR <id> "<step>"`, in place of
     the step record, then commit with `design-ahead.py commit $PROJECT_DIR "code-factory: design
     ahead <id>: <step>"` (never a plain state commit, which would take the manager's work), and
     push the state branch when `pushState` is true.
   - On design approval, record step `2 plan` and stop: planning waits for the delivery milestone to
     close, since its tickets would join the manager's graph.
4. Final summary: the milestone, the step reached, and that the manager resumes it there once the
   delivery milestone closes.

**Adopting it**: when the manager starts a milestone with no `checkpoint.json` `milestone` record
(Mode: `milestone <id>`), it first runs `design-ahead.py adopt $PROJECT_DIR <id>` under its own
lock. `step: <step>`: start at that step (adopt moved the record into `checkpoint.json`; commit the
state). `held ...` (exit 3): a design-ahead session is still working on it; stop the mode, with the
`held` line under Needs you, as a `wait` pick stops (in a drive, the Drained end). A milestone adopted at `2 plan`
was designed while the previous one was still merging: pass the planner that fact, so it reports
each design name the code no longer matches as a design question (`2b design questions`).

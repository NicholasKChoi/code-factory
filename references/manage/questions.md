# manage.md: Owner questions, the question board, and owner answers

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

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
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next.py" "$PROJECT_DIR" report <ticket id or milestone id> research <launches>`,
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

When `questionBoard` is true, every owner question, decision or confirmation, in every
mode but `retro` and the milestone design stages under `designQuestions: chat`, goes through
`$PROJECT_DIR/QUESTIONS.md`, never through an `AskUserQuestion` poll, even when the owner is in this session. Edit it only through the board script;
if it is missing, copy `${CLAUDE_PLUGIN_ROOT}/templates/QUESTIONS.md` there and put the project title
in its heading.

```bash
B="python3 ${CLAUDE_PLUGIN_ROOT}/bot/board.py $PROJECT_DIR/QUESTIONS.md"
printf '%s\n' "<why it is asked>" "- <finding, with numbers>" |
  $B add question="<one line>" kind=decision blocks=<ids> \
    options="A) <option>: <tradeoff> | B) <option>: <tradeoff>" \
    recommendation="<letter>: <why>" research=reports/<file>.md
```

- **This session in chat**: `questionBoard: false (CODE_FACTORY_QUESTIONS=chat)` (manage.md, Talking to the
  user) is false for this session only. Start no bot, file nothing, and leave `PROJECT.md` as it is.
  When `QUESTIONS.md` exists, other sessions still file there: do the start-of-mode check, Chat answers,
  and the Closing board check below, and name each open `Q<n>` to the owner once, to answer here or there.
- **Bot**: at the start of every mode but `status`, run
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py" start --respect-manual $PROJECT_DIR/QUESTIONS.md`
  (its header is the contract). Exit 0,
  a skip or `skipped:` line included, is success: no `issue:`, nothing under Needs you. A
  `normal-shell:` line (exit 4) or a `needs-you:` line (exit 5): put the command after that line under
  Needs you, to run from a shell outside Claude Code (Mode `drive`, Handoffs), and log no `issue:`. On any other failure, log an `issue:` with its message and keep filing on the board; the bot
  posts the items once it runs. Under Needs you put the setup (`${CLAUDE_PLUGIN_ROOT}/docs/guide.md`,
  Answering questions from Discord) when settings are missing, or, when the bot cannot log in, the
  start command to run from a normal shell:
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py" start $PROJECT_DIR/QUESTIONS.md`.
- **Cap**: `PROJECT.md` `maxOpenQuestions` bounds the items open at once; `board.py`'s docstring is the
  contract for the cap, `queued` items, and their promotion. Stages that raise several
  questions at once size them to the free slots, `$B free` (a number, or `none`): backlog intake,
  discovery, and each milestone stage (their sections say how). Pass `priority=high` on an item that
  blocks a task already in the gates, `low` on one nothing waits on.
- **Filing**: file each owner question with `$B add` after its research. On a triage question for one backlog
  item add `backlog=<its line in BACKLOG.md>`, and on an owner check of one exit criterion
  `criterion=<id>` with the option `A) Done: <what was checked>`: a tap then needs no session (`scripts/answers.py`). File the research agent's
  drafted items as written. A `repro` item's body is the debugger's numbered steps (the debug pipeline). Each item stands alone on
  a phone (the template's rules). Add the report's link: call
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py" state "$FACTORY_DIR" $PROJECT_DIR/reports/<file>.md`
  (absolute, not the `research=` form) in its own Bash call. On exit 0 append the URL to the drafted
  `links=`, deduped, last, dropped at the Links rule's limit; on exit 3 file without it. If the `add`
  with `links=` fails, file it once more without and log an `issue:`. Skip a question `$B list` already
  shows open or queued for the same task or milestone. Log `needs-you: Q<n> <question>`, and name each
  new `Q<n>` with its question in one chat line. When routing an owner answer files a follow-up
  question, add it with `followup=<id of the answered item>` before you `$B delete` the answered item:
  the bot posts it in that item's Discord thread and keeps the thread open. The bot reconciles on every
  board write, so a delete it reconciles first closes the thread and the follow-up gets a new one.
- **`run`, `drive`, `babysit`, `merge`**: never stop for a question. The tasks it blocks wait; keep working
  on everything else. A pass whose remaining work all waits on the board, open or queued, is
  drained; list each open `Q<n>` under Needs you, and the queued count in one line.
- **`milestone`**: file every question of the step at once, finish the work that does not depend on
  them, then return to the user with the open `Q<n>` list and stop (inside a `drive`, end the pass
  instead; see Mode: `drive`). The next turn, or the next run of the mode, picks up the answers with
  `$B list`. Never sleep or loop on the board.
- **Chat answers**: when the owner answers an open item in chat, record it with
  `printf '%s\n' "<answer>" | $B answer <id> chat`, then route and delete it like a board answer.
- **Closing board check**: after the mode's last step and as the first step of the Final summary
  order (also when a `drive once` pass or a `milestone` step ends on open questions), run `$B list`
  again and route every item answered since, as below: an answer that arrives while you hold the lock
  starts no pass of its own. If one unblocks work, do that work before ending; never report an item
  open that the list shows answered.
- **At the start of every mode, and of every turn that resumes one**, `$B list`; in a drive pass,
  a `why:` from `next.py` naming answered board items triggers it as well. For each `answered` item, `$B get <id>`, route the answer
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
  the model `model.py` prints for `ticket <risk> --respec mechanical|other`, Risk and model choice). The
  ticket author folds it into Scope and Acceptance criteria and deletes the question. Never paste an
  answer into a ticket's Open questions section and leave the body as it was. When the ticket is
  `needs_spec`, first run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/next.py" "$PROJECT_DIR" gaps <id>`:
  - It prints a path: that spec-gate report's `## Spec gaps` are not folded in yet. Pass those gaps
    together with the answer in the one re-spec launch, so one re-spec closes both (`--respec
    mechanical` when the answer comes with only `[mechanical]` gaps). Gaps tagged `[owner]` that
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
- **Holds a merge**: `- merge hold <ticket or milestone ids>: <why> (owner, <date>)` in the same section, in that form:
  the pass driver reads it, and any other line there about merging stops every merge it would make. Delete
  the line when the owner lifts the hold.

When the answers touch several tickets, collect them all first, then launch the re-specs together,
then the spec check (Gate order).

Hold re-specs while a designer pass is running or another is queued. Once the last one returns,
re-spec each affected ticket once with every change since its last re-spec, so no ticket is
rewritten once per designer pass. Never message a running agent to change its task; let it finish
and re-spec.

Do not append notes sections to tickets. A non-blocking gate note that changes what the implementer
does on this ticket goes in through a re-spec; one outside the ticket's scope goes to BACKLOG.md
(Backlog intake); any other is dropped.

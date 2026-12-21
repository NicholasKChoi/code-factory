# manage.md: Mode drive: the drive loop, the open-PR pass, the fresh-session loop, and driver handoffs

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

### Driver handoff

The pass driver (`${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`, Fresh-session loop) writes
`$PROJECT_DIR/reports/driver-handoff.md` for each item it met off its fast path after it began changing state, and exits 10 at its
prescan while that file exists, so every later driver pass falls back to a session until the lines
are routed. Route it in `run`, and in every `drive` pass before its `next` step 2 pick, under the lock,
right after the mode opens its run log (Run log) and before any other mode work. No other mode
routes it; `status` lists it. First, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" list "$PROJECT_DIR"
```

`driver-handoff.py`'s docstring is the contract for the line grammar
(`h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`, the report relative to `$PROJECT_DIR`) and for
the exits of `list`, `route`, and `done`. Act on `list`'s exit:

- Exit 1: nothing to do.
- Exit 0 or 3: route each `line:` in order, as below. Exit 3 also logs an `issue:` and puts the
  `malformed:` lines under Needs you (Mode: `drive`, Handoffs); the owner fixes them in the file.
- Exit 2 or any other: log an `issue:` naming the exit and the script's message, put it under Needs
  you, and route nothing. A denied call follows Plugin script calls, Denied call.

Per `line:`, first the decision (`route` changes no file), on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" route "$PROJECT_DIR" <key> [<pr state>]
```

For a `ci` or `auto-merge` line, first run `gh pr view <n> --repo <host>/<repo> --json state` for
the why's `#<n>` and pass its `state` field as `<pr state>` (none for the other kinds); when that `gh`
call fails, log an `issue:`, keep the line for the next pass, and go on to the next line. Act on what
`route` prints:

- `retire: <key> <reason>`: retire the line (`done`, below) with no routing, and log the reason.
- `relaunch: <key> <id>` or `route: <key> <kind> [#<n>]`: the routing below for the line's kind.
- Exit 1 (the line is gone): log an `issue:` and go on to the next line.
- Any other exit or a denied call: log an `issue:` naming the exit and the script's message, put it
  under Needs you, keep the line, and go on to the next line.

Routing by kind, one routing per line (a batch line is one batch return):

- `return`: route the report as if `<agent>` had just returned it, per Gate order and that gate's
  routing (Rework in place, Re-spec route, Batch gate, Rules), reading its verdict block. The driver
  already made two state changes: a suite `fail: spec-gap` line's row is `needs_spec` (the routing's own
  `needs_spec` step finds it made), and a batch tech-lead line's rows already `in_review` are not routed
  again, only rows still `tested`.
- `error`: the driver already made its rerun, so Rules' second-failure branch applies: an `issue:`
  naming the line's why, and the item under Needs you; no relaunch.
- `state` (`relaunch:`; the driver set the row `in_progress` before an implementer launch it skipped,
  stopped, or left in flight): launch the implementer as Gate order does for a `ready` or `rework` row,
  on the row's recorded branch, resuming its existing checkout (Checkouts), and route its return per
  Gate order.
- `ci` (`route: <key> ci #<n>`): Mode `babysit` for PR `#<n>` from its `start` call, so the wait runs
  again, since the head may have moved.
- `auto-merge` (`route: <key> auto-merge #<n>`): Auto-merge for PR `#<n>`, caller `batch` (with `requireChecks`
  true, first open-PR pass step 3's `checks-evidence.sh` call).

Log one line per handoff line, `handoff <key> <id> <kind>: <routing>` (for a retired line, the
reason). Retire each line with, on its own:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" done "$PROJECT_DIR" <key>
```

When it runs, per kind, so a pass that stops partway loses no line:

- A line `route` printed `retire:` for: first, before anything else; it routes nothing.
- `return`, `error`: as soon as the routing has recorded its state change (graph row, ticket, board
  item, or Needs you item) and before any agent launch it starts.
- `state` (`relaunch:`): after the relaunched implementer's return is routed (the row has left
  `in_progress`).
- `ci`, `auto-merge` (`route:`): after the routing ends for that PR this pass. For `ci`, babysit has
  ended with any result (an ESCALATE with a scoped defect: before its implementer launch starts). For
  `auto-merge`, the merge outcome is recorded: a merge reconciled, a decline logged, or the PR listed
  under Needs you as not qualifying.

No script sees the manager's launches, so this timing is prose. A repeat after a stop meets `route`
again, and a second `done` of a key is a no-op. A repeated `ci` routing may launch a second babysitter
on a PR that is still red, which is accepted.

`done` exit 0: go on. Exit 1 (no such line or no file): log an `issue:` and go on. Any other non-zero
exit or a denied call: log an `issue:`, put it under Needs you, start no launch of that line's routing,
and route no further line this pass. The last `done` deletes the file; the deletion lands in the pass's
state commit (Commits).

## Mode: `drive`

Repeat drive passes without returning until a terminal condition. If `babysit` is true, start babysitting (below) for each batch that opens or updates PRs (for a stack whose update push runs Rebases, through its `babysit` action), without blocking on it, except in a pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass), where the CI wait runs in the foreground (Mode `babysit`); an interactive or single-session `drive`, and a `drive once` typed in an interactive session, do not set it and wait in the background. `drive once` runs a single pass and returns; `drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop).

A **drive pass** is `next` step 2's pick, run as that mode with backlog intake once per pass (Backlog
intake, terminal picks included), unless the pipeline stage the pick
would run ends the drive: its `drive` column (Pipelines) says `interactive`, `board` while
`questionBoard` is false, or `chat` while `PROJECT.md` `designQuestions` is `chat` (milestone stages
`0 criteria` through `2b design questions`; terminal phase **design**; its handoff, filed with `blocks=<milestone id>`, names the command to
run in an interactive session, Handoffs). That gives:

| pick | stage | drive |
|------|-------|-------|
| `run` | standalone ticket, delivery | runs |
| `merge` | open-PR retry (Mode: `merge`), then its `then:` pick's row | runs |
| `debug <id>` or `debug <item>` | debug open, pass | runs |
| `discover` | discover | runs (`next.sh` skips it in a `drive-loop.sh` pass; its header says why) |
| `milestone <id>` resuming `checkpoint.json` `milestone` | its recorded stage | runs; `designQuestions: chat` at a stage before `3 tickets`: terminal: **design** |
| `milestone <id>` covering a `code` criterion of a milestone that already has graph rows | `1 design` or `2 plan` | runs; `designQuestions: chat`: terminal: **design** |
| `milestone <id>` for a milestone with no graph rows and no `checkpoint.json` record (starting it) | `0 criteria` (`board`) | `questionBoard` true: runs; false: terminal: **new milestone**; `designQuestions: chat`: terminal: **design** |
| `retro`, from either `next` step 2 `retro` branch (`retro-gather.sh trigger` printed `retro: yes <m> closing` or `retro: yes <m> opening`) | retro (`interactive`) | the open-PR pass (below), then terminal: **milestone close** |
| no milestone in `MILESTONES.md` | milestone `project` (`interactive`) | terminal: **no milestone** |

So a drive takes a milestone from its criteria through design, plan, tickets, and questions, then
through the gates, and stops when the milestone closes: the retro stays with the owner, because it
changes the engine and the repo profile. `retro` is terminal only for the milestone pipeline: gate-eligible standalone, docs, and debug work still runs while a retro is
pending (`next` picks it as `run` or `debug` before `retro`), open PRs are
reconciled by every `run` and `merge` pick, every open PR by the open-PR pass, and the next milestone
does not start while `retro-gather.sh trigger` prints `retro: yes`. With `questionBoard` true and `designQuestions` not `chat`, a drive starts the next milestone itself: stage 0 files the
criteria confirmation, the pass drains, and the owner's
answer resumes it at design. With `questionBoard` false, it stops before a milestone starts. Inside a drive, `milestone` follows the drive
rules for questions (Question board): it files every question of its stage, records them in
`milestone.waiting`, and the pass ends instead of returning to the user. Log each pick as
`pick: <mode> (<why>)`; a terminal pick ends the drive through the Final summary order, whose `ended`
line carries the terminal phase, and the final summary's Needs you names the mode the owner runs next (`milestone <id>` or `retro`).

Terminal conditions:

- **Terminal phase**: a pick the table marks terminal.
- **Human-stop**: tech-lead `verdict: NEEDS_HUMAN_REVIEW`, a cap hit, an owner question (filed instead when
  `questionBoard` is true, see Question board), a BLOCKER, a missing
  prerequisite, or any design ambiguity. In the final summary's Needs you, give the task, findings,
  what was tried, and what the human must decide. Leave the graph accurate.
- **Drained**: no task is in a gate-eligible status, no batch is pending, and no merge candidate is
  left for this pass to retry (`next` picks `merge` while one fires). The final summary adds
  blocked tasks with reasons and milestone coverage. A drained graph with uncovered milestone
  criteria is not done: say under Needs you which criteria need tickets (`milestone <id>`) or human
  action.
- **Context cap**: the pass ended at a context cap checkpoint over the cap (Files), with
  `ended <HH:MM> context cap`. It is not a human-stop, unlike a rework cap hit (Cap), and files no
  handoff of its own; other Needs you items of the pass still follow Handoffs.
- **Usage cap**: the pass ended at an `Agent` denial for plan usage at the loop's usage cap, with
  `ended <HH:MM> usage cap`. Like context cap, it is not a human-stop and files no handoff of its own;
  the loop waits for the usage window to reset and resumes.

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

1. **Reconcile**: `run` step 0, exactly as `run` does it. A milestone PR found merged starts no
   milestone stage and runs no gate. A `(rebase)` rework that reconcile's base-behind caller sets (Rebases) is not run here: its
   implementer or docs agent waits for a later pass that runs gates.
2. **Skip in-flight babysitting**: within a single-session `drive`, a candidate whose babysitting
   started earlier in this session and has not returned its verdict is skipped, with
   `open-pr: #<n> skipped (babysit in flight)` logged; babysit's own GREEN merges it under
   Auto-merge (Mode `babysit`'s `qualify` action). A pass run with `CODE_FACTORY_DRIVE_PASS=1` (each `drive-loop.sh` pass) is a new session, so it skips none.
   When the pass reached this `retro` through Mode `merge` (`then: continue`), it starts here, after
   the reconcile and intake Mode `merge` ran, and skips steps 2 to 5 for every PR Mode `merge` step 3
   considered this pass, logging `open-pr: #<n> skipped (merge considered)`, so no PR gets a second
   Auto-merge consideration or a second `checks-evidence.sh` wait in one pass; every other candidate
   still gets them, and step 6 does not run again.
3. **Auto-merge** (`maxMergeRisk` set) each other candidate still open: one `merge.sh qualify` call
   per candidate (caller `open-pr`), then Auto-merge's exit table. You supply `<gate>` from the row's
   status, the ticket, and the project's run logs (`reports/run-*.md`), with open stale-body
   `needs-you:` lines as `stale-body.sh open` prints them and decline lines never open; and, with
   `requireChecks` true, `<checks>` from this call, once per candidate, in the foreground with a Bash
   tool timeout of 6 minutes (above its 5-minute bound):
   `bash "${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh" <host>/<repo> <PR> <recorded head> "$PROJECT_DIR"`,
   with the recorded head from `openPRs.<PR>.headSha` (`""` when none). Its header is the contract
   (what it judges, when a logged GREEN counts, each exit). Exit 5, the config exit, also logs an
   `issue:` naming the `autoMerge.requiredChecks` value as an owner mistake to fix in REPO.md and adds
   a handoff item (Needs you outside a drive pass). With `requireChecks` false, `<checks>` is `none`.

   Launch no babysitter, no agent but in steps 1 and 4, and run no gate in this pass.
4. **Merged**: a candidate that merges is reconciled as Auto-merge exit 0 says. Open PRs above
   it get Rebases' Auto-merge caller (its rebase-agent launches and abort rules; a `(rebase)` rework
   waits for a gate pass) and are not waited on, judged, or merged this pass.
5. **Not qualified**: a candidate that does not qualify, or whose `merge.sh run` declines it, is
   logged (the lines `qualify` or `merge.sh decline` printed) and listed per Auto-merge (Decline line), and keeps the state Auto-merge gives it; with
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
(`--lean` for `drive once lean` passes, Lean) instead runs each pass as a new headless `drive once`
session, except under the pass driver below. Its header is the contract for everything else it does. Use it with `questionBoard: true`, so a question waits on the board instead of
ending the loop; with `driveOnAnswer: true` too, the question bot starts it when the owner answers.

**Pass driver** (`REPO.md` `passDriver: script`): a pass of a loop without `--lean` whose `next.sh` pick is `run` runs
`${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py` with no manager session (its header is the contract). A driver exit 10 (needs-manager)
starts a `drive once` session in the same pass, which routes the handoff at load (Driver handoff).

Keep every stage a pipeline marks `interactive` (a new project, retro), and, without the
board, starting a milestone in an interactive session; they need judgment the routing table does
not cover. Do not put `model:` on this command to save cost: a model
switch re-reads the whole conversation with no cache hits.

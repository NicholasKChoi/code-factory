# ENG-155: Route the driver handoff in the manager and document the driver

- **Type**: Feature
- **Component**: commands
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped
- **Unverified assumptions**: Claude Code's `Bash(python3 <plugin root>/scripts/driver-handoff.py *)` allow rule matches the single-command call shape manage.md uses, as it does for `ticket-lint.py` (`test_allow_coverage.py` checks the rule exists, not Claude Code's matcher); `gh pr view <n> --json state` reports `OPEN` for an open PR and `MERGED` or `CLOSED` otherwise, as `run-pass.py`'s prescan already relies on (the manager passes that state to `driver-handoff.py route`, whose tests pass it as an argument)
- **LOC estimate**: 260 (new `scripts/driver-handoff.py` ~160 with `list`, `done`, `route`; prose ~100 over `commands/manage.md`, `templates/ticket.md` comment, `docs/guide.md`, allow lists; tests excluded)
- **Depends on**: ENG-154
- **On merge**: CONTEXT.md Key surfaces: add "`scripts/driver-handoff.py` (`list`, `done`, `route`): validates, routes by kind and liveness, and retires the lines of `reports/driver-handoff.md`, called by manage.md Driver handoff"
- **Source**: design/M4.md Contracts "Handoff file", "REPO.md field", Owner decisions (h) to (j); Modules `commands/manage.md`, `docs/guide.md`; plans/M4.md outline F

## Context

`scripts/run-pass.py` (ENG-152, ENG-153) writes everything off its fast path to
`reports/driver-handoff.md` and exits 10 at its prescan while that file exists, but no manager step
reads the file today, so a driver pass that hands off would block every later driver pass. This
ticket makes the manager validate, route, and retire each handoff line through a tested script, and
documents the `passDriver: script` opt-in (ENG-154) in manage.md and the guide.

## Scope

The dependencies this ticket builds on are integrated; read their code at `origin/main`
(`scripts/run-pass.py`, `scripts/verdict.py`, `scripts/drive-loop.sh`). What they provide:
- ENG-150: every gate agent ends its report with the `## Verdict` block; a Required-fixes item that
  changes a criterion is `criterion: <n>: <text>` or `criterion: new: <text>` (design decision (h)).
- ENG-152 Scope 10 and decision (h): a driver-written Rework is `## Rework N - <date> (<gate>[, text])`,
  a `Source: reports/<file>; passed tips: <gate>=<sha>, ...|none; bounced tip: <sha>` line, and `### Required fixes` with the
  report's items, and no Findings; the driver rewrites each changed criterion in Acceptance criteria in
  place (or appends it), tagged `(rework N)`, and leaves Scope alone. Readers keep reading Acceptance
  criteria as they do today.
- ENG-152 Scope 13 (handoff file): written once at the end of a driver pass, one line per item,
  single-space separated: `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`. `h<k>` is a key unique
  in the file; `<id>` is a task id or `<first id>-<last id>` for a batch-level item (one line per batch
  return); `<report>` is relative to `PROJECT_DIR`; `<why>` is the rest of the line, non-empty. Kinds:
  `return` (an agent returned and the driver routed nothing; agent, report, and word set), `error`
  (a launch failed twice, a lint, `checkout.sh`, or merge error, or a driver exception), `state` (a row
  left for the manager's usual flow; a usage-limit `state` line can leave its row `in_progress`, because
  `run-pass.py` `prepare_impl` sets `in_progress` before the implementer launch that the limit then
  skips, stops, or leaves in flight, see `finish` and the end of `run`), `ci` (agent `babysitter`, word
  the `ci-wait.sh` exit, why `#<n>`; `ci_wait` writes it only when the wait did not exit 0),
  `auto-merge` (why `#<n>`; `on_tech_lead` writes it after `ci_wait` whenever `maxMergeRisk` is set, so
  one PR can carry both a `ci` and an `auto-merge` line). For a suite `fail: spec-gap`, `on_suite` sets
  the row `needs_spec` before it writes the `return` line. ENG-153 Scope 3: after a batch tech-lead
  `OPENED` whose `pr:` lines do not cover every row, the driver records the rows that did open
  (`in_review`, `openPRs`) and then writes one `return` line for the batch.
- ENG-154: REPO.md `passDriver: session | script`; `drive-loop.sh` runs the new `run-pass.py` for `pick: run`
  outside `--lean`, writes `HH:MM agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines and the
  pass line with `session=driver`, runs a `drive once` session in the same pass number on exit 10, and
  runs its limit wait on a driver `reason: usage-limit` result.

1. **New `scripts/driver-handoff.py`** (stdlib-only Python per decision (j); header states the
   contract below; style of `scripts/drive-cost.py`). Usage:
   - `driver-handoff.py list <PROJECT_DIR>`: reads `<PROJECT_DIR>/reports/driver-handoff.md`. Prints
     `line: <the line as written>` per valid line in file order, and `malformed: <line number> <text>`
     per invalid one; blank lines are skipped. A valid line has the seven-field grammar above with:
     a key `h<digits>` not used by an earlier line; a kind from the five; an agent that is `-`,
     `babysitter`, or an agent the driver launches (spec-gate, ticket, implementer, docs, review,
     acceptance-test, suite, tech-lead); a non-empty why; and the per-kind rules: `return` has agent,
     report, and word all other than `-`; `ci` has agent `babysitter` and a why `#<digits>`;
     `auto-merge` has a why `#<digits>`. An empty field among the first six (two spaces in a row before
     the why) is malformed; spaces inside the why, also two in a row, are kept as written. The header
     states that rule as the code applies it (its current "Any empty field (two spaces in a row) is
     malformed" sentence claims more than the code checks). It does not require the report file to exist. Exits: 0 lines
     printed and none malformed; 1 no handoff file (prints nothing); 3 at least one malformed line
     (valid ones still printed); 2 usage.
   - `driver-handoff.py done <PROJECT_DIR> <key>`: removes the line(s) whose first field is `<key>`,
     keeping the others in order, and deletes the file when no non-blank line remains. The rewrite is a
     temp file in `reports/` renamed over the original, so a failure leaves the file as it was. Exits:
     0 removed; 1 no handoff file or no line with that key (file unchanged), so a second `done` of the
     same key is a no-op; 2 usage; any other non-zero exit for a failed write or delete (file unchanged).
     The header says that `done` also removes a later line reusing the key, which `list` reports as
     malformed.
   - `driver-handoff.py route <PROJECT_DIR> <key> [<pr state>]` (read only; changes no file): the
     routing decision for one line, so the manager's state, liveness, and kind decisions live in
     tested code rather than prose. It finds the line `list` would print as `line:` whose key is
     `<key>`, and prints exactly one line:
     - `route: <key> <kind>` for a `return` or `error` line;
     - for a `state` line, the row's status read from `<PROJECT_DIR>/TASK-GRAPH.md` (through
       `graph.sh get <id>` beside the script, so the table parsing stays in one place):
       `relaunch: <key> <id>` when the status is `in_progress`, and `retire: <key> <reason>` naming
       the status otherwise;
     - for a `ci` or `auto-merge` line, `<pr state>` is required (the `state` field `gh pr view <n>
       --json state` reports, which the manager passes). The PR `#<n>` of the why is live when the
       row's status is `in_review`, `<PROJECT_DIR>/checkpoint.json` `openPRs` holds the key `<n>`,
       and `<pr state>` is `OPEN`. Live: `route: <key> <kind> #<n>`. Not live: `retire: <key>
       <reason>` naming a check that failed.
     Exits: 0 one line printed; 1 no handoff file or no valid line with that key (prints nothing);
     2 usage (including a missing `<pr state>` for a `ci` or `auto-merge` line, or one given for
     another kind); 4 the handoff file, TASK-GRAPH.md, or checkpoint.json cannot be read or parsed, or
     the line's id has no graph row (one stderr line). The header states the outputs and exits. The
     reason texts are the implementer's.
   - New `tests/acceptance/test_driver_handoff.py` on `tests/acceptance/fixture.py`, following
     `tests/acceptance/test_lock.py` (table cases over one script's exit codes). The failed-write case
     injects the failure without a read-only directory (the suite may run as root), for example by
     loading the script as a module and making its rename raise.
2. **Allow rule**: `scripts/allow.sh` base group gains `Bash(python3 $scripts/driver-handoff.py *)`,
   and its header list names the script. Every list of the base group names it: `commands/init.md`
   Permissions (base, always) and `commands/upgrade.md` Permissions check (the always-looked-up list,
   the no-flag list, and a "what the missing rule costs" clause: without it the manager's Driver
   handoff calls are denied). Rule for those lists: each gains the new `driver-handoff.py` and keeps every
   script it names at the base; base-group scripts a list already omits at the base (upgrade.md's
   lookup list omits several older ones, such as `graph.sh` and `lock.sh`) stay out of scope, so no
   other lookup or missing-rule cost is added. The one rule covers all three subcommands. `manage.md` Plugin script calls needs no edit
   (its base-group wording names no script).
3. **`commands/manage.md` Load state, new `### Driver handoff`** (after `### Files`):
   - When: in `run`, and in every `drive` pass before its `next.sh` pick, under the lock, right after
     the mode opens its run log and before any other mode work. No other mode routes it; `status`
     lists it (item 6).
   - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" list "$PROJECT_DIR"` on its own call.
     Exit 1: nothing to do. Exit 0 or 3: route each `line:` in order. Exit 3 also logs an `issue:` and
     puts the `malformed:` lines under Needs you (a handoff item in a drive pass with the board); the
     file keeps them, so the driver keeps exiting 10 until the owner fixes them. Exit 2 or any other:
     `issue:`, Needs you, route nothing. A denied call follows Plugin script calls, Denied call.
   - Per `line:`, first the decision, on its own call:
     `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" route "$PROJECT_DIR" <key> [<pr state>]`.
     For a `ci` or `auto-merge` line the manager first runs `gh pr view <n> --json state` (with
     `--repo` per common.md) and passes the state it reports; a failed `gh` call: `issue:`, keep the
     line for the next pass, and go on to the next line. The manager acts on `route`'s output and does
     not restate its checks in prose: `retire:` retires the line (`done`) with no routing and logs the
     reason; `relaunch:` and `route:` take the routing below. `route` exit 1 (the line is gone):
     `issue:` and go on; exit 2, 4, any other, or a denied call: `issue:`, Needs you, keep the line,
     and go on to the next line.
   - Routing by kind, one routing per line (a batch line is one batch return, never one per row):
     - `return`: route the report as if `<agent>` had just returned it, per Gate order and that gate's
       routing (Rework in place, Re-spec route, Batch gate, Rules), reading its verdict block. The
       routing starts from the return, with two exceptions where the driver already made a state change:
       for a suite `fail: spec-gap` line the row is already `needs_spec`, which the routing's own
       `needs_spec` step finds made; for a batch tech-lead line, rows the driver already set `in_review`
       (with their `openPRs` entries) are not routed again, and only rows still `tested` are.
     - `error`: the driver's rerun is already made, so Rules' second-failure branch applies: `issue:`
       naming the line's why, and the item under Needs you; no relaunch.
     - `state` (`route` printed `relaunch:`, the row still `in_progress`: the driver set it before an
       implementer launch the usage limit skipped, stopped, or left in flight, and no gate routes
       `in_progress`): relaunch the implementer as Gate order does for a `ready` or `rework` row, on
       the row's recorded branch, so it resumes on the existing branch and checkout as a `blocked`
       task's implementer does, and route its return per Gate order. A `state` line on any other
       status gets `retire:`; its status puts it in the usual flow.
     - `ci` and `auto-merge` (`route` printed `route:`, the PR live; a merged or closed PR, or a row
       that moved on, for example after an earlier `ci` line's babysit merged it or sent it to rework,
       gets `retire:`):
       - `ci`: Mode `babysit` for PR `#<n>`, its CI wait included (the foreground wait in a drive
         pass, then the babysitter). The wait runs again rather than trusting the line's word, which
         judged the head the driver waited on; the PR's head may have moved since.
       - `auto-merge`: Batch gate step 5 for PR `#<n>` (Auto-merge, unchanged).
     Log one run-log line per handoff line naming the key, id, kind, and the routing.
   - When `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" done "$PROJECT_DIR" <key>` runs,
     per kind, so a pass that stops partway loses no line and repeats only a step that is safe to repeat:
     - `return`, `error`: as soon as the routing has recorded its state change (graph row, ticket,
       board item, or Needs you item) and before any agent launch it starts. A stop before `done`
       repeats only a state write the next routing finds already made.
     - a line `route` printed `retire:` for: first, before anything else; it routes nothing.
     - `state` whose row is `in_progress`: after the relaunched implementer's return is routed (the row
       has left `in_progress`). A stop before `done` leaves the line, and the next pass finds the row
       either still `in_progress` (it relaunches, the step the stop cut short) or moved on (it retires
       the line only).
     - `ci`, `auto-merge` past the liveness check: after the routing ends for that PR this pass: for
       `ci`, babysit has ended (GREEN and any merge it makes, an exit 124, a denied call, or an ESCALATE,
       retired before the implementer launch an ESCALATE with a scoped defect starts); for
       `auto-merge`, the merge outcome is recorded (a merge reconciled, a decline logged, or the PR
       listed under Needs you as not qualifying). A stop before `done` repeats the routing in the next
       pass, which is safe: the liveness check retires a line whose PR merged or whose row left
       `in_review`, a repeated CI wait judges the current head, the babysitter's persisted `rerunTally`
       bounds its reruns, and Auto-merge's qualification and head pin run again before any merge. A
       repeat may launch a second babysitter on a PR that is still red, which is accepted.
     This timing of `done` against the launches a routing starts stays prose: no script sees the
     manager's launches. What bounds a wrong order is tested code: a repeat after a stop meets
     `route` again, which retires a `state` line whose row left `in_progress` and a `ci` or
     `auto-merge` line whose PR is no longer live, and a second `done` of a key is a no-op.
     The next pass's `list` holds only the lines not yet retired. Exit 1: `issue:` and go on. Any other non-zero exit or a denied call: `issue:`, Needs you,
     and route no further line this pass.
   - The file's deletion lands in the pass's state commit (Commits).
   - Context cap checkpoints: routing a handoff line is routing a return, so no check runs inside it;
     edit the Files "Never check between ... an agent's return and its routing" sentence to name the
     Driver handoff.
4. **`commands/manage.md` Rework in place**: a note on driver-written sections (the form above): the
   manager adds no Findings to a Rework that `run-pass.py` wrote, and does not redo its Acceptance
   criteria edits; its `Source:` line is the record of the bouncing gate, the tips earlier gates
   passed, and the tip it bounced (the text-only delta base) that step 1 asks for. A Rework the manager writes keeps step 1 as ENG-150 leaves it.
5. **`templates/ticket.md`** history comment for `## Rework N`: its "Body: Findings with file:line, ..."
   sentence becomes untrue for a driver-written section; it names the driver-written body (`Source:`
   line and Required fixes, no Findings). It documents a section form existing ticket files never
   hold, so no migration or `stateVersion` bump (ENG-154 moves it to 12 for `passDriver`).
6. **`commands/manage.md` Mode `status`**: lists the handoff lines (`driver-handoff.py list`, read
   only) with the other open human-stops.
7. **`commands/manage.md` Mode `drive` intro and Fresh-session loop**: Mode `drive`'s sentence that
   `drive-loop.sh` runs each pass as `drive once`, and the Fresh-session loop's statement that the loop runs each pass as a new
   headless `drive once` session become untrue under `passDriver: script`; describe the opt-in as
   ENG-154 builds it: `run` picks outside `--lean` run the new `run-pass.py` with no manager session, its
   `agent:` lines and `session=driver` pass line, exit 10 starting a `drive once` session in the same
   pass that routes the handoff at load, a driver usage-limit result taking the loop's limit wait, and
   `changed` decided by the loop's fingerprint.
8. **`docs/guide.md`** (design doc for engine prompts): the Flow intro ("fresh `claude -p` passes that
   `scripts/drive-loop.sh` starts"), the Files-behind-the-boxes `LOOP` row (it "starts each `claude -p`
   pass"; scripts it calls), and the drive-loop paragraph under Answering questions from Discord ("runs
   fresh headless Sonnet `drive once` passes", the per-pass cost record) become untrue under
   `passDriver: script`; correct each and add the opt-in: the field and its default, what a driver pass
   runs and hands off (design Prescan and Stage groups, at the level the guide describes other passes),
   the fallback to a session, the handoff the manager routes, and the `agent:` cost lines. The Files-behind-the-boxes `GATES` and
   `BATCH` rows' script column also gains the new `verdict.py` (ENG-150 has every gate agent run it). Behavior
   only, no measured costs.

Existing tests: the search of the unit and acceptance tests for `driver-handoff`, `allow.sh` rule lists, the
Rework section form, `Fresh-session`, `guide.md`, and manage.md Load state found no test that pins them
except `tests/acceptance/test_allow_coverage.py`, which scans prompt calls and needs no edit: it now
covers the new manage.md calls. Every pre-existing test keeps its assertions.

**Out of scope:** `scripts/run-pass.py`, `scripts/verdict.py`, `scripts/drive-loop.sh`,
`scripts/drive-cost.py`, `templates/REPO.md` and migration 012, the agents' report format (ENG-150 to
ENG-154, ENG-156); `scripts/next.sh` (a handoff is routed by the fallback session of the pass that wrote
it); routing the handoff in `milestone`, `debug`, `retro`, `discover`, or `babysit`; setting
`passDriver: script` on this repo (Phase 4 of plans/M4-session.md).

## Diagrams

Crosses components (driver script, handoff file, manager, agents) and changes the manager's load
sequence.

```mermaid
flowchart LR
  RP["run-pass.py"] -- "writes h<k> lines" --> HF[("reports/driver-handoff.md")]
  RP -- "exit 10" --> DL["drive-loop.sh"]
  DL -- "drive once, same pass" --> MG["manage.md session"]
  HF -- "driver-handoff.py list (read)" --> MG
  MG -- "driver-handoff.py done key (retire)" --> HF
  HF -- "driver-handoff.py route key (read)" --> MG
  TG[("TASK-GRAPH.md, checkpoint.json")] -- "row status, openPRs (read by route)" --> MG
  MG -- "route by kind: gate routing, babysit, Auto-merge, Needs you" --> AG["agents / PRs"]
```

```mermaid
flowchart TD
  subgraph read
    L["lock, Files, run log opened"] --> LS["driver-handoff.py list"]
  end
  subgraph act
    LS -- "exit 0/3: each line:" --> GH["ci / auto-merge only: gh pr view state"]
    GH --> RO{"driver-handoff.py route key [state]"}
    RO -- "route: return" --> RT["gate routing as if agent returned<br/>(suite spec-gap: needs_spec already set;<br/>batch tech-lead: only rows still tested)"]
    RO -- "route: error" --> ER["issue + Needs you, no relaunch"]
    RO -- "retire: (state row not in_progress,<br/>PR not live)" --> NO["nothing"]
    RO -- "relaunch: (state row in_progress)" --> IM["relaunch implementer on its branch;<br/>route its return"]
    RO -- "route: ci / auto-merge (PR live)" --> BA["babysit with CI wait / Batch gate step 5"]
    RO -- "exit 2/4/denied" --> KP["issue + Needs you; line kept; next line"]
    LS -- "exit 3" --> NY["issue + Needs you; malformed lines stay"]
    LS -- "exit 1" --> PK
  end
  subgraph record
    RT & ER --> SC["state change recorded"] --> DN["driver-handoff.py done key"]
    NO --> DN
    IM -- "row left in_progress" --> DN
    BA -- "babysit ended / merge outcome recorded" --> DN
    DN -- "0 or 1" --> NX["launches the return/error routing starts; next line"]
    DN -- "other / denied" --> ST["issue + Needs you; no further line"]
    NX --> PK["next.sh pick (drive) / reconcile (run)"]
  end
```

## Acceptance criteria

- [ ] `test_driver_handoff.py` covers `list`: a file with one valid line of each kind prints one `line:` per line in file order with exit 0; no file exits 1 with no output. Each of these prints `malformed:` with its line number and makes the exit 3 while the valid lines are still printed: too few fields, an unknown kind, an unknown agent, a key reused from an earlier line, a `return` line with `-` as agent, report, or word, and a `ci` line whose agent is not `babysitter`. A test fails if a malformed line is printed as `line:` or the exit is 0. (respec 1)
- [ ] A `list` test pins that the lines the sibling driver writes are valid: a `return` line, an `error` line with `-` agent and report, a `state` line with `-` fields, a batch-level `<first id>-<last id>` line, a `ci` line, and an `auto-merge` line each print as `line:`. A test fails if any prints `malformed:`. (respec 1)
- [ ] `test_driver_handoff.py` covers `done`: it removes only the line with the given key, keeping the rest in order; removing the last line deletes the file; an absent key, or no file, exits 1 and leaves the file byte-identical. (respec 1)
- [ ] Rerun safety: with three lines, `done` of the middle key then `list` prints the first and third lines only, in order; a second `done` of the same key exits 1 and leaves the file byte-identical. A test fails if the second `done` changes the file or a retired line is listed again. (respec 1)
- [ ] A `done` whose rewrite fails exits non-zero other than 1 and leaves the handoff file's content unchanged; a test fails if the file is truncated or deleted on that path.
- [ ] Usage errors (no subcommand, unknown subcommand, missing argument) exit 2 for both subcommands.
- [ ] `scripts/allow.sh` with no flag writes the `driver-handoff.py` rule, and `tests/acceptance/test_allow_coverage.py` passes with manage.md's new calls; the `init.md` base-group list and `upgrade.md`'s always-looked-up and no-flag lists name `driver-handoff.py`, upgrade.md states what its missing rule costs, and every script those lists name at the base is still named (scripts they omit at the base are not this ticket's to add). (respec 3)
- [ ] A `list` test pins the empty-field rule: a line whose why holds two spaces in a row, inside it or at its start, prints as `line:` with the line as written, and a line with two spaces in a row before the why prints `malformed:`; a test fails if spaces in the why make the line malformed or an empty earlier field is accepted. The script's header states that rule as the code applies it. (respec 3)
- [ ] manage.md Driver handoff states: when it runs (`run`, and each `drive` pass before its pick, after the run log opens), what each `list` and `done` exit and a denied call do, the routing of each of the five kinds (a batch line routed once; a `return` starting from the return except where the driver already made a state change: a suite `fail: spec-gap` row already `needs_spec`, and a batch tech-lead line routing only rows still `tested`; an `error` line as the rerun already made), and the deletion landing in the state commit. (respec 3)
- [ ] `test_driver_handoff.py` covers `route`'s `state` decision as table cases over a scratch TASK-GRAPH.md: a `state` line whose row is `in_progress` prints `relaunch:` with its key and id, and one whose row is in another status (for example `ready`, `rework`, `tested`) prints `retire:`; `return` and `error` lines print `route:` with their kind. A test fails if an `in_progress` row is retired (the row would be stranded, since no gate routes `in_progress`) or a row in another status is relaunched. (respec 4)
- [ ] `test_driver_handoff.py` covers `route`'s `ci` and `auto-merge` liveness as table cases, each for both kinds: a live PR (row `in_review`, `openPRs` holds the why's number, state `OPEN`) prints `route:` with the kind and `#<n>`; a `MERGED` PR, a `CLOSED` PR, a row moved off `in_review`, and an `openPRs` with no entry for `<n>` (another PR's entry present) each print `retire:`. A test fails if any of the four non-live cases prints `route:` (an Auto-merge on a merged, closed, or moved-on PR) or the live case prints `retire:`. (respec 4)
- [ ] `route` exits are tested: no file or a key with no valid line (a key only a malformed line holds included) exits 1 with no output; a `ci` or `auto-merge` line with no PR state, or a `return` line given one, exits 2; a `state` line whose id has no graph row, and an unparsable checkpoint.json, exit 4; and after every case the handoff file, TASK-GRAPH.md, and checkpoint.json are byte-identical. (respec 4)
- [ ] manage.md Driver handoff calls `driver-handoff.py route` for each `line:` (after `gh pr view` for a `ci` or `auto-merge` line, keeping the line when that call fails) and acts on its output: `retire:` retires the line first with no routing, `relaunch:` relaunches the implementer on the row's recorded branch as Gate order does for `ready`/`rework` and retires the line after that return is routed, `route:` takes the kind's routing; it states what each `route` exit and a denied call do, and states none of `route`'s state or liveness checks as its own rule. A live `ci` line runs Mode `babysit` with its CI wait on the current head. No statement says a lost `ci` or `auto-merge` line is recovered by the Open-PR pass. (respec 4)
- [ ] manage.md Driver handoff states the `done` timing per kind (a `return` or `error` line after its state change and before any launch; a `retire:` line first; a relaunched `state` line after the implementer return is routed; a routed `ci` or `auto-merge` line after its babysit ends or its merge outcome is recorded, before any implementer launch an ESCALATE starts) and says that this ordering stays prose. What a test sees for the repeat a wrong order causes: a second `done` of a key exits 1 and leaves the file byte-identical (the rerun-safety criterion), and `route` prints `retire:` for a stale line, a `state` row that left `in_progress` or a PR no longer live (the two `route` table criteria). (respec 4)
- [ ] A `done` test covers a key reused by a later, malformed line: `done` of that key removes both lines and `list` then prints neither; the script header says `done` removes the reused-key line. (respec 4)
- [ ] manage.md Rework in place states that the manager adds no Findings to, and does not redo the Acceptance criteria edits of, a Rework `run-pass.py` wrote, and the `templates/ticket.md` history comment names the driver-written body. (respec 1)
- [ ] manage.md Mode `drive` intro, Fresh-session loop, and Mode `status`, and `docs/guide.md` (Flow intro, `LOOP` row, drive-loop paragraph), describe the `passDriver: script` behavior of items 7 and 8; no statement in `docs/guide.md` or manage.md says every drive-loop pass is a `drive once` session without the `passDriver` condition.
- [ ] No INVARIANTS.md regressions: every statement of the handoff routing agrees across `agents/`, `commands/`, `pipelines/`, `references/`; no new path opens, un-drafts, or merges a PR outside tech-lead and Auto-merge; plugin files are named `${CLAUDE_PLUGIN_ROOT}/...`. (respec 1)

## Open questions

none

## Re-spec 1 - 2026-11-23

- Underspecified: `list` validated a five-field line with only driver-launched agents, so the driver's
  `state`, `ci`, and `auto-merge` lines would read as malformed forever; `done` keyed on id and report
  was ambiguous; criterion changes rode on a common.md end-state rule across five readers.
- Changed: the line grammar, per-kind validation, and `done <key>` follow ENG-152 Scope 13; routing is
  stated per kind; a rerun-safety test was added; the end-state rule and every reader edit are removed
  (decision (h): the driver rewrites Acceptance criteria in place).
- No branch work exists yet.

## Re-spec 2 - 2026-11-23

- Gate 3: `done` timing per kind was ambiguous (a stop could lose a babysit or repeat a merge attempt); the Mode `drive` intro sentence was a missed stale doc.
- Changed: Scope 3 states `done` timing per kind and why each is safe; Scope 7 and its criterion add the Mode `drive` intro; Scope 8 adds `verdict.py` to the guide's `GATES` and `BATCH` rows (ENG-151 gate 4 note).
- No branch work exists yet.

## Re-spec 3 - 2026-11-28

- Underspecified (review 6): `done`-first for `ci`/`auto-merge` relied on an Open-PR pass that never covers milestone rows; a usage-limit `state` line can leave its row `in_progress`, which no gate routes; the `return` sentence missed the suite `fail: spec-gap` row the driver already set `needs_spec`; Scope 2's "every no-flag script" rule reached older scripts upgrade.md omits at the base; the script header overstated the empty-field rule.
- Changed: `ci`/`auto-merge` lines get a PR liveness check and are retired after their routing ends; a `state` line on an `in_progress` row relaunches the implementer and is retired after its return is routed; the `return` bullet names both driver-made changes; criterion 7 covers only `driver-handoff.py` in the lists; a new criterion pins the empty-field rule and the header text.
- Branch work at f98572e stands (script, tests, allow lists, guide, template, Rework in place, Mode `drive`/`status`); the rework edits manage.md Driver handoff's `return`, `state`, `ci`, `auto-merge`, and `done` timing text, the script header, and adds the empty-field test.

## Re-spec 4 - 2026-11-28

- Underspecified (spec-gate 8): the `ci`/`auto-merge` liveness check, the `state` routing on row status, and the `done` timing had only reviewer-read manage.md criteria on a `high` ticket, so no test failed when the decision broke.
- Changed: new read-only `driver-handoff.py route <PROJECT_DIR> <key> [<pr state>]` prints `route:`, `relaunch:`, or `retire:` per line, with table tests for the state and liveness cases and its exits; manage.md calls it after `gh pr view` instead of stating the checks; the `done` ordering is named as prose, bounded by the `route` retire and `done` idempotence tests; a live `ci` line re-runs the CI wait; a reused-key `done` test and header sentence are added.
- Branch work at f98572e stands (`list`, `done`, their tests, allow lists, guide, template, Rework in place, Mode `drive`/`status`); the rework adds `route` and its tests and rewrites manage.md Driver handoff per Re-spec 3 and 4.

## Rework 1 - 2026-11-28 (review)

Findings: review-12 at tip 0fc8d6f: `tests/acceptance/test_driver_handoff.py:130-132` lost the no-file `done` absence assertion (criterion 3 unchanged).

### Required fixes

- [x] tests/acceptance/test_driver_handoff.py:132 - After `self.assertEqual(done.returncode, 1)`, add `self.assertFalse(os.path.exists(self.path))`, so the no-file `done` case checks that the file stays absent, as criterion 3 requires. Mutation-check it with `scripts/driver-handoff.py:200` changed to create the file (`open(path, "a").close()`) before `return 1`, and record that row in the implementer report.

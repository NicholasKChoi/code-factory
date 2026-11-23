# ENG-155: Route the driver handoff in the manager and document the driver

- **Type**: Feature
- **Component**: commands
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped
- **Unverified assumptions**: Claude Code's `Bash(python3 <plugin root>/scripts/driver-handoff.py *)` allow rule matches the single-command call shape manage.md uses, as it does for `ticket-lint.py` (`test_allow_coverage.py` checks the rule exists, not Claude Code's matcher)
- **LOC estimate**: 180 (new `scripts/driver-handoff.py` ~100; prose ~80 over `commands/manage.md`, `templates/ticket.md` comment, `docs/guide.md`, allow lists; tests excluded)
- **Depends on**: ENG-154
- **On merge**: CONTEXT.md Key surfaces: add "`scripts/driver-handoff.py` (`list`, `done`): validates and retires the lines of `reports/driver-handoff.md`, called by manage.md Driver handoff"
- **Source**: design/M4.md Contracts "Handoff file", "REPO.md field", Owner decisions (h) to (j); Modules `commands/manage.md`, `docs/guide.md`; plans/M4.md outline F

## Context

`scripts/run-pass.py` (ENG-152, ENG-153) writes everything off its fast path to
`reports/driver-handoff.md` and exits 10 at its prescan while that file exists, but no manager step
reads the file today, so a driver pass that hands off would block every later driver pass. This
ticket makes the manager validate, route, and retire each handoff line through a tested script, and
documents the `passDriver: script` opt-in (ENG-154) in manage.md and the guide.

## Scope

End state of the dependencies this ticket builds on (not yet integrated; take it from their ticket
files and design/M4.md Owner decisions, not from today's code):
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
  left for the manager's usual flow), `ci` (agent `babysitter`, word the `ci-wait.sh` exit, why `#<n>`),
  `auto-merge` (why `#<n>`). ENG-153 Scope 3: after a batch tech-lead `OPENED` whose `pr:` lines do not
  cover every row, the driver records the rows that did open (`in_review`, `openPRs`) and then writes one
  `return` line for the batch.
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
     `auto-merge` has a why `#<digits>`. It does not require the report file to exist. Exits: 0 lines
     printed and none malformed; 1 no handoff file (prints nothing); 3 at least one malformed line
     (valid ones still printed); 2 usage.
   - `driver-handoff.py done <PROJECT_DIR> <key>`: removes the line(s) whose first field is `<key>`,
     keeping the others in order, and deletes the file when no non-blank line remains. The rewrite is a
     temp file in `reports/` renamed over the original, so a failure leaves the file as it was. Exits:
     0 removed; 1 no handoff file or no line with that key (file unchanged), so a second `done` of the
     same key is a no-op; 2 usage; any other non-zero exit for a failed write or delete (file unchanged).
   - New `tests/acceptance/test_driver_handoff.py` on `tests/acceptance/fixture.py`, following
     `tests/acceptance/test_lock.py` (table cases over one script's exit codes). The failed-write case
     injects the failure without a read-only directory (the suite may run as root), for example by
     loading the script as a module and making its rename raise.
2. **Allow rule**: `scripts/allow.sh` base group gains `Bash(python3 $scripts/driver-handoff.py *)`,
   and its header list names the script. Every list of the base group names it: `commands/init.md`
   Permissions (base, always) and `commands/upgrade.md` Permissions check (the always-looked-up list,
   the no-flag list, and a "what the missing rule costs" clause: without it the manager's Driver
   handoff calls are denied). Rule for those lists: each names every script `allow.sh` writes without
   a flag, including the ones ENG-151 and ENG-154 add. `manage.md` Plugin script calls needs no edit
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
   - Routing by kind, one routing per line (a batch line is one batch return, never one per row):
     - `return`: route the report as if `<agent>` had just returned it, per Gate order and that gate's
       routing (Rework in place, Re-spec route, Batch gate, Rules), reading its verdict block. The driver
       changed nothing for that return, so the routing starts from the return, with one exception: for a
       batch tech-lead line, rows the driver already set `in_review` are not routed again; only rows
       still `tested` are.
     - `error`: the driver's rerun is already made, so Rules' second-failure branch applies: `issue:`
       naming the line's why, and the item under Needs you; no relaunch.
     - `state`: nothing beyond retiring it; the row's status puts it in the usual flow.
     - `ci`: Mode `babysit` for PR `#<n>` (the foreground CI wait in a drive pass, then the babysitter).
     - `auto-merge`: Batch gate step 5 for PR `#<n>` (Auto-merge, unchanged).
     Log one run-log line per handoff line naming the key, id, kind, and the routing.
   - When `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" done "$PROJECT_DIR" <key>` runs,
     per kind, so a pass that stops partway never routes a line twice:
     - `return`, `error`: as soon as the routing has recorded its state change (graph row, ticket,
       board item, or Needs you item) and before any agent launch it starts. A stop before `done`
       repeats only a state write the next routing finds already made.
     - `state`, `ci`, `auto-merge`: first, before the routing does anything (they record no state of
       their own, and a repeat could launch a second babysitter or merge attempt). A stop after `done`
       loses only the prompt: the row is `in_review` with its `openPRs` entry, so the usual babysit and
       Auto-merge qualification passes over open PRs still find it, and Auto-merge's own preconditions
       (PR open, head equal to `openPRs.<n>.headSha`, checks evidence) run unchanged before any merge.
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
   hold, so no migration or `stateVersion` bump (ENG-154 moves it to 11 for `passDriver`).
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
9. **`CHANGELOG.md`** `## Unreleased` entry.

Existing tests: the search of the unit and acceptance tests for `driver-handoff`, `allow.sh` rule lists, the
Rework section form, `Fresh-session`, `guide.md`, and manage.md Load state found no test that pins them
except `tests/acceptance/test_allow_coverage.py`, which scans prompt calls and needs no edit: it now
covers the new manage.md calls. Every pre-existing test keeps its assertions.

**Out of scope:** `scripts/run-pass.py`, `scripts/verdict.py`, `scripts/drive-loop.sh`,
`scripts/drive-cost.py`, `templates/REPO.md` and migration 011, the agents' report format (ENG-150 to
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
  MG -- "route by kind: gate routing, babysit, Auto-merge, Needs you" --> AG["agents / PRs"]
```

```mermaid
flowchart TD
  subgraph read
    L["lock, Files, run log opened"] --> LS["driver-handoff.py list"]
  end
  subgraph act
    LS -- "exit 0/3: each line:" --> K{"kind"}
    K -- "return" --> RT["gate routing as if agent returned<br/>(batch tech-lead: only rows still tested)"]
    K -- "error" --> ER["issue + Needs you, no relaunch"]
    K -- "state" --> NO["nothing"]
    K -- "ci / auto-merge" --> BA["babysit / Batch gate step 5"]
    LS -- "exit 3" --> NY["issue + Needs you; malformed lines stay"]
    LS -- "exit 1" --> PK
  end
  subgraph record
    RT & ER & NO & BA --> SC["state change recorded"] --> DN["driver-handoff.py done key"]
    DN -- "0 or 1" --> NX["launches the routing starts; next line"]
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
- [ ] `scripts/allow.sh` with no flag writes the `driver-handoff.py` rule, and `tests/acceptance/test_allow_coverage.py` passes with manage.md's new calls; the `init.md` and `upgrade.md` base-group lists name every no-flag script `allow.sh` writes.
- [ ] manage.md Driver handoff states: when it runs (`run`, and each `drive` pass before its pick, after the run log opens), what each `list` and `done` exit and a denied call do, the routing of each of the five kinds (a batch line routed once, a batch tech-lead `return` routing only rows still `tested`, an `error` line as the rerun already made), `done` called per kind as item 3 says (`return`/`error` after the state change and before any launch; `state`/`ci`/`auto-merge` first, with the reason a lost line is recovered by the open-PR passes and Auto-merge's own preconditions), and the deletion landing in the state commit. (respec 1)
- [ ] manage.md Rework in place states that the manager adds no Findings to, and does not redo the Acceptance criteria edits of, a Rework `run-pass.py` wrote, and the `templates/ticket.md` history comment names the driver-written body. (respec 1)
- [ ] manage.md Mode `drive` intro, Fresh-session loop, and Mode `status`, and `docs/guide.md` (Flow intro, `LOOP` row, drive-loop paragraph), describe the `passDriver: script` behavior of items 7 and 8; no statement in `docs/guide.md` or manage.md says every drive-loop pass is a `drive once` session without the `passDriver` condition.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry covering the script, the Driver handoff, and the guide. (respec 1)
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

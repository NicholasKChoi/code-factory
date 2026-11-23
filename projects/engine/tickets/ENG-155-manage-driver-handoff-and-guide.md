# ENG-155: Route the driver handoff in the manager, read driver-written Rework, and document the driver

- **Type**: Feature
- **Component**: commands
- **Milestone**: M4
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; State upgrades are never skipped
- **Unverified assumptions**: Claude Code's `Bash(python3 <plugin root>/scripts/driver-handoff.py *)` allow rule matches the single-command call shape manage.md uses, as it does for `ticket-lint.py` (`test_allow_coverage.py` checks the rule exists, not Claude Code's matcher)
- **LOC estimate**: 190 (new `scripts/driver-handoff.py` ~90; prose ~100 over `commands/manage.md`, `references/common.md`, four agents, `templates/ticket.md` comment, `docs/guide.md`, allow lists; tests excluded)
- **Depends on**: ENG-154
- **On merge**: CONTEXT.md Key surfaces: add "`scripts/driver-handoff.py` (`list`, `done`): reads and retires the lines of `reports/driver-handoff.md`, called by manage.md Driver handoff"
- **Source**: design/M4.md Contracts "Handoff file", "Driver-written Rework", "REPO.md field"; Modules `commands/manage.md`, `docs/guide.md`; plans/M4.md outline F

## Context

`scripts/run-pass.py` (ENG-152, ENG-153) hands everything off its fast path to `reports/driver-handoff.md`
and appends Rework sections that copy the gate's Required fixes without editing Scope or Acceptance
(design default (b)); today no manager step reads that file, and every agent treats the top-of-ticket
Acceptance list as a reworked ticket's end state, so `criterion:` lines would be ignored. This ticket
makes the manager route the handoff, makes every reader of a Rework section apply `criterion:` lines,
and documents the `passDriver: script` opt-in (ENG-154) in manage.md and the guide.

## Scope

End state of the dependencies this ticket builds on (not yet integrated; take it from design/M4.md
and plans/M4.md, not from today's code):
- ENG-150: every gate agent ends its report with the `## Verdict` block and writes `## Required fixes`
  (items `- [ ] <file:line> - <fix>`, each criterion change as `criterion: <new text>`) and
  `## Spec gaps`; manage.md routing reads the block, and Rework in place step 1 copies Required fixes
  from the report.
- ENG-152/153: the new `run-pass.py` writes the new `reports/driver-handoff.md`, one line per return it did not route,
  `<id> <agent> <report path> <verdict> <why>` (`<why>` free text to the end of the line), and exits 10
  at its prescan while the file exists. Its driver-written Rework is
  `## Rework N - <date> (<gate>[, text])`, a `Source: reports/<file>; passed tips: <gate>=<sha>, ...`
  line, and `### Required fixes` holding the report's items verbatim; no Findings, no Scope or
  Acceptance edit, no `(rework N)` tag.
- ENG-154: REPO.md `passDriver: session | script`; `drive-loop.sh` runs the new `run-pass.py` for `pick: run`
  outside `--lean`, writes `HH:MM agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines and the
  pass line with `session=driver`, runs a `drive once` session in the same pass number on exit 10, and
  runs its limit wait on a driver `reason: usage-limit` result.

1. **New `scripts/driver-handoff.py`** (stdlib Python, header states the contract below, matching
   `scripts/ticket-lint.py` and `scripts/drive-cost.py` in style). Usage:
   - `driver-handoff.py list <PROJECT_DIR>`: reads `<PROJECT_DIR>/reports/driver-handoff.md`. Prints
     `line: <the entry as written>` per valid entry in file order, and `malformed: <line number> <text>`
     per invalid one. Blank lines are skipped. A valid entry has at least five whitespace-separated
     fields and its second field is an agent the driver launches (spec-gate, ticket, implementer,
     docs, review, acceptance-test, suite, tech-lead). It does not require the report to exist (the
     driver hands off a twice-missing report). Exits: 0 entries printed and none malformed; 1 no
     handoff file (prints nothing); 3 at least one malformed entry (valid ones still printed); 2 usage.
   - `driver-handoff.py done <PROJECT_DIR> <id> <report path>`: removes the entries whose first field
     is `<id>` and third field is `<report path>`, keeping the others in order, and deletes the file
     when no entry remains. The rewrite is a temp file in `reports/` renamed over the original, so a
     failure leaves the file as it was. Exits: 0 removed; 1 no handoff file or no matching entry (file
     unchanged); 2 usage; any other non-zero exit for a failed write or delete (file unchanged).
   - New `tests/acceptance/test_driver_handoff.py` on `tests/acceptance/fixture.py`, following
     `tests/acceptance/test_lock.py` (table cases over one script's exit codes).
2. **Allow rule**: `scripts/allow.sh` base group gains `Bash(python3 $scripts/driver-handoff.py *)`,
   and its header list names the script. Every list of the base group names it: `commands/init.md`
   Permissions (base, always) and `commands/upgrade.md` Permissions check (the always-looked-up list,
   the no-flag list, and a "what the missing rule costs" clause: without it the manager's Driver
   handoff calls are denied). Rule for those lists: each names every script `allow.sh` writes without
   a flag, the ones ENG-151 and ENG-154 add included.
3. **`commands/manage.md` Load state, new `### Driver handoff`** (after `### Files`):
   - When: in `run`, and in every `drive` pass before its `next.sh` pick, under the lock, right after
     the mode opens its run log and before any other mode work. No other mode routes it; `status`
     lists it (item 7).
   - `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" list "$PROJECT_DIR"` on its own call.
     Exit 1: nothing to do. Exit 0 or 3: route each `line:` entry in order. Exit 3 also logs an
     `issue:` and puts the `malformed:` lines under Needs you (a handoff item in a drive pass with the
     board); the file keeps them, so the driver keeps exiting 10 until the owner fixes it. Exit 2 or
     any other: `issue:`, Needs you, route nothing. A denied call follows Plugin script calls, Denied
     call.
   - Routing an entry: as if `<agent>` had just returned that report, per Gate order and the gate's
     own routing (Rework in place, Re-spec route, Batch gate, Auto-merge, babysit), reading the
     report's verdict block and sections. Steps the driver already recorded are not redone: the row's
     current status (`graph.sh get`), `checkpoint.json` `openPRs`, the ticket's Rework sections, and
     `<why>` say where the routing resumes. An entry whose report is missing or unparsed counts as the
     rerun already made (Rules: stop that step, Needs you). Log one run-log line per entry naming the
     id, agent, verdict and the routing.
   - As soon as an entry's routing has recorded its state change, and before any agent launch that
     routing starts, call `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/driver-handoff.py" done "$PROJECT_DIR" <id> <report path>`
     so a pass that stops partway never routes an entry twice. Exit 1: `issue:` and go on. Any other
     non-zero exit or a denied call: `issue:`, Needs you, and route no further entry this pass.
   - The file's deletion lands in the pass's state commit (Commits).
   - Context cap checkpoints: routing an entry is routing a return, so no check runs inside it (the
     Files "Never check between an agent's return and its routing" rule covers it; edit that list to
     name the Driver handoff).
4. **`commands/manage.md` Rework in place**: a note on driver-written sections (the form above): the
   manager does not add Findings to, or edit Scope and Acceptance for, a Rework that `run-pass.py`
   wrote; its `criterion:` lines carry the criterion changes, and every reader applies them under the
   common.md end-state rule (item 5). A Rework the manager writes keeps step 1 as ENG-150 leaves it.
   The Re-spec route's "two reworks cite the same criterion" counts a `criterion:` line as citing the
   criterion it corrects.
5. **End-state rule, stated once in `references/common.md`** (new short section) and applied at each
   site that reads a reworked ticket's criteria: a reworked ticket's end state is its Scope and
   Acceptance criteria, with each `criterion: <text>` line in a Rework section's Required fixes
   replacing the criterion it corrects (a later section wins; one that corrects none adds a criterion).
   Sites found by searching `agents/`, `commands/`, `pipelines/`, `references/`, `templates/`, `docs/`
   for `Rework`, `(rework N)`, `top-of-ticket`, and `end state`; each states the rule or points at it:
   - `agents/implementer.md` Load the task step 1 ("treat the top-of-ticket Scope and Acceptance as the
     end state");
   - `agents/review.md` Delta mode (re-check the criteria tagged `(rework N)` or `(respec N)`; add the
     `criterion:` lines of the newest Rework) and Contract (each acceptance criterion decided against the
     end state);
   - `agents/acceptance-test.md` Load item 1 ("latest end state if reworked") and the rework paragraph
     (tests for criteria tagged `(rework N)` or `(respec N)`; add `criterion:` lines);
   - `agents/ticket.md` Re-spec mode step 3: the rewrite folds each `criterion:` line of the Rework
     sections into Acceptance;
   - `templates/ticket.md` history comment for `## Rework N`: names the driver-written body (Source line
     and Required fixes, no Findings) and that its criterion changes are `criterion:` lines rather than
     tags. This documents a section form existing ticket files never hold, so no migration or
     `stateVersion` bump (ENG-154 moves it to 11 for `passDriver`).
   `agents/docs.md` (fixes exactly the Required-fixes checklist) and `agents/retro.md` stay as they are.
6. **`commands/manage.md` Fresh-session loop**: describes `passDriver: script` as ENG-154 builds it:
   `run` picks outside `--lean` run the new `run-pass.py` with no manager session, its `agent:` lines and
   `session=driver` pass line, exit 10 starting a `drive once` session in the same pass that routes the
   handoff at load, a driver usage-limit result taking the loop's limit wait, and `changed` decided by
   the loop's fingerprint. The statement that each pass is a new headless `drive once` session becomes
   untrue under `script` and is corrected.
7. **`commands/manage.md` Mode `status`**: lists the handoff entries (`driver-handoff.py list`, read
   only) with the other open human-stops.
8. **`docs/guide.md`** (design doc for engine prompts): the Flow intro ("fresh `claude -p` passes that
   `scripts/drive-loop.sh` starts"), the Files-behind-the-boxes `LOOP` row (scripts it calls), and the
   drive-loop paragraph under Answering questions from Discord ("runs fresh headless Sonnet `drive
   once` passes", the per-pass cost record) become untrue under `passDriver: script`; correct each and
   add the opt-in: the field and its default, what a driver pass runs and skips (design Prescan and
   stage groups, at the level the guide describes other passes), the fallback to a session, the
   handoff the manager routes, and the `agent:` cost lines. Behavior only, no measured costs.
9. **`CHANGELOG.md`** `## Unreleased` entry.

Existing tests: the search of the acceptance and bot unit tests for `driver-handoff`, `allow.sh` rule lists, the
Rework section form, and manage.md Load state found no test that pins them except
`tests/acceptance/test_allow_coverage.py`, which scans prompt calls and needs no edit: it now covers
the new manage.md calls. Every pre-existing test keeps its assertions.

**Out of scope:** `scripts/run-pass.py`, `scripts/verdict.py`, `scripts/drive-loop.sh`,
`scripts/drive-cost.py`, `templates/REPO.md` and migration 011 (ENG-150 to ENG-154, ENG-156);
`scripts/next.sh` (a handoff is routed by the fallback session of the pass that wrote it); routing the
handoff in `milestone`, `debug`, `retro`, `discover`, or `babysit`; setting `passDriver: script` on this
repo (Phase 4 of plans/M4-session.md).

## Diagrams

Crosses components (driver script, handoff file, manager, agents) and changes the manager's load
sequence.

```mermaid
flowchart LR
  RP["run-pass.py"] -- "writes entries" --> HF[("reports/driver-handoff.md")]
  RP -- "exit 10" --> DL["drive-loop.sh"]
  DL -- "drive once, same pass" --> MG["manage.md session"]
  HF -- "list (read)" --> MG
  MG -- "done id report (retire entry)" --> HF
  MG -- "route: graph.sh, Rework, launches" --> AG["gate agents"]
  RP -- "Rework with criterion: lines" --> TK[("ticket")]
  TK -- "end state per common.md" --> AG
```

```mermaid
flowchart TD
  subgraph read
    L["lock, Files, run log opened"] --> LS["driver-handoff.py list"]
  end
  subgraph act
    LS -- "exit 0/3: each line: entry" --> RT["route as if the agent returned:<br/>resume from row status, openPRs, Rework, why"]
    LS -- "exit 3" --> NY["issue + Needs you; malformed entries stay"]
    LS -- "exit 1" --> PK
  end
  subgraph record
    RT --> SC["state change recorded"] --> DN["driver-handoff.py done id report"]
    DN -- "0 or 1" --> NX["launches the routing starts; next entry"]
    DN -- "other / denied" --> ST["issue + Needs you; no further entry"]
    NX --> PK["next.sh pick (drive) / reconcile (run)"]
  end
```

## Acceptance criteria

- [ ] `test_driver_handoff.py` covers `list`: a file of valid entries prints one `line:` per entry in file order with exit 0; no file exits 1 with no output; an entry with fewer than five fields, and one whose agent is not a driver-launched agent, each print `malformed:` with its line number and make the exit 3 while the valid entries are still printed. A test fails if a malformed entry is printed as `line:` or the exit is 0.
- [ ] `test_driver_handoff.py` covers `done`: it removes only the entry matching both `<id>` and `<report path>`, keeping the rest in order; a test fails if `done` removes an entry that matches only the id or only the report path. Removing the last entry deletes the file. No match, or no file, exits 1 and leaves the file byte-identical.
- [ ] A `done` whose rewrite fails exits non-zero other than 1 and leaves the handoff file's content unchanged; a test fails if the file is truncated or deleted on that path.
- [ ] Usage errors (no subcommand, unknown subcommand, missing argument) exit 2 for both subcommands.
- [ ] `scripts/allow.sh` with no flag writes the `driver-handoff.py` rule, and `tests/acceptance/test_allow_coverage.py` passes with manage.md's new calls; the `init.md` and `upgrade.md` base-group lists name every no-flag script `allow.sh` writes.
- [ ] manage.md Driver handoff states: when it runs (`run`, and each `drive` pass before its pick, after the run log opens), what each `list` and `done` exit and a denied call do, routing as if the agent had just returned while not redoing what the driver recorded, a missing or unparsed report as the rerun already made, `done` called after the entry's state change and before any launch its routing starts, and the deletion landing in the state commit.
- [ ] manage.md Rework in place and Re-spec route state that a driver-written Rework gets no Findings or Scope/Acceptance edit from the manager, and that its `criterion:` lines carry the change and count as citing the criterion they correct.
- [ ] `references/common.md` states the end-state rule once, and implementer, review (Delta mode and Contract), acceptance-test, ticket (Re-spec mode), and the `templates/ticket.md` history comment apply it; no statement in `agents/`, `commands/`, `references/`, or `templates/` says a reworked ticket's end state is its Scope and Acceptance alone, or that only `(rework N)`-tagged criteria changed in a rework.
- [ ] manage.md Fresh-session loop and Mode `status`, and `docs/guide.md` (Flow intro, `LOOP` row, drive-loop paragraph), describe the `passDriver: script` behavior of item 6 and item 8; no statement in `docs/guide.md` or manage.md says every drive-loop pass is a `drive once` session without the `passDriver` condition.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry covering the script, the Driver handoff, the end-state rule, and the guide.
- [ ] No INVARIANTS.md regressions: every statement of the end-state rule and the handoff routing agrees across `agents/`, `commands/`, `pipelines/`, `references/`; no new path opens, un-drafts, or merges a PR outside tech-lead and Auto-merge; plugin files are named `${CLAUDE_PLUGIN_ROOT}/...`.

## Open questions

none

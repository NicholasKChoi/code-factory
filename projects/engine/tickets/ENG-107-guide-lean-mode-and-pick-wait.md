# ENG-107: Document lean mode and the idle-start skip in docs/guide.md

- **Type**: Docs
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents (the guide must match `commands/manage.md`, which is read-only here)
- **Unverified assumptions**: none
- **LOC estimate**: 0 (about 15 doc lines in docs/guide.md; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item tagged (docs), from `discovery/docs-2026-11-18-1.md` item 1

## Context

`docs/guide.md` is the full reference but never mentions lean mode (`manage next|run|drive lean`,
`drive-loop.sh --lean`, `next.sh <dir> lean`) or that `drive-loop.sh` ends without a claude session on
`pick: wait`. A user who wants a cheap unattended drive cannot find the flag from the guide. CONTEXT.md
lists the guide only as the full reference, not as the authority for a contract, so the code and
`commands/manage.md` stay the source of truth; this is a docs-only change.

## Scope

Edit `docs/guide.md` only. Each claim is checked against `commands/manage.md` (section `## Lean`, Mode
`next` step 2, and the Mode `drive` lean text), `scripts/next.sh` (header: the `lean` form, `pick: drained`,
`pick: wait`) and `scripts/drive-loop.sh` (header: `--lean`, the `pick: wait` sentence).

- "Spend where the risk is" bullet (the tiering paragraph): add that a `lean` pass exists for low-cost
  work, and where it is described. Claim to add: a lean pass works only on `low` risk tickets and only on
  steps whose resolved model is sonnet or haiku, never lowering a model; the rest waits for a full pass.
- The drive paragraph (the `driveOnAnswer` section, `scripts/drive-loop.sh`): add the `--lean` option
  (each pass runs as `drive once lean`) and the trailing `lean` on `manage next`, `run`, and `drive`.
  State what lean defers (milestone records, RCAs, `(debug)` items, so no designer, planner, debugger, or
  retro; `standard` and `high` rows and tickets) and that deferrals are reported under Needs you as
  Deferred (lean). State that a lean drive ends as drained when nothing a lean pass can do remains.
- The same paragraph states the drive runs passes "until one changes nothing": add that when `next.sh`
  prints `pick: wait` (only owner answers can move the project), `drive-loop.sh` ends before the pass
  and starts no claude session, so an idle start costs nothing.

**Out of scope:** `scripts/control.py` owner actions (discovery item 2, not filed); README.md; any change
to `commands/`, `scripts/`, or CHANGELOG.md (docs-only; no behavior changes).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] docs/guide.md describes the lean option on `manage next`, `run`, `drive` and on `drive-loop.sh`, what
  it restricts (risk and model) and what it defers, matching `commands/manage.md` `## Lean`.
- [ ] docs/guide.md says a `pick: wait` ends `drive-loop.sh` before the pass with no claude session
  started, and the "until one changes nothing" sentence no longer implies an idle start runs a pass.
- [ ] Every statement added is true against `commands/manage.md`, `scripts/next.sh` and
  `scripts/drive-loop.sh` at the base; the implementer's report cites the source for each.
- [ ] No other doc or code file changes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

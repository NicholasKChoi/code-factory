# ENG-030: Triage untagged backlog items in every drive pass, and log it

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated (adjacent: commands/manage.md)
- **Unverified assumptions**: none
- **LOC estimate**: 30 (prose edits in commands/manage.md Backlog intake, Mode: `run` step 0, Mode: `next` step 2, Mode: `drive`; wording fixes in pipelines/*.md and docs/guide.md where they restate the rule)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Backlog triage step is skipped silently in drive passes" (GitHub #49)

## Context

Untagged backlog items pile up (18 reported) in drive passes with `questionBoard` true, and no run log says triage ran or was skipped.

### Cause

Backlog intake runs in exactly two places in `commands/manage.md`: as the step after reconcile in Mode `run` (Mode: `run`, step 0), and inside discovery and milestone stage 0 for their own items. `next` step 2 picks one mode by first match and each mode starts from its own steps, so a pass that picks `milestone <id>` (the first match whenever `checkpoint.json` `milestone` is set), `debug`, `discover`, or `retro` never reaches Mode `run` step 0 and never triages. Milestone stage 0 asks only when it starts a milestone. Even a `run` pass writes nothing to the run log when it files, tags, or finds no untagged items, so a skipped triage and a clean one look the same. Backlog intake also says "a drive pass leaves them" for the no-board case, which reads as permission to skip the step in a drive.

### Evidence

Run logs under `reports/` that mention triage are rare (the 18:41 pass is one of the few); the logged picks include `milestone M1 (waiting on Q4)` and `discover (standalone scanner due)` passes that never mention backlog intake. Why nothing caught it: the rules are prose run by a model, with no log line to assert on.

## Scope

- Make backlog intake a step of every drive pass, done before the pick, whichever mode the pick is (including `milestone`, `debug`, `discover`, and `retro`), not only a step of Mode `run`. With `triage.auto` it tags each untagged item; with `questionBoard` true it files one triage question per untagged item not already on the board; neither: an interactive session asks, a drive pass leaves them. It never waits. Edit in place: Backlog intake, Mode `run` step 0 (point at the shared step instead of restating it), Mode `drive` and `next` step 2 where they sequence a pass.
- Add run log lines for intake in every pass that does it: one when it files or tags an item (reusing the existing `triage: <item> -> <tag> (auto)` form for auto tags), and one that records the count of untagged items found and what was done (filed, tagged, left because neither `triage.auto` nor `questionBoard` applies, or none found). State the line formats once, in Run log or Backlog intake.
- Fix every statement the change makes untrue: grep manage.md, `pipelines/*.md` (discovery.md, milestone.md, standalone.md, docs.md), `docs/guide.md`, and README.md for text that says triage happens only at `run`'s reconcile, only at milestone stage 0, or that a drive leaves untagged items. Scope names the statements; the implementer writes the replacement.
- Do not touch the uncommitted owner edits to commands/manage.md (init and allow work); this ticket's edits are the triage prose only and must apply cleanly on top of them.

**Out of scope:** changing the triage question's options or recommendation rules; `triage.auto` semantics; the scanner's `autoFile`; a script that does the intake; init/allow work.

## Diagrams

Changes a core control loop (the manager's pass order).

```mermaid
flowchart LR
  subgraph read
    A[drive pass starts] --> B[backlog intake: untagged items]
  end
  subgraph act
    B -->|triage.auto| C[tag item]
    B -->|questionBoard true| D[file triage question]
    B -->|neither| E[leave item]
    C --> F[pick mode and run it]
    D --> F
    E --> F
  end
  subgraph record
    F --> G[run log: triage lines and intake count]
  end
```

## Acceptance criteria

- [ ] The manager text sequences backlog intake before the mode pick in a drive pass, so a pass that picks `milestone`, `debug`, `discover`, or `retro` also triages; Mode `run` step 0 no longer carries a second copy of the rule that can disagree with it.
- [ ] Every drive pass that does intake appends a run log line recording how many untagged items it found and what it did with them, including when it found none; each tag or filed question also gets its own `triage:` line.
- [ ] Intake never waits on an answer, never asks interactively in a drive pass, and never tags a milestone-recommended item under `triage.auto` (existing rules kept).
- [ ] No doc in manager.md, `pipelines/`, `docs/guide.md`, or README.md says triage happens only at `run`'s reconcile or at milestone stage 0, or that a drive pass leaves untagged items when `questionBoard` is true or `triage.auto` is true (a doc search scoped to those paths; no match count).
- [ ] Only triage text in commands/manage.md changes: a `git diff` of it shows no hunk outside the triage-related passages, and applies without conflict over the owner's uncommitted init/allow edits.
- [ ] `commands.lint` and `commands.unit` pass; CHANGELOG.md `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

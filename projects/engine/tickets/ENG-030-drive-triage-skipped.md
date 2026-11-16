# ENG-030: Triage untagged backlog items in every drive pass, and log it

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: standard
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable; No owner answer is lost (adjacent: commands/manage.md, pipelines/*.md)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose edits in commands/manage.md Backlog intake, Run log, Mode: `next` step 3, Mode: `run` step 0, Mode: `drive`; pipelines/discovery.md step 4; pipelines/milestone.md stage table, `0 criteria`, and stage `1b`; docs/guide.md and README.md had no untrue statement at the base, so likely none there)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Backlog triage step is skipped silently in drive passes" (GitHub #49)

## Context

Untagged backlog items pile up (18 reported) in drive passes with `questionBoard` true, and no run log says triage ran or was skipped.

### Cause

Backlog intake runs in exactly three places: `commands/manage.md` Mode: `run` step 0 (after reconcile), `pipelines/discovery.md` step 4 (for the items that discovery pass just filed), and `pipelines/milestone.md` stage `0 criteria` (when it starts a milestone). `commands/manage.md` Mode: `next` step 2 picks one mode by first match and step 3 runs that mode's own steps, so a pass that picks `milestone <id>` (the first match whenever `checkpoint.json` `milestone` is set), `debug`, `discover` (only its own new items), or `retro` never triages the backlog's other untagged items. Even a `run` pass writes nothing to the run log when it files, tags, or finds no untagged items, so a skipped triage and a clean one look the same. Backlog intake's Triage paragraph says "a drive pass leaves them" for the no-board case, and discovery.md step 4 says "a drive pass leaves them for the next `run`", which read as permission to skip the step in a drive.

### Evidence

Run logs under `reports/` that mention triage are rare (`reports/run-20261115-1841.md` is one of the few); the logged picks include `milestone M1 (waiting on Q4)` and `discover (standalone scanner due)` passes that never mention backlog intake. Why nothing caught it: the rules are prose run by a model, with no log line to assert on, and no test reads the triage prose.

## Scope

- **One intake rule** (respec 2), stated once in `commands/manage.md` Backlog intake: a pass that holds the manager lock does backlog intake exactly once. With `triage.auto` it tags each untagged item it may tag; with `questionBoard` true it files one triage question per untagged item not already on the board; with neither, an interactive session asks them and a drive pass leaves them. It never waits on an answer. Each intake covers every untagged item in the backlog, not only items filed this pass.
- **Where intake runs in the pass** (respec 2), all stated in Backlog intake:
  - A `run` (picked by `next` or asked for by name) does it at step 0, after reconcile (0.1 to 0.4), so an item whose ticket just merged or that has a row is not re-asked.
  - A `discover` (picked or named) does it at discovery.md step 4, after the scanners filed their items, so the new items reach the board the same pass; that one intake also covers the backlog's older untagged items.
  - A `milestone <id>`, `debug`, or `retro` picked by `next` (interactive or drive) does it right after the lock, before the mode's own steps. A `milestone <id>` asked for by name does it at stage `0 criteria` when it starts a milestone, through the same shared step, and otherwise none; a `debug` or `retro` asked for by name does none.
  - A drive's terminal pick that holds the drive lock (`retro` at milestone close, a `new milestone` stop) does intake and writes its count line before the drive ends, so the stuck backlog still reaches the board. A pick that takes no lock (`next`'s "no active milestone" stop, a drive's `no milestone` terminal) does none.
  - A non-`run` pick gets intake only, not `run`'s reconcile.
  - A pass whose pick changes mid-pass (`milestone M1 -> run`) still does intake once.
- **Callers refer, never restate** (respec 1). Edit in place so each points at Backlog intake and does not carry its own copy of the branches:
  - `commands/manage.md` Mode: `next` step 3 (where the lock is taken) and Mode: `drive` where it defines a drive pass: a pointer to Backlog intake for where intake runs.
  - `commands/manage.md` Mode: `run` step 0: the paragraph after reconcile that restates the intake branches becomes a pointer (intake runs here for every `run`).
  - The named-mode behavior (`discover`, `milestone <id>`, `debug`, `retro`) lives in Backlog intake; their Mode sections in `commands/manage.md` are not edited.
  - `pipelines/discovery.md` step 4: its restatement of the branches, including "a drive pass leaves them for the next `run`".
  - `pipelines/milestone.md` stage `0 criteria`: the triage question it adds to the criteria round, and the stage table row for `0 criteria` ("triage of untriaged backlog items" at the base), so stage 0 does not file a second triage question for an item intake already filed or tagged this pass. The owner still gets the criteria and the triage questions in one wait when stage 0 starts a milestone.
  - `pipelines/milestone.md` stage `1b`: the sentence "Ask the triage questions in stage 0's round when they have not been asked, so the owner has one wait, not two" no longer fits once intake files them every pass; reword it to say intake files them.
- **Run log** (respec 2): in every pass that does intake and keeps a run log (`run`, `drive`), terminal drive picks included, append one line per pass (once even when the pick changes mid-pass) that names the count of untagged items found and what was done (filed, tagged, left because neither `triage.auto` nor `questionBoard` applies, or none found), written even when none were found; plus one `triage:` line per item tagged or question filed (reusing `triage: <item> -> <tag> (auto)` for auto tags). State the line formats once, in Run log or Backlog intake; the wording is the implementer's.
- Fix every other statement the change makes untrue: grep `commands/manage.md`, `pipelines/*.md` (discovery.md, milestone.md, standalone.md, docs.md), `docs/guide.md`, and README.md for text that says triage happens only at `run`'s reconcile or only at milestone stage 0, or that a drive leaves untagged items when the board or `triage.auto` applies. Known at the base: Backlog intake's Triage paragraph ("`run` files them at its reconcile ... (a drive pass leaves them), and the milestone pipeline's stage 0 asks them"), discovery.md step 4, milestone.md's `0 criteria` table row, stage `0 criteria`, and stage `1b`; docs/guide.md and README.md had none. Scope names the statements; the implementer writes the replacement. New prose names plugin files as `${CLAUDE_PLUGIN_ROOT}/...`.
- Add an entry under CHANGELOG.md `## Unreleased`.

**Out of scope:** changing the triage question's options or recommendation rules; `triage.auto` semantics; the scanner's `autoFile`; a script that does the intake; running reconcile in non-`run` passes; init/allow work (except the one-line `commands/init.md` edit in rework 1).

## Diagrams

Changes a core control loop (the manager's pass order).

```mermaid
flowchart LR
  subgraph read
    A[pass starts] -->|no active milestone| N[no lock, no intake]
    A --> L[take manager lock]
    L -->|run| R[reconcile] --> B
    L -->|discover| S[scanners file items] --> B
    L -->|milestone, debug, retro pick; terminal drive pick| B[backlog intake once: all untagged items]
  end
  subgraph act
    B -->|triage.auto| C[tag item]
    B -->|questionBoard true| D[file triage question]
    B -->|neither| E[ask in session, or leave in a drive]
    C --> F[rest of the picked mode's steps; callers point at Backlog intake, do not repeat it]
    D --> F
    E --> F
  end
  subgraph record
    B --> G[run log: one intake count line, one triage line per item]
  end
```

## Acceptance criteria

- [ ] (respec 2) Backlog intake states the rule once: a pass holding the lock does intake exactly once, over every untagged item; `run` step 0, discovery.md step 4, milestone stage 0, `next` step 3, and `drive`'s pass definition point at it and carry no second copy of its branches.
- [ ] (respec 2) Backlog intake says where intake runs: a `run` after reconcile; a `discover` at discovery.md step 4 after the scanners filed; a `milestone <id>`, `debug`, or `retro` picked by `next` right after the lock; a named `milestone <id>` at stage 0 when starting a milestone; a named `debug` or `retro` not at all; a non-`run` pick without reconcile.
- [ ] (respec 2) A drive's terminal pick that holds the drive lock does intake and writes its count line before the drive ends; a pick that takes no lock (no active milestone) does no intake and writes no count line.
- [ ] (respec 2) Every pass that does intake and keeps a run log appends exactly one line naming the count of untagged items found and the action taken, including when none were found and when the pick changes mid-pass; each tag or filed question also gets its own `triage:` line.
- [ ] Intake never waits on an answer, never asks interactively in a drive pass, and never tags a milestone-recommended item or a milestone-scanner item under `triage.auto` (existing rules kept).
- [ ] (respec 1) Milestone stage 0 files no triage question for an item intake already filed or tagged in the same pass, and still presents the criteria and any outstanding triage questions in one owner wait.
- [ ] (respec 2) No doc in `commands/manage.md`, `pipelines/`, `docs/guide.md`, or README.md says triage happens only at `run`'s reconcile or only at milestone stage 0, or that a drive pass leaves untagged items when `questionBoard` or `triage.auto` is true; this covers discovery.md step 4's "a drive pass leaves them for the next `run`", milestone.md's `0 criteria` table row, and stage `1b`'s "Ask the triage questions in stage 0's round" sentence (a doc search scoped to those paths; no match count).
- [ ] (respec 1) Only triage and intake text changes in `commands/manage.md`: a `git diff` of it against the base shows no hunk outside Backlog intake, Run log, Mode: `next`, Mode: `run` step 0, and Mode: `drive`'s pass definition.
- [ ] `commands.lint` and `commands.unit` pass; CHANGELOG.md `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-15

- Underspecified: "before the pick" left the lock, reconcile, double runs in `run`/discovery/milestone, and non-drive entry to guesswork; the conflict-over-uncommitted-edits criterion could not be checked from a clone; "manager.md" was a wrong path.
- Changed: one rule (once per pass, after the lock, before the mode's steps; callers refer), named non-drive entry behavior, added discovery.md step 4 and milestone.md stage 0 as Scope edits, dropped the owner-edits clause, fixed the path and named the base statements.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-15

- Underspecified: "after the lock, before the mode's steps" conflicted with `run`'s reconcile and discovery's scanners, left no-lock and terminal drive picks open, and put named-mode text outside criterion 7's allowed hunks.
- Changed: intake point per mode (`run` after reconcile, `discover` at step 4 covering older items too, other picks after the lock), terminal picks with the lock do intake, no-lock picks do none, named-mode text lives in Backlog intake, milestone.md stage `1b` reworded.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-15 (review, text)

Findings (review tip 4276c17; full replacement text for each is in `reports/ENG-030-review-1.md`, Blocking findings 1-4; copy it verbatim):

- `commands/manage.md:162` (text): Intake paragraph's first sentence contradicts its own per-mode list. Replace from "**Intake**:" through "not only items filed this pass." with the text in review finding 1.
- `commands/manage.md:183-186` (text): count-line format cannot record a pass that both tags and files, and mislabels an interactive `run`. Replace the paragraph starting "A pass that does intake and keeps a run log" with the text in review finding 2 (fixed-field line `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>`).
- `pipelines/milestone.md:102-103` (text): the sentence "Backlog intake files the triage questions each pass, so they are already on the board" is false without a board, under `triage.auto`, and past stage 0. Replace with the text in review finding 3.
- `commands/init.md:196-197` (text): "They are triaged at the first `run`" is stale. Replace with the text in review finding 4. This one-line edit is in scope.

Required fixes:

- [ ] Apply review findings 1-4 replacement text verbatim.
- [ ] Update the Out of scope line was done by the manager; do not touch `commands/init.md` beyond the one line.
- [ ] Rerun lint and unit; commit to the branch.

## Rework 2 - 2026-11-15 (review, text)

Findings (review tip 0754705; replacement text in `reports/ENG-030-review-2.md`, Blocking finding):

- `CHANGELOG.md:5-8` (text): the `## Unreleased` bullet still says intake runs in "every pass that holds the manager lock" and shows the old count-line form. Replace the bullet with the replacement bullet in the review report.

Required fixes:

- [x] Replace the CHANGELOG bullet verbatim with the review report's replacement; change nothing else.

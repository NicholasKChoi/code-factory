# ENG-155 ticket report 1

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md

## Summary

ENG-155, "Route the driver handoff in the manager, read driver-written Rework, and document the driver".
Component commands, Feature, M4, Risk high (it changes the manager's load sequence, which is a core
control loop, and it touches "Rules agree across agents"). LOC estimate 190: the new
`scripts/driver-handoff.py` is about 90, and about 100 lines of prose. Depends on ENG-154, from the plan's
dependsOn for F. ENG-154 itself depends on ENG-150, ENG-152 and ENG-153, so A's manage.md Rework-in-place
change lands first. Covers M4.3 (the manager routes the handoff) and M4.4 (docs).

The Scope has these parts:
- The new `driver-handoff.py`. `list` and `done` have stated stdout forms and exit codes, and `done` rewrites the file atomically.
- Its allow rule in `allow.sh`, `init.md` and `upgrade.md`.
- A new manage.md Load state `### Driver handoff` section.
- A Rework-in-place note on driver-written sections.
- One end-state rule for `criterion:` lines, stated in `references/common.md` and applied at every reader of a reworked ticket's criteria: implementer, review (Delta mode and Contract), acceptance-test, ticket re-spec, and the `templates/ticket.md` history comment.
- The Fresh-session loop and Mode `status` text.
- The `docs/guide.md` passages that `passDriver: script` makes untrue, plus the opt-in.
- CHANGELOG.

The criteria cover:
- the script's exit codes, including the rejected alternative of matching only the id or only the report;
- `done` failing closed;
- allow coverage;
- each prose section;
- a doc-wording search for the old end-state statements.

## Departures from the plan (outline F)

- **New script.** I added `scripts/driver-handoff.py` (not in outline F) for spec-gate item 16, since F is high risk. With pure prose, nothing could test the handoff bookkeeping: retiring an entry as soon as it is routed, so a pass that stops partway never routes an entry twice, and failing closed on a malformed line. The script brings an allow rule and edits to `init.md` and `upgrade.md`, and On merge adds it to CONTEXT.md Key surfaces.
- **End-state rule sites.** Outline F names only `agents/review.md` for the `criterion:` lines. My search found the same end-state rule in `agents/implementer.md`, `agents/acceptance-test.md`, `agents/ticket.md` (Re-spec), and `templates/ticket.md`. Item 17 and "Rules agree across agents" require each of them to be edited, so they are in Scope.
- **Which modes route the handoff.** Only `run` and every `drive` pass route it, before the pick. Interactive `milestone`, `debug`, `retro`, `discover` and `babysit` do not. A handoff that is left in place makes the driver exit 10, so the fallback session of the pass that wrote it routes it.

## Diagrams

Two diagrams:
- a cross-component flowchart (driver, handoff file, drive loop, manager, agents, ticket);
- a read/act/record flowchart of the new load step.

## Open questions

None.

## Overlap with sibling tickets

- **ENG-150 (A)** edits manage.md Rework in place step 1 and the Report sections of the same agents. F edits other sections of those agents and adds a note to Rework in place. F waits on A through ENG-154.
- **ENG-151 (B) and ENG-154 (E)** each add allow rules to `allow.sh`, and E edits the `upgrade.md` lookup list. F also edits these lists. Scope gives a rule: the `init.md` and `upgrade.md` lists name every no-flag script, the B and E ones included. Outline E does not list `commands/init.md`, so F's rule covers that gap.
- **ENG-152/153 (C/D)** define the handoff line format. F's parser takes it from the design's line form. If C's ticket adds fields or line kinds to the file, `driver-handoff.py list` must accept them: check this when C's ticket is gated.

## Lint

- The `ticket-lint.py --spec /home/choin/git/code-factory origin/main <ticket>` run first reported 5 errors:
  - Invariants did not name 'No owner answer is lost', triggered by the `bot/tests` token. I reworded that sentence.
  - `run-pass.py` and `reports/driver-handoff.md` were not marked new. I marked them new.
- After the fixes it is clean, also with `--graph TASK-GRAPH.md`.
- No self-check report: the ticket is high risk, so spec-gate runs the checklist.
- The searches behind items 2, 11 and 17 ran on tests, agents, commands, references, templates, docs, guide and README. Their sites are listed in Scope items 2, 5, 6 and 8, and in the existing-tests rule.

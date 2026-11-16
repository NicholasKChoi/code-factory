# ENG-030 ticket, re-spec 2

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-030-drive-triage-skipped.md

ENG-030 "Triage untagged backlog items in every drive pass, and log it" (Bug, commands, Milestone none, Risk standard, about 40 prose lines, no dependencies). I folded in all four gaps from spec-gate 2:
1. A `discover` pass, whether `next` picks it or it is asked for by name, does its one intake at discovery.md step 4, after the scanners file their items. That intake also covers older untagged items.
2. Every `run` does intake at step 0, after reconcile. A `milestone`, `debug` or `retro` picked by `next` does it right after the lock. A named `milestone` does it at stage 0 when it starts a milestone. A named `debug` or `retro` does none.
3. Intake needs the lock. A terminal drive pick that holds the drive lock (`retro`, the `new milestone` stop) does intake and writes the count line. A pick with no lock (no active milestone) does none. The count line is written once even when the pick changes mid-pass.
4. The named-mode text lives in Backlog intake, so Acceptance 7's hunk list still holds and the Mode sections are not edited.

I also added milestone.md stage `1b`'s "Ask the triage questions in stage 0's round..." sentence to Scope and to the doc-search criterion. The LOC note now says docs/guide.md and README.md likely need no change. The changed criteria are tagged `(respec 2)`, and there is a `## Re-spec 2` section. ticket-lint passes.

Diagrams: the control-loop flowchart is updated. It shows the no-lock branch and three intake points: after reconcile for `run`, after the scanners for `discover`, and straight after the lock for the other picks.

Open questions: none.

Overlap with other tickets: none found.

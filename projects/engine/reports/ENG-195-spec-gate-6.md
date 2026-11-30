# ENG-195 spec-gate report 6

Base: origin/main (fetched), plus origin/eng-180-board-followup-same-thread read for the dependency. ticket-lint: exit 0, no errors; only sibling-overlap warnings (see Notes). No scratch checkout made; judged from file reads.

Reports 2 and 4's gaps are closed by Re-spec 1 and 2: the no-sha rule has no date, transitions are defined per commit by header-named cells, `handoff` is keyed on a `retro:` field, and `trigger` owns the previous-vs-active choice and the undecided exit, each with tests on the script.

## Notes

- Checked and correct: `checkpoint_window` (scripts/retro-gather.sh lines 126-141) accepts only `lastRun` and `sha`, so the `stateSha` alias is a real change. `bot/board.py` (at the ENG-180 tip) keeps fields outside `FIELD_ORDER` (line 126), uses `FIELD = ^([a-z]+): ?`, so `retro:` parses. `board.py add` takes arbitrary `key=value`, so filing with `retro=<id>` works. `scripts/next.sh` finds `board.py` through `$here/../bot/board.py`, as the ticket says. ENG-180's migration pattern (header, shape-block insert) exists for the new migration to follow.
- Doc search (`retro has run`, `retro ran`, `retro.lastRun`, `retro due`) over agents, commands, pipelines, docs, templates found exactly the sites Scope lists (manage.md 1127, 1133, 1297, 1350, 2129; docs/guide.md 272, 482; pipelines/discovery.md 82; milestone.md 179; retro.md 48). No other stale statement.
- Migration number: origin/main already has 013 and 014 (`stateVersion: 14`), while ENG-180's branch still adds `013-board-followup.sh` with `stateVersion: 13`. ENG-180 must renumber to 015 when it rebases. ENG-195 says "one above the highest at the implementer's base" and "re-check at every rebase", which holds. Do not start ENG-195 before ENG-180 is integrated.
- sibling-overlap warnings (ENG-183, 184, 185, 186, 187, 193, 197, 198 on `commands/manage.md`, `docs/guide.md`, `templates/REPO.md`): the shared edits are different paragraphs, and the only hard collisions are the `stateVersion` line and migration number, which the renumber rule covers. They can run in parallel; the later one rebases.
- Invariants: add "No owner answer is lost" is already listed. Correct.
- Size 315 LOC under the cap. Risk `high` is right (deletes an unanswered board item, which a revert does not undo; order of operations). No exception clause is added against a rule stated elsewhere without its statements being listed.

## Spec gaps

- Acceptance "(respec 2) Prose, scenario" / Scope `manage.md` Handoffs (untested hotspot, high risk) - The deletion of a board item is the action a revert does not undo and the owner never saw, and it is where the original bug lived. After the re-spec the decision (`clear` or `keep`) is tested in the script, but the act is still prose: "deleted only on a `handoff: clear` line" and "a non-zero exit or denied call keeps it" are met only by a reviewer reading the quoted prose, and the criterion says so. A manager that deletes on `keep`, on exit 1, or on a stale `lastRun` fails no test. The same holds for "a non-zero `trigger` stops the pass instead of falling to Next milestone". Tech-lead has no waiver for a hotspot met only by reading. Fix: move the delete into the script. For example `handoff <PROJECT_DIR> <board item id>` deletes the item through `board.py delete` itself when, and only when, it prints `handoff: clear`, and says so in the line (`handoff: clear ... deleted`); every `keep` and every non-zero exit leaves `QUESTIONS.md` byte-identical. Add tests that assert the board file: item absent after `clear`, and the file unchanged after each `keep` case (no `retro` field with the same `blocks`, undecided `due`, no transition) and after exit 1. The prose then only calls `handoff` per retro-handoff item and needs no delete rule of its own. For the fall-through, state the tested contract the prose relies on (`trigger` exits non-zero and prints no `retro:` line when undecided, already criterion 3 of respec 2) and keep the prose to "a non-zero exit stops the pass".

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0

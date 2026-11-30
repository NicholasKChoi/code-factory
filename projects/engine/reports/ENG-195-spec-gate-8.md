# ENG-195 spec-gate report 8

Base: origin/main (fetched). ticket-lint: exit 0, no errors, only sibling-overlap warnings (see Notes). No scratch checkout; judged from file reads.

Report 6's one gap (the retro-handoff deletion and the stop on an undecided `trigger` were prose only at a high-risk hotspot) is closed by Re-spec 3. `handoff` now runs `board.py delete` itself, only on `clear`, and says so in its line. Every `keep` and every non-zero exit leaves `QUESTIONS.md` byte-identical, and a criterion tests the board file for each case. The prose only calls the scripts and stops on a non-zero exit, relying on the tested `trigger` contract.

## Notes

- `bot/board.py` has `delete <id>` on origin/main and at the ENG-180 tip, so the delete path the script calls exists. `board.py` keeps fields outside `FIELD_ORDER`, so `retro:` survives.
- origin/main holds migrations through 014 and `stateVersion: 14`. The ticket says to number from main at implement time (015 or later) and to renumber together with `stateVersion` and the test. ENG-180 is `in_review` and also needs renumbering. Start ENG-195 only after ENG-180 integrates, as its Depends on says.
- Sibling-overlap warnings (ENG-183, 184, 185, 186, 187, 193, 197, 198 on `commands/manage.md`, `docs/guide.md`, `templates/REPO.md`, `TASK-GRAPH.md`): the shared edits are different paragraphs. The only hard collision is the `stateVersion` line and migration number, which the renumber rule covers. They can run in parallel, and the later one rebases.
- Risk `high` is right. Each hotspot has a failing test:
  - the deletion of an unanswered board item: board-file criteria for `clear`, every `keep`, and exit 1;
  - the previous-vs-active milestone choice: `trigger` tests;
  - an undecided answer never reading as `no`: `trigger` and `handoff` tests.
- No exception clause is added against a rule stated elsewhere without its statements being listed.

## Verdict
verdict: READY

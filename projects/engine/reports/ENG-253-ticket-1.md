# ENG-253 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-intake-py-match-tag-tally.md`

## Summary

"Add scripts/intake.py (match, tag, tally) and call it from Backlog intake". Feature, component `scripts`, Milestone M6 (M6.4, M6.5), Priority high, Risk standard, Depends on ENG-246, 230 LOC of business logic. Branch `eng-253-intake-py-match-tag-tally`, based on the ENG-246 branch. No scratch checkout was made (file reads at `origin/main` were enough), so there is nothing to remove.

The ticket covers:
- The `match`, `tag`, and `tally` CLI.
- The extraction rule.
- DQ5, settled to the plan defaults: flat symbol comparison once a file is shared, and `Source` read for the external-id comparison only.
- DQ6, settled to the plan default: only `discovery.md`, `retro.md`, and `standalone.md` call `intake.py match`. I checked `docs.md`, `debug.md`, and `milestone.md`, and none restates a match rule.
- `next.py` and `run-pass.py` switching to `tag()`.
- The manage.md Backlog intake shrink.
- `agents/discovery.md` pointing at the script header, because it has no PROJECT_DIR and cannot call the script.

The criteria are 12:
- Match-table rows, multi-file flat comparison, extraction cases, order and candidates, board off and QUESTIONS.md missing, `tag`, `tally`, and the `next.py`/`run-pass.py` switch.
- Import isolation.
- `test_allow_coverage.py` and `test_load_budget.py`.
- A review-checked prompt criterion.
- No INVARIANTS.md regressions.

Diagram: none required. Open questions: 0.

## Findings the manager should know

1. **Module-name collision (found while exploring, folded into Scope and criteria).** `bot/intake.py` already exists. `bot/run.py` does `import board` and then `import intake`. `bot/board.py` runs `sys.path.insert(0, scripts)`. So a new `scripts/intake.py` would shadow the bot's module and break the Discord bot. `tests/acceptance/test_control.py` and `test_drive_loop.py` import the bot's `intake` by name and have the same problem.
   - The ticket makes `next.py` and `run-pass.py` load the script by file path under a different module name.
   - The ticket changes the `bot/board.py` path insert so `bot/` keeps winning.
   - The ticket has the tests that use the bot's `intake` load it by path.
   - A guard criterion covers this. It holds at the base only because `scripts/intake.py` does not exist there; it exists to catch the break the change would cause.
   - This needs designer awareness. The design's module name was not renamed, since ENG-246's allow rule already names `intake.py`.
2. **Design Default is vacuous in practice.** The Default says `next.py`'s anywhere-in-bullet rule differs from manage.md's for multi-line bullets. It does not: both `next.py` and `run-pass.py` scan only lines starting `- `. The ticket says so, and `test_next.py` rows already cover the case. The switch is a pure refactor.
3. **Decisions I made where the design is silent** (all in Scope):
   - Open tickets come from every project under `FACTORY_DIR/projects/`, matching `agents/discovery.md`.
   - Board items come from the given project only, and an unanswered item counts, queued ones included.
   - A BACKLOG bullet is a `- ` line plus its indented lines.
   - Files compare by exact string, with no basename matching.
   - A URL is never a file.
   - A trailing sentence period is stripped from file tokens.
4. **Residual risk.** The design's file rule (a token holding a `/`) treats prose such as "and/or" as a file. I kept the design literal and did not narrow it. It only produces a false match when a finding and an item share that token and both name no symbols.
5. **Unverified assumption.** The permission classifier may not accept a quoted finding containing backticks and `#` under the `intake.py *` rule. Tests cannot exercise it.

## Sibling overlap

`ticket-lint --graph` warns `sibling-overlap` with ENG-250, ENG-251, ENG-252, and ENG-254, plus new-path warnings for `scripts/intake.py` (the new file). I kept Depends on ENG-246 only, as instructed.

- Real overlap: ENG-254 also edits `scripts/run-pass.py`. ENG-254 changes the Rework helpers and `Pass.bounce`. ENG-253 changes only the `TAG` constant and the backlog check in the handoff reader. These are different regions, so the conflict is mechanical.
- Real overlap: `commands/manage.md` is shared with ENG-250, ENG-251, ENG-252, and ENG-254, each in a different section. It is a `hubFiles` entry, so it needs no dependency.
- Mentions only, not edits: `docs/guide.md`, `scripts/allow.sh`, `scripts/state.py`, `scripts/declines.py`, `tests/acceptance/test_lock.py`, `test_allow_coverage.py`, and `verdict.py`. They appear in the text as exemplars or "unchanged" notes, not as edits.

`ticket-lint` exits 0 with warnings only, and the self-check item list does not apply (standard risk).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-253-intake-py-match-tag-tally.md
risk: standard
questions: 0

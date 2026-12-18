# ENG-243 spec gate (round 2)

Read at origin/main. ticket-lint: no errors; one warning (review-only criterion at line 39), judged below.

## Notes

- Criterion 3 (`agents/babysitter.md` description names the stop report) is review-checked. It is prose in an agent description, which no test can run, so item 2 allows it.
- Grounding holds. `commands/manage.md` line 2234 is the "No verdict word" bullet. It already carries the parenthetical "(the babysitter's step-1 stop ...)" but does not require the report to match one of the three texts, so the Bug is real. The three Tick step 1 texts at `agents/babysitter.md` lines 24-26 match the ticket's quotes. The Rules missing-output rule (manage.md ~2299-2311) exists. The `ci` route retire list at line 360 does say "a step-1 stop report".
- Size: `manage.md` is 177358 bytes against `MANAGE_LIMIT` 180000, so about 2.6 KB of headroom. ENG-242 and this ticket both add a few lines, which fits. The "capped by the load budget" reasoning is sound.
- No other statement of the quiet-route rule exists in agents/, commands/, references/, docs/ or pipelines/ (searched "No verdict" and "no verdict word"). There is no exception clause, so item 17 does not apply.
- Context: "the base prose ends it quietly on any verdict-less report" is accurate in effect. State it as "the base bullet does not require a match".

## Spec gaps

- Dependencies - The header says `Depends on: ENG-242, ENG-244`, but Scope justifies only ENG-242 (shared hub file `manage.md` and the shared load budget). ENG-244 edits `scripts/drive-end.py`, `bot/run.py`, `tests/acceptance/test_drive_end*.py` and `docs/guide.md`. It touches neither `manage.md` nor `agents/babysitter.md`. An implementer cannot tell why this ticket waits on it, and the graph row carries the same unexplained edge. Proposed fix: drop ENG-244 from the ticket's `Depends on` (the manager updates the TASK-GRAPH row), or state the real shared file or contract in Scope. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1

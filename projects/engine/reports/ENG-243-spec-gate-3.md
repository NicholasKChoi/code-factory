# ENG-243 spec gate (round 3)

Read at origin/main. ticket-lint: no errors; two warnings, judged below.

## Notes

- The round 2 gap is closed. `Depends on` is now ENG-242 only. Scope justifies it: both tickets edit `commands/manage.md` and share the load budget. The TASK-GRAPH row already shows ENG-242 alone.
- Lint warning `review-only` (criterion 3, the `agents/babysitter.md` description): it is prose in an agent description, which no test can run, so a reviewer may confirm it.
- Lint warning `sibling-overlap` with ENG-244 on `docs/guide.md`: ENG-243 Scope only says `docs/guide.md` stays true and does not edit it, so no ordering is needed.
- Grounding holds. The "No verdict word" bullet is at `commands/manage.md` line 2234 and has the parenthetical the ticket describes. The three Tick step 1 texts in `agents/babysitter.md` match the ticket's quotes. The description lists GREEN, PENDING, RERAN, FIXED, or ESCALATE.
- Size: `manage.md` is 177358 bytes against `MANAGE_LIMIT` 180000. A few added lines fit, and ENG-242 adds some too, so watch the shared headroom.
- No exception clause is added, so item 17 does not apply. Risk `standard` is right for prose in a command and an agent description.

## Verdict
verdict: READY

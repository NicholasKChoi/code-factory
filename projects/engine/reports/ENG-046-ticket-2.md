# ENG-046 ticket, re-spec 1

**File**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-046-replay-guard-message-when-origin-did-not-move.md

**Summary**: "Make the replay guard's stop message say so when origin did not move" (Chore, scripts, about 15 LOC, no dependencies). Spec-gate gap 1 was right. `prev == origin/<branch>` is also the state in `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed`: an earlier stopped call fetched an origin move. Ancestry cannot tell that case from a local rewrite, because a rewrite's old commits may still be reachable. So I took the neutral-message option and did not invent an observable.

When `prev` is non-empty and equals `origin/<branch>`, the stop keeps the guard's current leading statement. It adds that this call's fetch did not move origin and that the branch does not descend from it, and names both causes: a local rewrite, or an earlier call that fetched the move and stopped. `assert_exit` matches a substring and `assert_guard_stop` matches that leading statement, so every existing guard-stop test keeps its assertion, the repeat-call test included. I checked at origin/main that with `prev == origin` the only reachable guard stop is the "does not descend from `prev`" check, and recorded that in Context.

Criteria:
1. A new local-rewrite test checks the added statement and fails if the message has only the leading statement.
2. The repeat-call case is now its own criterion: assertion unchanged, and it carries the added statement.
3. The squash-merged and empty-`prev` cases keep their message without the added statement.
4. When this call's fetch moved origin, "origin did not move" must not appear.
5. Only the message text changes.
6. Doc wording in `commands/manage.md` and `agents/`.
7. No invariant regressions.

Scope already had the CHANGELOG entry; I sharpened it to name the new stop message. Out of scope now also lists "telling a local rewrite apart from an earlier stopped call's fetched move".

**Diagrams**: none (single component, outside the core control loop).

**Open questions**:
- owner: Should step 4 treat a branch simplify rewrote, with origin unmoved, as no move? This is a separate item and is not in this ticket's scope.

**Overlap**: none found. This ticket has no branch work yet.

**Lint**: `ticket-lint.py` passes with no errors.

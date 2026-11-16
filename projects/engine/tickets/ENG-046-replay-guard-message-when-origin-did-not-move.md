# ENG-046: Make the replay guard's stop message say so when origin did not move

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (Paths: commands/**; manage.md's Batch gate wording changes)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (scripts/checkout.sh guard_replay and its caller decide_reconcile; a few sentences in commands/manage.md and CHANGELOG.md)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "Step 4 re-check after simplify's rebase of a stacked update task stops on the replay guard with a message that blames origin moving though origin did not move", found by review of ENG-036

## Context

Batch gate step 2 (simplify) rebases each upper task branch of a stack onto the lower branch's new tip, which rewrites the upper branch's commits while `origin/<upper>` stays where it was. Step 4's re-check then runs `checkout.sh task` on that branch. In `scripts/checkout.sh`, `decide_reconcile` sees the branch diverged from `origin/<branch>` with local-only commits and calls `guard_replay`. The branch no longer descends from the origin tip the checkout held before the call (`prev`), so `guard_replay` exits 4 with "its local-only commits are not all above the origin tip this checkout last fetched ... not replayed". That wording is written for the squash-merged-lower-branch case, where origin moved in this call's fetch. Here `prev` equals the current `origin/<branch>`: this call's fetch moved nothing, and the reader goes looking for an origin change that never happened. (Traced by reading the code at the base; not reproduced.)

`prev` equal to `origin/<branch>` does not on its own mean a local rewrite. `test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed` in `tests/acceptance/test_checkout.py` reaches the same state another way: origin moved, an earlier `task` call fetched the move and then stopped (dirty tree) before reconciling, and the next call finds `prev` equal to `origin/<branch>` with a local commit on the older tip. Ancestry cannot tell the two apart: in both, the branch does not descend from `prev`, and a rewrite's old commits may still be reachable (reflog), just as an old tip is in the repeat-call case. So the stop gets one message that covers both causes rather than a guess between them.

With `prev` non-empty and equal to `origin/<branch>`, the only stop `guard_replay` can reach is the "branch does not descend from `prev`" check: when the branch does descend from `prev`, it descends from `origin/<branch>` and `decide_reconcile` returns before calling the guard.

## Scope

- `scripts/checkout.sh`: `guard_replay` (with the value `decide_reconcile` passes it, if it needs `origin/<branch>`) tells apart a stop where `prev` is non-empty and equals the current `origin/<branch>` (respec 1). That stop keeps the present leading statement (the local-only commits are not all above the origin tip this checkout last fetched) and adds that this call's fetch did not move `origin/<branch>` and that the branch does not descend from it, naming both possible causes: the branch's history was rewritten locally (for example a rebase onto a new base), or origin moved in an earlier call that fetched the move and stopped before reconciling. It still exits 4 with nothing moved. Every other guard stop (empty `prev`; `prev` differs from `origin/<branch>`) keeps its present message. Update the usage-header comment on `task` and the exit-4 line if they describe the stop's reason.
- `commands/manage.md` Batch gate: steps 1 and 4 describe the guard stop only as the squash-merged lower-branch case ("Otherwise the call exits 4 ..."). Step 4's re-check statement of a non-zero exit as a human-stop, and step 2's rewrite of upper branches, must agree that a stop on a branch simplify rewrote, with origin unmoved, is an expected guard stop and that its message names the local-rewrite cause, so it reads that way under Needs you. Grep `commands/manage.md` and `agents/` for other statements of the guard's reason (for example `agents/tech-lead.md`, `pipelines/`) and fix those the change makes untrue.
- `CHANGELOG.md` `## Unreleased`: add a bullet for the new stop message (merge it into the existing `checkout.sh task` replay bullet if that reads naturally).
- Existing tests: every test of a guard stop in `tests/acceptance/test_checkout.py` keeps its assertion (for example `assert_guard_stop`, the squash-merged-lower test, the empty-`prev` test, and the repeat-call test); the leading statement they match stays in every guard-stop message (respec 1).

**Out of scope:** making step 4's re-check succeed, skip, or replay for a branch simplify rewrote (the exit stays 4 and the task stays `tested`; any change to that is a separate design decision); telling a local rewrite apart from an earlier stopped call's fetched move; the other guard stops' conditions; exit codes; the replay itself.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) An acceptance test in `tests/acceptance/test_checkout.py` rewrites a pushed task branch locally (a rebase that changes its commits, origin untouched) and runs `checkout.sh task`: exit 4, nothing moved (branch, HEAD, tree as before), and stderr keeps the guard's leading statement and adds that origin did not move in this call and that the branch does not descend from it, naming both a local rewrite and an earlier call's fetched move as causes. A test fails if the stop in this case carries only the leading statement.
- [ ] (respec 1) The repeat-call case (`test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed`: origin moved, an earlier stopped call fetched it, the next call stops) still exits 4 with nothing moved and its existing assertion unchanged; its stderr carries the same added statement as the local-rewrite case, since `prev` equals `origin/<branch>` there too.
- [ ] (respec 1) The squash-merged-lower-branch case and the empty-`prev` case still exit 4 with their present message and without the added statement; their tests keep their assertions.
- [ ] The decision uses the real relation between `prev` and `origin/<branch>`: a test where this call's fetch moved origin and the branch also was rewritten locally fails if the "origin did not move" statement appears.
- [ ] Pre-existing tests keep their assertions; no behavior other than the message text changes (exit codes, what moves, which cases replay).
- [ ] No statement in `commands/manage.md` or `agents/` describes the guard stop as only the squash-merged-lower-branch or origin-moved case.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: After simplify rewrites a stacked upper branch, step 4's re-check stops that task on every such run, since the rewritten branch never descends from its unmoved `origin/<branch>`. This ticket only fixes the message. Should step 4 instead treat a simplify-rewritten branch with unmoved origin as no move (a separate ticket)?

## Re-spec 1 - 2026-11-15

- Underspecified: "`prev` equals `origin/<branch>`" was taken to mean a local rewrite, but the existing repeat-call test reaches the same state after an earlier stopped call fetched an origin move; ancestry cannot separate the two, and the ticket named no observable.
- Changed: that stop now keeps the guard's leading statement and adds a neutral clause naming both causes; the repeat-call case is a criterion of its own, and every existing guard-stop test keeps its assertion.
- Branch work: none exists yet for this ticket.

## Rework 1 - 2026-11-15 (review, text)

Findings: commands/manage.md:773 and :844-845 (text) say more than the code does. Details in reports/ENG-046-review-1.md. Tip reviewed: 63f5345a3cf8a5320c63652494308d165ea7ffce.

### Required fixes
- [x] (text) manage.md:773: replace the clause "the stop's message says which relation it found" with: "when this call's fetch did not move `origin/<branch>`, the stop's message says so and names both possible causes: a local rewrite, or an earlier call that fetched an origin move and stopped before reconciling."
- [x] (text) manage.md:844-845: replace the step 2 sentence with: "When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so for an update task step 4's re-check of it stops on the replay guard (exit 4)."

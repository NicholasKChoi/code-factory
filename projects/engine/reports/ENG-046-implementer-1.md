# ENG-046 implementer report 1

Status: needs_review
Branch: eng-046-replay-guard-message-when-origin-did-not-move, tip 63f5345a3cf8a5320c63652494308d165ea7ffce
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-046-replay-guard-message-when-origin-did-not-move

## Files
- scripts/checkout.sh: `decide_reconcile` passes `remote_sha` to `guard_replay`; when `prev` equals it, the "branch does not descend from prev" stop appends the unmoved-origin clause (both causes). Header comment updated.
- commands/manage.md: step 1, step 2 and step 4 now say a branch simplify rewrote with origin unmoved is an expected guard stop whose message names the local rewrite.
- CHANGELOG.md: merged into the existing replay bullet.
- tests/acceptance/test_checkout.py: new tests, plus added assertions (see below).

## Tests
Full test_checkout.py: 154 pass. bot unit: 71 OK (18 skipped). Lint (bash -n, shellcheck, py_compile): clean. No build/codegen set.
New: `test_local_rewrite_with_origin_unmoved_exits_4_naming_both_causes`, `test_local_rewrite_with_origin_moved_by_this_call_omits_the_unmoved_statement`.
Changed existing tests (additions only, no assertion changed or removed): the repeat-call test now calls `assert_unmoved_stop` (existing guard assertion plus the added statement); the squash-merged and empty-prev tests gain `assertNotIn("did not move")`.

## Doc claims
- manage.md: "or a branch rewritten locally (a rebase) while `origin/<branch>` stayed put; the stop's message says which relation it found." True via guard_replay note (`prev == remote_sha`). Mildly loose: the message names both causes rather than choosing; consider rewording.
- manage.md step 4: "an expected guard stop whose message says this call's fetch did not move origin and names a local rewrite as a cause" - checkout.sh `note`.
- manage.md step 2: "That rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so step 4's re-check of it stops on the replay guard (exit 4)." Taken from the ticket's trace; not reproduced end to end.
- No other statement in agents/ or pipelines/ describes the guard's reason (grep).

## Mutation checks
- Flipped `[[ $prev != "$remote_sha" ]]` to `==` (checkout.sh guard_replay): the rewrite-unmoved, repeat-call and moved-by-this-call tests failed on the "did not move" assertions. Undone.
- Made note unconditional (`false ||`): the moved-by-this-call test failed. The squash-merged and empty-prev tests did NOT fail: empty-prev dies before the note, and the squash case stops at the later "not all above" die, which carries no note. Their `assertNotIn` is a regression guard, not mutation-sensitive.
- All breaks reverted (one accidental `git checkout` revert of my uncommitted edit was redone before commit).

## Invariants
Rules agree across agents: manage.md updated; no agents/ text states the reason. Exit codes, moves and replay behavior unchanged.

## Unverified assumptions added
None.

## Out-of-scope findings
The ticket's owner question stands: step 4's re-check stops every simplify-rewritten stacked update task.

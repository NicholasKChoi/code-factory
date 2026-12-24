# ENG-322 implementer report 8 (rework 2)

- Ticket ENG-322, branch `eng-322-next-py-answered-items`, tip `8ac0a2b358d64f903da0f6036dfe4885af6068ef` (unchanged; no commit this pass), base `origin/main`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-322-next-py-answered-items`
- The checkout has no `origin/eng-322-next-py-answered-items` ref, so the own-commit check is skipped. I did not call `checkout.py task`; the branch tip is as in report 6.

## Required fixes done

- [x] `tests/acceptance/test_next_property.py:136`: the claim row "gate status run" now records the gate-status pick break. In the scratch, `scripts/next.py:465` `Rule("gate-status row", lambda s: s.ready, "run",` became `"continue",`. `unittest discover -s tests/acceptance -p test_next_property.py` then failed `test_an_answered_item_forces_a_gate_status_run_that_is_otherwise_unforced` at `test_next_property.py:142` with `{'pick': 'continue', 'forced': 'yes'} != {'pick': 'run', 'forced': 'yes'}`. The break shows the assertion checks the pick, so no code changed.

## Files touched

None. Report only.

## Tests run

`test_next_property.py` under the break above: 4 tests, 1 failure (the expected one), 2 skipped (hypothesis absent locally). No other test was run; no file changed.

## Pre-existing tests edited

None this pass (see report 4).

## Doc claims, Pinned outputs, Bug regression

None this pass. The Bug regression is unchanged from report 4: `test_next.py` `test_answered_items_force_the_pick_and_are_named_on_why` fails at base d7f67fa2 with `('run', 'no') != ('run', 'yes')`.

## Mutation checks

`at 8ac0a2b358d64f903da0f6036dfe4885af6068ef d14674ec302beb9e` (mutation-items.py; `drive-loop.json` skipped: unrecognized kind).

Checks ran in scratch `mutate-322b` (earlier rows in `mutate-322`). Report 4's rows hold for the unchanged files; the rows for this pass's files are as in report 6, except the replaced row. `tree-record.py` on the task checkout before and after: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical. No provisioning was needed (stdlib only); the scratch was created with `checkout.py scratch` at the branch tip and removed after. A = `rule.forced or bool(answered(s))` at `scripts/next.py:496`.

| Item | Break | Alternative | Failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_drive_loop.py:252 | next.py:421-422 delete (`movers` drops `open PRs`) | | test_drive_loop.py:256 |
| claim test_drive_loop.py:252 "open pr" | same break: the open PR no longer gives the lean pass a pick | | test_drive_loop.py:256 |
| claim test_drive_loop.py:252 "runs a pass" | same break: the pass is `not run: next.py pick drained` | | test_drive_loop.py:256 |
| tests/acceptance/test_drive_loop.py:260 | next.py:496 A -> `rule.forced` | | test_drive_loop.py:264 |
| claim test_drive_loop.py:260 "reruns an unchanged pass" | next.py:496 A -> `rule.forced` (pass ends after one run, code 0) | | test_drive_loop.py:264 |
| claim test_drive_loop.py:260 "answered item forces the pick" | next.py:496 A -> `rule.forced` (base) | | test_drive_loop.py:264 |
| tests/acceptance/test_drive_loop.py:264 | next.py:496 A -> `rule.forced` | | test_drive_loop.py:264 |
| tests/acceptance/test_drive_loop.py:265 | drive-loop.py message `skipped` -> `ignored` | | test_drive_loop.py:265 |
| tests/acceptance/test_next.py:196 | A -> `rule.forced` | | test_next.py:217 |
| claim test_next.py:196 "answered items force the pick" | A -> `rule.forced` | | test_next.py:217 |
| claim test_next.py:196 "are named on why" | `notes` never appends answered note | | test_next.py:219 |
| tests/acceptance/test_next.py:211 | A skipped per row (lean low-risk, continue, lean pass) | per-row | test_next.py:217 |
| tests/acceptance/test_next.py:217 | A -> `rule.forced` | | test_next.py:217 |
| tests/acceptance/test_next.py:218 | gate row text `standalone` -> `single` | | test_next.py:218 |
| tests/acceptance/test_next.py:219 | first id only; lexicographic sort; no note | first-id / string sort | test_next.py:219 |
| tests/acceptance/test_next.py:221 | forcing keyed off any board item | any board item instead of `answered` | test_next.py:228 |
| claim test_next.py:221 "open ... items leave forced alone" | `answered()` also counts `open` | | test_next.py:228 |
| claim test_next.py:221 "queued ... leave forced alone" | `answered()` also counts `queued` | | test_next.py:228 |
| claim test_next.py:221 "leave why alone" | note appended when board non-empty, no answered | | test_next.py:230 |
| tests/acceptance/test_next.py:228 | forced by any board item | | test_next.py:228 |
| tests/acceptance/test_next.py:229 | note `answered none` when no answered item | | test_next.py:229 |
| tests/acceptance/test_next.py:230 | note `open items` when no answered item | | test_next.py:230 |
| tests/acceptance/test_next.py:398 | A -> `rule.forced`; lean pass not forced | | test_next.py:398 |
| tests/acceptance/test_next.py:402 | `notes` also appends on lean pass (duplicate ids) | | test_next.py:402 |
| claim test_next.py "several answered items" row | first id only / lexicographic sort | | test_next.py:400 |
| tests/acceptance/test_next.py:610 | A not forced for merge | | test_next.py:610 |
| tests/acceptance/test_next.py:818 | A not forced for merge | | test_next.py:818 |
| tests/acceptance/test_next.py:822 | A not forced for continue / lean pass | | test_next.py:822 |
| tests/acceptance/test_next_chat.py:130 | A not forced for milestone record | | test_next_chat.py:130 |
| tests/acceptance/test_next_property.py:136 | next.py:496 A -> `rule.forced` | | test_next_property.py:142 |
| claim test_next_property.py:136 "answered item forces" | next.py:496 A -> `rule.forced` | | test_next_property.py:142 |
| claim test_next_property.py:136 "gate status run" | next.py:465 gate-status row pick `"run"` -> `"continue"` | | test_next_property.py:142 |
| claim test_next_property.py:136 "otherwise unforced" | next.py:467 gate-status row forced `False` -> `True` | | test_next_property.py:145 |
| tests/acceptance/test_next_property.py:141 | oracle answered (line 99) -> `False` | | test_next_property.py:141 |
| tests/acceptance/test_next_property.py:144 | oracle answered (line 99) -> `True` | | test_next_property.py:144 |
| tests/acceptance/test_next_property.py:145 | next.py:467 gate-status row forced `False` -> `True` | | test_next_property.py:145 |

## Codegen, build, lint

No code changed since report 6; not rerun.

## Invariant check

No production code changed; adjacent invariants stand as in report 4.

## Unverified assumptions added

None.

## Defects fixed / Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 8ac0a2b358d64f903da0f6036dfe4885af6068ef

# ENG-322 implementer report 6 (rework 1)

- Ticket ENG-322, branch `eng-322-next-py-answered-items`, tip `8ac0a2b358d64f903da0f6036dfe4885af6068ef` (one commit on top of c899a64a), base `origin/main`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-322-next-py-answered-items`

## Required fixes done

- [x] `tests/acceptance/drive_loop_stubs.py:176`: the `OPEN_PR` comment and constant now sit above the `# Stands in for run-pass.py ...` comment, which is directly above `DRIVER_STUB`.
- [x] `tests/acceptance/test_next_property.py:145`: added `self.assertEqual(pick({**m, "items": []})["forced"], "no")`.
- [x] Mutation checks below carry claim rows for `test_drive_loop.py:252`, `:260`, and `test_next_property.py:136`.

No production code changed. All other files are as in implementer report 4.

## Files touched this pass

- `tests/acceptance/drive_loop_stubs.py`: comment order only.
- `tests/acceptance/test_next_property.py`: one added assertion (line 145).

## Tests run

- `test_next_property.py`: 4 tests, OK, 2 skipped (hypothesis absent locally).
- `test_next.py`: OK.
- `test_drive_loop.py` as a whole file ran in the background; its final lines were not captured separately. The two tests I changed or claim (`:252`, `:260`) were run under the breaks below and pass unbroken at the base state (the failures above are the breaks' own).
- `py_compile tests/acceptance/*.py`: OK.
- No codegen or build step exists for this repo. Lint is `py_compile` plus the allow-coverage and load-budget tests, which passed in report 4. I did not rerun them: this pass touched only two test files.

## Pre-existing tests edited

None this pass (see report 4).

## Doc claims

None added this pass. The only comment change is a reorder in `drive_loop_stubs.py`: "A checkpoint that gives a lean pass work (an open PR) without forcing the pick, which an answered board item does." sits above `OPEN_PR`, which is true: `OPEN_PR` is `{"openPRs": {"12": {}}}` and `movers` names open PRs while `decide` forces only on `answered(s)`.

## Pinned outputs

None.

## Bug regression

Unchanged from report 4: `test_next.py` `test_answered_items_force_the_pick_and_are_named_on_why` fails at base d7f67fa2 with `('run', 'no') != ('run', 'yes')`.

## Mutation checks

`at 8ac0a2b358d64f903da0f6036dfe4885af6068ef d14674ec302beb9e` (mutation-items.py; `drive-loop.json` skipped: unrecognized kind).

Checks ran in scratch `mutate-322`. Report 4's rows hold for the unchanged files (`test_next.py`, `test_next_chat.py`, `test_drive_loop.py` line numbers are unchanged). I reran the breaks for the rows this pass touched or the review asked for. `tree-record.py` on the task checkout before and after: empty status, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, identical. No provisioning was needed (stdlib only); the scratch was created with `checkout.py scratch` at the branch tip. A = `rule.forced or bool(answered(s))` at `scripts/next.py:496`.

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
| claim test_next_property.py:136 "gate status run" | oracle `answered` forced True (test file line 99 -> `True`): item-free state reads answered | | test_next_property.py:144 |
| claim test_next_property.py:136 "otherwise unforced" | next.py:467 gate-status row forced `False` -> `True` | | test_next_property.py:145 |
| tests/acceptance/test_next_property.py:141 | oracle answered (line 99) -> `False` | | test_next_property.py:141 |
| tests/acceptance/test_next_property.py:144 | oracle answered (line 99) -> `True` | | test_next_property.py:144 |
| tests/acceptance/test_next_property.py:145 | next.py:467 gate-status row forced `False` -> `True` | | test_next_property.py:145 |

`mutation-items.py check <checkout> origin/main <implementer-4> <implementer-6>` at the final tip printed no problems.

## Invariant check

No production code changed; adjacent invariants stand as in report 4.

## Unverified assumptions added

None.

## Defects fixed / Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 8ac0a2b358d64f903da0f6036dfe4885af6068ef

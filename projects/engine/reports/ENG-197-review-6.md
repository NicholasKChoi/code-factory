# ENG-197 review 6

Branch eng-197-migration-number-check, tip efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74, base origin/main. This is the tip I bounced in ENG-197-review-4. The rework was record-only (ENG-197-implementer-5) and made no commit, so this review checks only that each Required fix landed. `git log origin/main..HEAD` in the scratch shows the same single commit efac280, so the branch changes nothing else.

## Blocking findings

None.

## Required-fix check (against mutation-items.sh output on origin/main..HEAD, 23 items)

- tests/acceptance/test_migration_check.py:55: landed. The implementer-5 row's break is at scripts/migration-check.sh:24 and prints one duplicate line per file. Both subTest rows then produce two lines. For row 1 the version is 2, the highest is 2, and there is no gap, so no other violation adds a line. rc stays 1, so :38 passes, and the test fails at :55 with `2 != 1`. The failing line is the item's own.
- tests/acceptance/test_migration_check.py:74: landed. The break raises the loop bound at :26 to max(highest, version) and keeps the mismatch violation. For the `stateVersion: 4` row the output is `missing migration number 004` plus the mismatch line, and the recorded failure is `2 != 1` at :74. That matches the script: line 38 prints the recorded message text. The `stateVersion: 2` row gets no added line, because max(3, 2) is 3.
- tests/acceptance/test_migration_check.py:75: landed. The rejected alternative is written as a working implementation: a version above the highest is reported as missing migrations (loop to max(highest, version)), and the mismatch check is kept only for `version < highest`. For the `stateVersion: 4` row the output is `["missing migration number 004"]`. len is 1, so :74 passes, and the test fails at :75 (`'stateVersion' not found`). The `stateVersion: 2` row still reports the mismatch and passes. The failing line is the item's own.

Each of the other 20 items keeps the record row accepted in review-4, mapped as described there. Neither the test file nor the script changed since then.

## Acceptance criteria

1. Regression: a duplicate number exits 1 and names both files. pass (review-4 evidence; the tip is unchanged).
2. A gap exits 1 and names the missing number. pass (unchanged).
3. A stateVersion mismatch in both directions. pass. The :74 and :75 rows now also show the version-4 row's assertions failing on their own.
4. A consistent mixed tree exits 0; a missing template or stateVersion exits 1. pass (unchanged).
5. Duplicates are judged by number only. pass (unchanged).
6. The repo's own tree exits 0. pass (review-4 run at this tip).
7. CI step, bash -n, shellcheck. pass (review-4 lint run at this tip).
8. The upgrade.md statement. pass (unchanged).
9. No INVARIANTS.md regressions. pass.

## Invariants touched

Unchanged from review-4, and all hold: State upgrades are never skipped, Rules agree across agents, Merging stays gated, Plugin paths stay portable.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- Implementer-5 says the first attempt at the :74 break also failed :82, a side effect of its sed edit. It says the final edit was a Python edit that left the missing-template test alone. The recorded :74 failure is at the item's own line and message, so the row stands. The :82 failure was in another test, so it does not affect the row.
- The non-blocking notes from review-4 still apply: the `000-` file is accepted silently, duplicate lines follow associative-array order, and so on.

## Coverage

- Reviewed: the implementer-5 Mutation checks table against scripts/migration-check.sh and tests/acceptance/test_migration_check.py at efac280, and mutation-items.sh output for origin/main..HEAD.
- I did not rerun lint or the script on the repo tree, because no code changed since review-4 ran both at this tip. I ran no tests or mutations, as the gate rules require.
- UI inspection: not run. The diff has no UI and `commands.preview` is empty.

## Verdict
verdict: APPROVE
tip: efac2806ad8ca7d6ad7ef92b0f3a7b52ca245f74

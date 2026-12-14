# ENG-223 review 6

- Ticket: ENG-223 (board links field), Feature, risk standard. Branch eng-223-board-links-field, tip 941626c0724699cbed8ae21aaf41c9923eb8bf62. Base origin/main 2828c80, which is also the branch's merge-base (not stacked).
- Mode: re-review after my own non-text-only bounce (review 4, bounced tip 104604a). There is no approved tip. Between 104604a and the tip, one commit (941626c) changes one file: bot/tests/test_board.py, 2 lines (the input and expected links of the dedupe test). The production code, migration, templates and the other tests are byte-identical to what review 4 checked in full, so its findings on them stand. I re-checked both Required fixes, the full-range mutation record, lint and unit.
- Scratch: worktrees/review-eng-223-board-links-field (removed after this report).

## Blocking findings

None.

## Required fixes from review 4

1. bot/tests/test_board.py:186 - landed as directed. The input is `c a c b` and the expected value is `c a b` (:187, :192). Probe in my scratch: with bot/board.py:135 replaced by `urls = sorted(set(fields["links"].split()))`, test_board.py fails at :193 with `'https://a.example/1 https://b.example/2 https://c.example/3' != 'https://c.example/3 https://a.example/1 https://b.example/2'`. I reset the file and `git diff --exit-code` was clean. The implementer recorded :193 under that break and :194 under a set-only re-sort break.
2. Mutation record - complete. Running `mutation-items.sh` over the full range (origin/main) prints `at 941626c0724699cbed8ae21aaf41c9923eb8bf62 44521e00afcabbb9`, which matches the hash quoted in ENG-223-implementer-5.md. No acceptance-test report exists for this ticket, so I checked the rows one by one against implementer 3 and 5:
   - Every item the script prints has a row in implementer 3 or 5.
   - The claim rows review 4 named are all present: test_render_links.py:62, :70, :85, :98, :114, and test_board_links_migration.py:57, :66, :73, :80, :93, :96.
   - Each claim row's failing line is an assertion that checks that claim. The :93 "exits zero" row fails at :54, the exit-code assertion in the `migrate()` helper that :94 calls. That assertion checks the exit code, so the claim is covered.
   - Each of the three :313 subTest values has its own break, and only that row fails first.
   - :207 is re-recorded with board.py:244 discarding `check_fields`'s result: :206 stores six tokens and :207 fails.

## Acceptance criteria

1. pass - unchanged since review 4: bot/board.py:133-140, test_board.py:200-216 and :308-321.
2. pass - order now pinned. Dedupe and order are covered by :193 (add) and :194 (set), with the unsorted input (probe above). Empty `links=` deletes the field (:197-198).
3. pass - FIELD_ORDER has links after research. test_board.py:195 pins the full order.
4. pass - test_render_links.py:62-68.
5. pass - test_render_links.py:70-83. The base's mid-text cut fails at :79/:92/:107/:117 (implementer 3, rejected-alternative row).
6. pass - test_render_links.py:98-119.
7. pass - test_render_links.py:85-96.
8. pass - test_board_links_migration.py:57-106 plus the inherited BoardLockCases. migrations/018-board-links.sh does not exist at the base.
9. pass - templates/REPO.md stateVersion 18 = migrations/018-board-links.sh. origin/main's highest migration is still 017. `scripts/migration-check.sh` passes (inside lint). :100 uses assertGreaterEqual.
10. pass - every bot/tests/test_board.py change adds lines or edits the test this ticket added. No pre-existing test assertion changed.
11. pass - see Invariants.

## Invariants touched

- State upgrades are never skipped: holds. The template line, migration 018 and the stateVersion 18 bump ship together. Nothing changed since review 4.
- No owner answer is lost: holds. No answer, sync or promote path passes `links`. The migration writes under `board.locked`. Nothing changed since review 4.

## Contract and scope

Nothing changed since review 4: names match design M5, the spec-checklist items hold, the Out of scope lines are respected, and `LINKS_MAX = 5` is the design's number. Commit 941626c's message carries no ticket id or process history.

## Lint

I ran `commands.lint` in the scratch. It passed: bash -n, py_compile, shellcheck -S warning, test_allow_coverage (19 OK), migration-check. `commands.unit` ran 158 tests, OK, 61 skipped because discord.py is absent (Tooling gaps).

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run. `commands.preview` is empty, and the diff changes a Discord text renderer, not a browser UI.

## Conventions

The changed test keeps its existing shape. The departures check from review 4 (018 against 016, the test layouts against test_board_retro_migration.py and the followup subTest at test_board.py:175-183) still holds, since those files did not change.

## Non-blocking notes

- Implementer 3's rows for test_board.py:195, :196 and :198 were recorded before 941626c changed that test's input (:187, :192). By the literal rule, a row whose test changed later no longer counts. I kept them because:
  - their breaks do not depend on the URL values the commit changed (links moved after priority in FIELD_ORDER, `set_fields` storing fields unordered, an empty links value kept);
  - the assertions they fail (field key order, absence after an empty set) read none of those values.
  I did not re-run them.
- The notes from review 4 still apply to unchanged code:
  - `render()` can exceed TEXT_MAX when the lines it may not cut fill it alone.
  - The body split uses `str.splitlines` (which also splits on separators like `\x0c` and `\x85`).
  - `options(item)` is called twice.
  - The design says exit 2 where the code exits 1.

## Coverage

- Reviewed: the delta 104604a..941626c (bot/tests/test_board.py), the full-range `mutation-items.sh` output against the Mutation checks tables of ENG-223-implementer-3.md and ENG-223-implementer-5.md, lint and unit at the tip, and one probe of the Required fix 1 break.
- I relied on review 4's full review for the unchanged files: bot/board.py, bot/discord_transport.py, migrations/018-board-links.sh, templates/QUESTIONS.md, templates/REPO.md, tests/acceptance/test_render_links.py and tests/acceptance/test_board_links_migration.py. I confirmed with `git diff 104604a..HEAD` that none of them changed.
- I ran no acceptance tests (acceptance-test's job). The LSP tool was not available.
- REPO.md Review checklist: the Every diff, Scripts and Bot sections apply. The delta touches only a unit test, so none of their steps is newly triggered.

## Verdict

verdict: APPROVE
tip: 941626c0724699cbed8ae21aaf41c9923eb8bf62

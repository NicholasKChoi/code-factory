# ENG-227 review 10

Branch `eng-227-footer-waiting`, base `origin/main`, tip `3a6a0654b72e4e2b3cab8a22392fb5f576ad6930`. This pass follows Rework 1 of review 8, which bounced tip `0a73fe1`. Ticket type Feature, risk standard. The three Rework 1 fixes and the test files were checked over the full range. All other code was checked as a delta from `0a73fe1`: the only non-test change since then is `scripts/drive-end.py:200`, and `hooks/register.ts` and `docs/guide.md` are unchanged since review 8.

## Blocking findings

None.

## Rework 1 fixes

1. Mutation record: landed. `mutation-items.sh` over the full range (`origin/main`) prints `at 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930 b37facb56e5fcdce`, and that matches the hash quoted in reports/ENG-227-implementer-9.md. No acceptance-test report of this ticket exists, so I checked the rows one by one. Every item the script prints (390, 400, 402, 403, 407, 408, 410, 414, 417, 420, 426, 428, 433, 435, 442, 444, 450-452, 454, 458, 460, 463, 464, 467, 474, 477, 479, 487-490, 492, 495, 497, 499, 500, 502, 505, 508, 509) has a row or a claim row. Each row's failing line is that item's own assertion. The 509 break (delete `print(USAGE, file=sys.stderr)`) is recorded as failing at 509 while 508 passes. Each of the 15 test names now has a claim row.
2. Table fold: landed. `test_label_for_one_project` (tests/acceptance/test_drive_end.py:467-477) is a `subTest` table with rows `(name, board, log, flags, expected)`. It keeps the three earlier expected lines exactly. Each row runs `rmtree` on `projects/a` before it builds the project, and each row has its own break in the record (474/477 rows).
3. `open_count` reuse: landed. `scripts/drive-end.py:200` now reads `return boardlib.open_count(boardlib.parse(text))`, and `bot/board.py:183` counts `is_open` items, so the behavior is the same. The header sentence at drive-end.py:34 (count of items for which `is_open` holds) is still true.

## Acceptance criteria

1. (respec 1) Empty output with nothing waiting, with and without `--disconnected`: pass (403, 408).
2. stop, cap, and interrupted each print `<slug> drive stopped`: pass (414-417, one row each).
3. Other classes and running logs are not stopped: pass (420-426).
4. Only the newest log decides: pass (428-433).
5. A lock of either owner hides the part, and a failing `lock.sh` call drops only that project: pass (435-442, 444-452).
6. The open count excludes queued and answered items and sums across projects: pass (454-458).
7. Order, joiner, and `disconnected` prefix; no `open` part when nothing is open: pass (460-465, plus row `stopped, no open items` at 468).
8. An unreadable board or log is skipped with stderr and exit 0; missing `projects/` exits 1; board bytes unchanged: pass (479-490, 497-500).
9. (respec 1) Usage errors exit 2 with a usage message; `footer` is no longer unknown: pass (502-509). The pre-existing `UsageAndApiTest` row was edited as the criterion allows, and this pass made no further edit to a pre-existing test.
10. (respec 1)(respec 2) Hook wiring: pass. `hooks/register.ts` is unchanged since review 8's reading, which found the call made only when no lock is held, `--disconnected` passed only when the bot is down, `timeoutMs: 5000`, and every failure falling back to the resting label.
11. `docs/guide.md` paragraph: pass (unchanged since review 8).
12. No INVARIANTS.md regressions: pass.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. There is no `gh` call.
- No owner answer is lost: holds. Boards are only read, through `board.py` `parse` and `open_count`, and test 490 checks the board bytes.
- Rules agree across agents / Plugin paths stay portable: not touched. No prose under `agents/`, `commands/`, `pipelines/`, or `references/` changed.
- State upgrades: not touched.

## spec-checklist and contract

Key surfaces: the QUESTIONS.md format is read only through `board.py`, and `lock.sh status` is used as documented. Nothing out of scope was added, and no constant was invented. Doc claims: this pass changed none, and the drive-end.py header still matches the code.

## Lint

`commands.lint` passes at the tip with shellcheck present: `bash -n`, `py_compile`, shellcheck, `test_allow_coverage` (19 OK), `test_load_budget` (4 OK), and `migration-check.sh` (rc 0).

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## UI inspection

Not run: `commands.preview` is empty, and the change is a terminal footer label, not browser UI.

## Non-blocking notes

- `tests/acceptance/test_drive_end.py:410`: the name says "newest log", but each row has only one log, so a break that reads the oldest log would not fail this test. Test 428 covers that claim. The 410 claim row records only the stop/cap/interrupted claims and the "is a stopped drive" claim.
- Review 8's notes still stand: `lock` (398) nearly duplicates `hold_lock`; 420 relies on the fixture classes; 490 compares only `good`'s board bytes; the `◇` output depends on the locale.

## Coverage

Reviewed:
- the full delta `0a73fe1..3a6a065`;
- `tests/acceptance/test_drive_end.py:370-510`;
- `bot/board.py` `is_open` and `open_count`;
- the `boardlib` uses in `scripts/drive-end.py`;
- `mutation-items.sh` output against the implementer 9 record.

REPO.md review checklist: Every diff, Scripts, and Hook were applied (unchanged hook). The Bot and Engine prompts sections do not apply. Per my role, I ran no acceptance tests and no mutations.

## Verdict
verdict: APPROVE
tip: 3a6a0654b72e4e2b3cab8a22392fb5f576ad6930

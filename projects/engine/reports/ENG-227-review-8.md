# ENG-227 review 8

Branch `eng-227-footer-waiting`, base `origin/main` (ENG-225 merged there), tip `0a73fe1d67f559c2e614cb6a09580b72a6197466`. Full review, first pass (one commit). Ticket type Feature, risk standard.

## Blocking findings

1. `tests/acceptance/test_drive_end.py:410-509` - test - The implementer's mutation record (reports/ENG-227-implementer-7.md, Mutation checks) does not tie its rows to the items' own assertions. The hash matches (`at 0a73fe1d… 04ef142940aeae33` in both the record and `mutation-items.sh`), so the rows were checked one by one:
   - From item 410 on, every "Fails at" line is one past the item's assertion. Some cite lines that are not assertions: 418 (`shutil.rmtree(fac)`), and the blank lines 427, 434, 443, 453, 459, 466, 474, 487, 492, 496, 501. Others cite a different assertion: for example, "drop the stderr print → 452" names the `hung:` assertion, but the break removes the `bad:` message checked at 451.
   - The usage-message assertion at 509 has no break of its own. The usage row's breaks (bogus flag accepted, two positionals, no dir, exit 1) all fail the exit-code assertion at 508 first. No break removes the usage text.
   - Claim rows exist for only 4 of the 15 test names, and not every one cites a failing `file:line`. Examples of claims with no row: "with a usage message" (502), "exits 0" (475), "only" in `test_a_failing_lock_call_leaves_that_project_out_only` (444), and "no error" (488).
   - Why it matters: review cannot confirm that each item can fail on its own check, and 509 has no evidence at all.
   - Direction: re-record the Mutation checks table against the tip, giving each row the item's exact `file:line` from `mutation-items.sh` and the exact failing assertion line. Add a break for 509: delete `print(USAGE, file=sys.stderr)` at `scripts/drive-end.py:238`. Assertion 508 still passes (exit 2, empty stdout) and 509 then fails, since stderr changes from the usage block to empty. Add one claim row per claim in each test name, each with its failing assertion line.
2. `tests/acceptance/test_drive_end.py:467,471,493` - convention - `test_stopped_projects_without_open_items_print_no_open_part`, `test_open_items_alone_print_the_open_part_only`, and `test_a_project_without_a_log_is_not_stopped` all have the same shape: one `self.project(...)` call, then `assertEqual(self.line(*flags), expected)`. They differ only in input and expected line. This file builds such cases as `subTest` tables (`ClassifyTest`, and this diff's own 410 and 502), and common.md Tests requires a table. Direction: fold them into one table test, e.g. `test_label_for_one_project`, with rows `(name, board, log, flags, expected)`. Each row builds its project in a fresh `projects/` dir, as the 410 rows do with `shutil.rmtree`. Keep every row's expected line, and record a break per row.
3. `scripts/drive-end.py:200` - convention - `open_count` recounts with `sum(1 for item in boardlib.parse(text).items if boardlib.is_open(item))`. That copies `bot/board.py:183` `open_count(board)`, which the module already imports as `boardlib`. The ticket routes board reads through `board.py` so the counting rule lives in one place; a later change to `board.open_count` (for example, the cap) would leave the footer counting differently from the board. Direction: `return boardlib.open_count(boardlib.parse(text))`.

## Acceptance criteria

1. (respec 1) Empty output for no projects and for nothing waiting, with and without `--disconnected`: pass (403, 408; a `0 open` or bare-prefix break fails 403).
2. stop, cap, and interrupted each print `<slug> drive stopped`, one row each: pass (414-417).
3. yield, wait, drained, nochange, none, pause-while-running, and running are not stopped: pass (420-426; the `running stop` row rejects a class-only check).
4. Only the newest log decides: pass (428-433, both directions).
5. A live lock of either owner hides the part; a failing `lock.sh` call drops only that project: pass (435-442, 444-452).
6. Open count excludes queued and answered items and sums across projects: pass (454-458; 2+1+0 = 3).
7. Order, joiner, and the `disconnected` prefix; no `open` part when there are no open items: pass (460-465, 467-469).
8. Unreadable board or log leaves the project out with stderr and exit 0; missing `projects/` exits 1; wrong argument count exits 2; board bytes unchanged: pass (475-486, 497-500, 502-509). Only `good`'s board bytes are compared, not `bad-log`'s (note below).
9. (respec 1) Usage errors exit 2 with a usage message; `footer` is no longer unknown; the one pre-existing row is edited as the criterion names: pass (502-509; `UsageAndApiTest` row `["footer", log]` became `["footer"]`, the edit criterion 9 allows; no other pre-existing assertion changed).
10. (respec 1)(respec 2) Hook wiring: pass by reading `hooks/register.ts`. `waiting()` is called only in the `mine.length === 0` branch (130). It passes `--disconnected` exactly when `resting === DISCONNECTED`, uses `timeoutMs: 5000` (78), and returns the trimmed stdout unchanged. On empty output, non-zero exit, a throw, or a timeout it returns `undefined`, so `?? resting` keeps the resting label. A held lock gives the `◆` label and makes no call. A failed `lock.sh status` call (non-zero exit at 115, or a throw) goes to the catch, which sets `resting` with no footer call.
11. `docs/guide.md` paragraph: pass. It states the stopped and open parts, the disconnected prefix, lock precedence, and the fallback; it has no count or measured value. Each sentence matches the code.
12. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Merging stays gated (`scripts/**`): holds. `footer` runs only `lock.sh status`; there is no `gh`.
- No owner answer is lost: holds. `footer` reads boards with `open()` read-only and parses them through `board.py`, and test 486 checks that the bytes are unchanged.
- Rules agree across agents / Plugin paths stay portable: not touched. No prose in `agents/`, `commands/`, `pipelines/`, or `references/` changed, and a grep finds no other statement of the footer label.
- State upgrades: not touched (no template or state format change).

## spec-checklist and contract

- Key surfaces: `lock.sh status <PROJECT_DIR>` is used as documented (lock.sh:33; it realpaths the project). The QUESTIONS.md format is read only through `board.py`.
- Design `design/M5.md` (usage at 59, paragraph at 98, failure rows 221-223) and plan outline F / Design question 9 already state `footer <FACTORY_DIR> [--disconnected]`, the full label, and the failed-lock rule, as the implementer reported.
- Scope: nothing out of scope (no cost part, no migration, no allow rule, no TS harness). No open questions exist, and no constants were invented (the 5000 ms timeout is the ticket's).
- Doc claims checked: the `drive-end.py` header (29-41) matches `drive_stopped`, `open_count`, `footer_parts`, and `footer_main`. The `register.ts` header (4-7) and `locate`/`waiting` comments match the code. All six `docs/guide.md` claims hold.

## Lint

`commands.lint` passes in full at the tip: `bash -n`, `py_compile`, shellcheck (installed here), `test_allow_coverage` (19 OK), `test_load_budget` (4 OK), `migration-check.sh` (rc 0).

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## UI inspection

Not run: `commands.preview` is empty, and the change is a terminal prompt-footer label, not browser UI.

## Non-blocking notes

- `tests/acceptance/test_drive_end.py:398` `lock(project, owner, mode)` nearly duplicates `DriveEndCase.hold_lock` (same `lock.sh acquire` call and ACQUIRED assertion, fixed to `self.s.project` and mode `drive`). Generalizing `hold_lock` with optional project and mode arguments would keep one helper.
- `tests/acceptance/test_drive_end.py:420` relies on the shared fixture lines classifying as their row names (verified by `ClassifyTest`, not asserted here). If a fixture drifted to `none`, the row would still pass while checking a different class.
- `tests/acceptance/test_drive_end.py:486` compares only `good`'s board bytes. `bad-log` also has a board, so comparing it too would cover "the boards' bytes" in full.
- `scripts/drive-end.py:247` prints `◇`. Under a non-UTF-8, non-C locale, `print` would raise `UnicodeEncodeError` (traceback, exit 1). The hook then falls back to the resting label, so the user sees no wrong text; the impact is low.

## Coverage

Reviewed: `scripts/drive-end.py` (whole file), `hooks/register.ts` (whole file), `docs/guide.md` (changed paragraph), and `tests/acceptance/test_drive_end.py` (diff plus fixtures 1-120 and 380-510). Against these: `bot/board.py` `is_open`/`open_count`, the `lock.sh` status header and realpath, design/M5.md, plans/M5.md, and the REPO.md review checklist (Every diff, Scripts, Hook; no Bot or Engine-prompts paths touched).

Not run, per the role: the acceptance tests and any mutation. There is no TypeScript type check for `hooks/register.ts`, so it was judged by reading.

## Required fixes

- [ ] tests/acceptance/test_drive_end.py:410-509 - Re-record the Mutation checks table at the new tip. Each row gives the item's exact `file:line` from `mutation-items.sh` and the exact line of the assertion that failed (the current rows from 410 on are one line late and some cite blank or non-assertion lines). Add a break for the usage-message assertion at 509: delete `print(USAGE, file=sys.stderr)` at `scripts/drive-end.py:238`. Stderr goes from the usage block to empty, so 509 fails while 508 still passes. Add one claim row per claim in each of the 15 test names, each with its failing assertion line.
- [ ] tests/acceptance/test_drive_end.py:467 - Fold `test_stopped_projects_without_open_items_print_no_open_part` (467), `test_open_items_alone_print_the_open_part_only` (471), and `test_a_project_without_a_log_is_not_stopped` (493) into one `subTest` table test with rows `(name, board, log, flags, expected)`. Each row uses a fresh `projects/` dir, as the 410 rows do. Keep each expected line and record a break per row.
- [ ] scripts/drive-end.py:200 - Replace the hand count with `return boardlib.open_count(boardlib.parse(text))`, reusing `bot/board.py:183` `open_count`.

## Verdict
verdict: REQUEST_CHANGES
tip: 0a73fe1d67f559c2e614cb6a09580b72a6197466
text-only: no

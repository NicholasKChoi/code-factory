# ENG-161 review 8

Verdict: REQUEST CHANGES

Branch eng-161-log-names-seconds-exclusive, tip 4cfaf04, base origin/main (7bfd708). This is a full review at the new tip, after Rework 1 of review 6. The production code is unchanged since f57e9dd: `git diff f57e9dd..HEAD` touches only tests/acceptance/test_drive_loop.py. Scratch: worktrees/review-eng-161-log-names-seconds-exclusive, removed after this report.

All three Rework 1 fixes landed and their breaks are recorded. One blocking finding remains. It is a dead assertion in the same test, and review 6 missed it.

## Blocking findings

1. tests/acceptance/test_drive_loop.py:313-315 - test - The `sorted([...])` assertion cannot fail.
   - It runs after line 312, `assertEqual(made, ["drive-20261118-090000_01.md", "drive-20261118-090000_02.md"])`. Once line 312 passes, `made` holds exactly those literals, so line 314 sorts a list of constants. No production change can make it fail.
   - implementer-5 says the unpadded-counter break (`%02d` -> `%d`) covers it. Traced, that is wrong:
     - That break fails line 312 first.
     - Even with line 312 skipped, `_1` and `_2` still sort after `drive-20261118-090000.md` and before `drive-20261118-090001.md`, so line 314 would pass.

   Why it matters: an assertion that cannot fail is always blocking (common.md, Tests). It also suggests the test checks the writer's sort order, but with the assertion in its current place it checks nothing.

   Direction: move lines 313-315 (the `later` variable and the `sorted` assertion) above line 312, so they check the names the loop actually produced before the literal pin. Then record this break:
   - Production change: drive-loop.sh:153 `'%s/reports/drive-%s_%02d.md'` -> `'%s/reports/drive-%s-%02d.md'` (the separator sorts before `.`).
   - Precondition: `drive-20261118-090000.md` exists before run 1 (it is pre-created). Each run's new file is distinct, so the byte-identical check and the header check still pass under this break.
   - Before the break, `made` is `[..._01.md, ..._02.md]` and `sorted(...)` equals the expected order.
   - After the break, `made` is `[drive-20261118-090000-01.md, drive-20261118-090000-02.md]`. Because `-` (0x2D) < `.` (0x2E), `sorted(...)` puts them before `drive-20261118-090000.md`, so the moved assertion fails.

   If you would rather not move the assertion, delete lines 313-315 instead. The `made` literal (line 312) plus the control row "suffix follows its plain name" already cover the criterion.

## Spec gaps

None.

## Rework 1 required fixes

1. Byte-identical check: **landed.** It is the replacement from review 6, verbatim (test_drive_loop.py:305-310). Traced: under the `>>` break (drive-loop.sh:147), run 1 appends to the pre-created `drive-20261118-090000.md`. That file is in `taken`, so line 308 fails (`'other session\n# drive loop: ...' != 'other session\n'`), as recorded in implementer-7. At the base, run 2 appends to run 1's log, which is now in `taken` with its run-1 text, so the check is live there too.
2. `assertEqual(code, 0)` and the header assertion: **landed.**
   - Code check: break `exit "$status"` -> `exit 1` (last line of drive-loop.sh). Line 304 fails with `1 != 0`. This is a valid isolation; it differs from the break suggested in review 6, and the reason is recorded.
   - Header check: break drive-loop.sh:185 printf `# drive loop: ` -> `# loop: `. Line 311 fails. Traced: the header change touches only the new file, which the byte-identical loop has not yet recorded at that point, so line 311 is the first assertion to fail.
3. test_drive_cost.py entries: **landed.** The minute-form-dropped break gives `passes 3`, which kills the counted `20261116-0000`. The loose-width break gives `passes 6`, which kills the ignored `20261116-00000` and also `20261116-0000_01`.
4. Record correction (mtime break fails row 2 only): **landed.**

## Mutation record (implementer-5 and implementer-7 combined)

- test_control rows and the test_drive_cost test: unchanged since their breaks were recorded. Every item has a failing break.
- test_drive_loop frozen-clock test: 4cfaf04 changed only the byte-identical loop. The implementer-5 breaks for line 312 (`%S` dropped, `_` -> `-`, unpadded counter) still reach and fail line 312 under the new loop: each run's new file is distinct, so nothing earlier fails.
- Line 314 has no valid break (finding 1).

## Acceptance criteria

- (respec 1) Frozen clock, a new file each time, existing logs byte-identical, fails at base, fallback terminates: **pass.** The byte-identical clause is now live (Rework fix 1). The base failure is recorded in implementer-5. The `suffix > 99` exit at drive-loop.sh:149-152 guarantees the fallback terminates.
- (respec 1) Fallback names match both readers and sort correctly; both readers find a fallback-named log: **pass.**
  - Both regexes accept `_\d\d` only after the 6-digit time.
  - Control row "suffix follows its plain name" covers the reader side.
  - The drive-cost counted list includes `_01` and `_10`.
  - The writer's suffix form is pinned by line 312.
  - The dead sort assertion (finding 1) is a test defect, not a gap in what the criterion requires.
- A seconds-named log is found by `Last drive:` and counted by drive-cost: **pass.**
- Minute and seconds logs together, newest by name, both orders: **pass** (control rows 1 and 2).
- Minute names still read and non-drive names still ignored: **pass.**
- manage.md Run log names seconds and an exclusive create, with no contradiction elsewhere: **pass.** This is unchanged since review 6, and the production code and docs have not changed.
- No INVARIANTS.md regressions: **pass.**

## Invariants

- Rules agree across agents: **holds.** manage.md Run log and drive-loop.sh state the same name, no-clobber create, and `_NN` fallback. The resume rule is unchanged.
- Merging stays gated: **holds.** There is no gh call in the diff.
- Plugin paths stay portable: **holds.**

## Other checks

- Bug Type: the regression record at base 7bfd708 still applies. The test change only makes the byte-identical check stricter, so the test still fails at the base.
- Pre-existing tests: the diff only adds tests.
- The CHANGELOG entry, the doc claims, and the spec checklist are as in review 6. Nothing in them changed.

## Lint

`commands.lint` ran via run.sh in the scratch and exited 0 with no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: there is no browser UI and `commands.preview` is empty.

## Non-blocking notes

- Mutation procedure: implementer-7 committed the edit in the task checkout before creating `mutate-ENG-161`, instead of copying the uncommitted state into the scratch (common.md, Tests, step 2). That is why the before and after tree-records differ. The commit is the reviewed tip, so there is no harm, but the record does not show the identical before and after state the step asks for.
- Review 6's non-blocking notes still stand:
  - the `2>/dev/null` on the create hides a non-writable `reports/`;
  - long header lines at drive-loop.sh:18 and drive-cost.py:6.

## Coverage

- Reviewed: the full branch diff (scripts/drive-loop.sh, scripts/control.py, scripts/drive-cost.py, commands/manage.md, CHANGELOG.md, and the three test files), with the delta f57e9dd..4cfaf04 checked in detail, plus implementer-5 and implementer-7.
- REVIEW.md: absent.
- REPO.md Review checklist: Every diff and Scripts applied.
- Not run: acceptance tests and mutations (per gate rules). Liveness was judged by tracing.

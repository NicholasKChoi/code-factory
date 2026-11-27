# ENG-161 review 10

Verdict: APPROVE

Branch eng-161-log-names-seconds-exclusive, tip b8df3cf, base origin/main. This is a delta review against 4cfaf04, the tip review 8 bounced with one finding. Scratch: worktrees/review-eng-161-log-names-seconds-exclusive, removed after this review.

## Delta

`git diff 4cfaf04..HEAD` is one commit (b8df3cf) that changes one file, tests/acceptance/test_drive_loop.py. It moves `assertEqual(made, [..._01.md, ..._02.md])` from above the `later` / `sorted([...])` block to below it. No other line in the branch moved, and production code is unchanged.

## Blocking findings

None.

## Review 8 finding 1 (dead `sorted` assertion): fixed

- Fix: the `sorted` assertion (test_drive_loop.py:312-314) now runs before the literal pin (line 315). This is the move option of the Rework 2 required fix, applied as written.
- Liveness, traced for the recorded break (drive-loop.sh:153, `drive-%s_%02d.md` -> `drive-%s-%02d.md`):
  - Each run still creates a distinct new file, so the code, byte-identical, and header assertions inside the loop still pass.
  - `made` becomes `[drive-20261118-090000-01.md, drive-20261118-090000-02.md]`.
  - `-` (0x2D) sorts before `.` (0x2E), so `sorted` returns `[0859.md, 090000-01.md, 090000-02.md, 090000.md, 090001.md]`.
  - The expected list has `drive-20261118-090000.md` at index 1, so the assertion fails there.
- The implementer-9 record shows the same failure at index 1. It also shows the scratch was reset and the task checkout's tree-record was identical before and after.
- A reversed counter order (`_02` before `_01`) would also fail the assertion, because the expected list keeps `made` in creation order.

## Acceptance criteria

Every verdict is unchanged from review 8. The delta reorders assertions in one test and changes no production code.

- (respec 1) Frozen clock: a new file each time, existing logs byte-identical, fails at base, fallback terminates: **pass.** The reorder does not touch the base-failing assertions.
- (respec 1) Fallback names match both readers and sort correctly: **pass.** The writer's sort order is now actually asserted.
- `Last drive:` finds a seconds-named log, and drive-cost counts it: **pass.**
- Minute and seconds logs together resolve newest by name, in both orders: **pass.**
- Minute names are still read, and non-drive names are still ignored: **pass.**
- manage.md Run log: **pass.**
- No INVARIANTS.md regressions: **pass.**

## Invariants

All three hold, as in review 8. Production code and docs did not change in the delta.

## Test files across the branch

Since 4cfaf04, the only test change on the branch is this one-line move. No test was deleted or weakened.

## Lint

`commands.lint` ran through run.sh in the scratch and exited 0 with no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: there is no browser UI and `commands.preview` is empty.

## Non-blocking notes

- The implementer did not rerun the full `commands.lint`, only `py_compile`. This review ran it, and it was clean.
- Review 6's non-blocking notes still stand:
  - the `2>/dev/null` on the create hides a non-writable `reports/`;
  - drive-loop.sh:18 and drive-cost.py:6 have long header lines.

## Coverage

- Reviewed:
  - the delta 4cfaf04..b8df3cf;
  - the test around it (test_drive_loop.py:285-315);
  - the writer at drive-loop.sh:140-154;
  - ticket Rework 2;
  - implementer-9.
- Not rerun: the rest of the branch, which review 8 covered and which the delta does not touch.
- Not run: acceptance tests and mutations (per gate rules).

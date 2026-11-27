# ENG-161 review 6

Verdict: REQUEST CHANGES

Branch eng-161-log-names-seconds-exclusive, tip f57e9dd, base origin/main (7bfd708). Full review (first review of this ticket). Scratch: worktrees/review-eng-161-log-names-seconds-exclusive (removed after this report).

The production change is correct: the log names, the no-clobber create, the counter fallback, the two reader patterns, the manage.md Run log paragraph, and the CHANGELOG entry all match the ticket. The blocking findings are about tests: one assertion cannot fail, and some added items have no failing break in the record.

## Blocking findings

1. tests/acceptance/test_drive_loop.py:306-310 - test - The "existing logs stay byte-identical" check can never fail for the bug it guards. Line 306 sets `taken[made[-1]] = None` and line 308 skips `name != made[-1]`, so the check always skips the file the loop just wrote to. The only realistic way to break this is the loop writing into a log that already existed. In that case the file it writes is the one it prints, so it is exactly the skipped one.
   - At the base, run 2 appends to run 1's log. That log is `made[-1]`, so it is skipped.
   - Under the `>>` break (drive-loop.sh:147 `: > "$log"` -> `: >> "$log"`), run 1 appends to the pre-created `drive-20261118-090000.md`. That file is now `made[-1]`, so it is skipped too. The test then fails on line 313 (`lines[0]` is `other session`), not on this check.
   - So the record's line "set -C -> >> append: fails on 'existing log byte-identical'" is wrong when traced. The criterion's byte-identical clause has no live assertion.

   Why it matters: criterion (respec 1) requires that the existing logs stay byte-identical, and the assertion that claims to check it cannot fail.

   Direction: check every file that existed before the run, including the one the loop chose, before recording the new file. Replace lines 305-312 with:
   ```
               made.append(os.path.basename(out[-1]))
               for name, text in taken.items():
                   with open(os.path.join(reports, name)) as f:
                       self.assertEqual(f.read(), text, name)
               with open(out[-1]) as f:
                   taken[made[-1]] = f.read()
   ```
   - Production change it must fail on: drive-loop.sh:147 `( set -C; : > "$log" )` -> `( set -C; : >> "$log" )`.
   - Precondition: `drive-20261118-090000.md` exists with `other session\n` before run 1.
   - Under that break, its content goes from `other session\n` to `other session\n# drive loop: ...`.
   - At the base, run 1's log goes from its run-1 content to that content plus run 2's lines.

   Re-run the `>>` break and record which assertion fails.

2. tests/acceptance/test_drive_loop.py:304 and :313 - test - Two more assertions the diff adds have no break in the record that fails them: `assertEqual(code, 0)` (line 304) and `lines[0].startswith("# drive loop: ")` (line 313). The only break the record attributes near line 313 really failed there, but it was recorded against a different assertion (finding 1). Once finding 1 is fixed, that break fails the byte-identical check first, so line 313 may have no break left at all.

   Direction: for each of the two assertions, either record a failing break or delete the assertion.
   - For line 304, one break is to replace the `until` body at drive-loop.sh:148-153 with `exit 1`. Run 1 then exits 1 because the plain name is taken, so `code` goes from 0 to 1.
   - Delete line 313 if no break fails it alone after the fix.

3. tests/acceptance/test_drive_cost.py:406-407 - test - Two list entries have no failing break in the record: the counted `"20261116-0000"` and the ignored `"20261116-00000"`.
   - Every recorded LOG_NAME break leaves the minute form counted.
   - None accepts a 5-digit time.

   Both entries can fail, so they are live; they are only missing a record.

   Direction: record each break in the `mutate-ENG-161` scratch, or delete the entry. The minute form is already covered by the existing tests (line 133 and the older fixtures).
   - Minute form dropped: drive-cost.py:71 `-\d{4}(?:\d\d(?:_\d\d)?)?` -> `-\d{6}(?:_\d\d)?`. The output goes from `passes 4,` to `passes 3,`.
   - Loose time width: drive-cost.py:71 -> `-\d{4,6}(?:_\d\d)?`. The output goes from `passes 4,` to `passes 5,`.

## Spec gaps

None.

## Acceptance criteria

- (respec 1) Frozen clock, new file each time, existing logs byte-identical, fails at base, fallback terminates: **fail (test)**.
  - The code is right: drive-loop.sh:144-153 uses a `set -C` create with a `_NN` counter and exits 1 past `_99`, so the fallback ends under a frozen clock.
  - The base failure is recorded: the name list shows the minute name twice.
  - The byte-identical clause has no live assertion (finding 1).
- (respec 1) Fallback names match both readers and sort correctly; a test has both readers find a fallback-named log: **pass**.
  - Both regexes accept `_\d\d` only after the 6-digit time.
  - Sort order: `.` (0x2E) < `_` (0x5F), and digits are 0x30-0x39.
  - control row "suffix follows its plain name" fails when the suffix is rejected.
  - The drive-cost counted list includes `_01` and `_10`.
  - The drive-loop test's `sorted` assertion pins the writer's padding.
- A seconds-named drive log is found by `Last drive:` and counted by drive-cost: **pass** (control rows 1-2; drive-cost "seconds rejected" break, 1 vs 4).
- Minute and seconds logs together, newest by name, both creation orders: **pass** (control rows 1 and 2; the mtime alternative fails row 2).
- Minute names still read in both scripts, non-drive names still ignored: **pass**.
  - The existing drive-cost ignored-name test is at test_drive_cost.py:133.
  - The existing control minute-name test, `test_last_drive_uses_the_newest_log_by_name`, still passes per the implementer's run.
  - control.py `DRIVE_LOG` stays anchored `^...$`.
- manage.md Run log names seconds and an exclusive create; nothing elsewhere contradicts it: **pass**.
  - I grepped agents/, commands/, pipelines/, references/, docs/, README.md and scripts/ for the name format.
  - The remaining mentions are `drive-<time>.md` (guide.md:458, manage.md:1213) and `run-*.md` globs, all still true.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants

- Rules agree across agents: **holds**. The manage.md Run log and drive-loop.sh state the same seconds name, no-clobber create, `_NN` fallback and sort rule. The resume rule (`ls -t ... | head -1`) is unchanged.
  - merge.sh:68 and stale-body.sh:83 read in Python `sorted` (code-point) order, so the plain/suffix/next-second order holds.
  - checks-evidence.sh:40 uses a bash glob but only greps every log, so order does not matter.
- Merging stays gated: **holds**. There is no gh pr call in the diff.
- Plugin paths stay portable: **holds**. The manage.md change adds no path.

## Other checks

- Bug Type: the regression record names the base SHA and the test, and the failure is on the name list. The base names by minute and the second run reuses that file, which is the bug. One mutation reproduces the base behavior (`>>`). The fix lands at the cause (drive-loop.sh log creation), as the ticket's Context names.
- Pre-existing tests: the diff only adds tests; no pre-existing assertion was edited.
- Mutation record timing: the record ran at fa4aad5. f57e9dd only deletes two control rows. Each remaining row writes its own files and then runs `rmtree`, so the deletion leaves the remaining rows and their breaks unchanged.
- Spec checklist: Contracts (no Key surface changed), Scope (out-of-scope items untouched: no renaming of old logs, the in-log `HH:MM` prefixes are unchanged), and Naming all pass. Engine invariants are covered under Invariants above; no migration is needed because no REPO.md field or state format changed. The log name is not a state-file format a migration covers, and old names still read.
- Open questions: none in the ticket or PROJECT.md. No invented constant: the 99-suffix cap is the implementer's choice of suffix form, which the ticket leaves to them.
- LESSONS:
  - CHANGELOG: I reread the whole entry against the diff, and it is accurate.
  - Fail-closed destructive steps: there is no destructive step.
  - git-version: the tests do not depend on git behavior.
  - TMPDIR: not used.
- Doc claims:
  - drive-loop.sh:141-143 comment: true (byte order).
  - Header line 18: true.
  - drive-cost.py:6 Window: true.
  - manage.md "sorts after the plain name and before the next second's": true.
  - CHANGELOG "`_01` to `_99` ... exits 1 past `_99`": true (drive-loop.sh:149-152).

## Lint

`commands.lint` ran through run.sh in the scratch (bash -n, py_compile, and shellcheck -S warning, which is installed locally) and exited 0 with no output. No findings.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Conventions

- test_control rows follow the existing subTest table style (compared against test_control.py:548-560 `test_last_drive_finished_outcome_and_cost`). `write_log` and `p.log` are reused, not rewritten.
- The drive-loop test reuses `Scratch`, `self.drive`, and the `bin/` stub-on-PATH pattern used by the other shims in the file.

## UI inspection

Not run: there is no browser UI and `commands.preview` is empty.

## Non-blocking notes

- scripts/drive-loop.sh:147 - The create's `2>/dev/null` treats every failure as "name taken". When `reports/` is not writable, the loop tries 100 names and then prints `no free log name for <stamp>`, which hides the real cause; it still exits 1. Consider stopping on the first failure when `[[ ! -e $log ]]`.
- scripts/drive-loop.sh:18 (about 150 chars) and scripts/drive-cost.py:6 (about 140 chars) are much longer than the roughly 100-column wrap of the surrounding header lines. Rewrap them.
- The implementer report says "control.py newest by mtime ... fails rows 'minute then seconds' and 'seconds then minute'". In row 1 the seconds-form log is written last, so it is also newest by mtime, and that row should pass under the mtime break. Only row 2 catches the mtime alternative. Row 1 still has failing breaks (seconds rejected, reversed order), so this is a record inaccuracy, not a dead row.

## Coverage

- Reviewed: scripts/drive-loop.sh, scripts/control.py, scripts/drive-cost.py, commands/manage.md (Run log), CHANGELOG.md, and the three test files. I also read the name-order readers: merge.sh, stale-body.sh, and checks-evidence.sh.
- REVIEW.md: absent.
- REPO.md Review checklist: Every diff and Scripts applied; Engine prompts applied to the manage.md paragraph.
- Not run: no acceptance tests and no mutations (per gate rules). Test liveness was judged by tracing.

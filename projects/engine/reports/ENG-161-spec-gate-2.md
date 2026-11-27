# ENG-161 spec-gate 2

Verdict: NEEDS_SPEC

ticket-lint printed no errors or warnings.

## Gaps

1. Criteria / Scope (drive-loop.sh fallback name) - Scope leaves the fallback to the implementer ("retry on the next second, a suffix"), but the readers' patterns in control.py and drive-cost.py are specified as accepting only the two forms (minute and seconds). A suffixed name such as `drive-20261118-100005-1.md` matches neither pattern, so that log is invisible to `Last drive:` and the cost window, which is the bug the ticket is fixing, moved elsewhere. An implementer must guess. Fix: require that every name the loop and the Run log can produce, fallback included, matches the reader patterns and sorts after the log it collided with by name. Add a criterion that checks the fallback log is found by both readers, or restrict the fallback to "next second" so no third form exists. - mechanical (adds a criterion for a case Scope already states; the fix is the rule, not wording).

2. Criterion 1 (testability) - "pre-creates the log the loop would pick" cannot be done at second resolution without controlling `date`. The test in `tests/acceptance/test_drive_loop.py` has no clock stub (the only log assertion today is line ~745, a `startswith("drive-")` listing). Two real starts landing in one second would be flaky. Fix: say the test fixes the clock (for example a `date` shim on PATH printing a fixed value) and pre-creates that name, or that it makes the existing name unavailable by another means. Also note the fallback "retry on the next second" under a fixed clock would loop forever, so the fallback needs to terminate when the clock is frozen (a suffix or a counter). That bears on gap 1. - mechanical.

3. Scope, `commands/manage.md` Run log - the paragraph says to resume the newest run log by mtime (`ls -t`), so the name-order claim in Context matters only for readers that glob `run-*.md` in name order (merge.sh, stale-body.sh, checks-evidence.sh, manage.md 1585). The ticket's "name order stays chronological" holds for the two forms (`.md` sorts before a digit: `...-1000.md` < `...-100005.md` < `...-1001.md`), but not for a suffixed fallback form. This is covered by the fix to gap 1; the criterion should require chronological name order for any fallback form as well.

## Checked and fine

- Files exist: `scripts/drive-loop.sh` line 141 (`log=...%H%M`), `scripts/control.py` `DRIVE_LOG` (line 52) and `last_drive_lines` (line 245), `scripts/drive-cost.py` `LOG_NAME` (line 71) and its header (line 6), `commands/manage.md` line 395 Run log, `docs/guide.md` line 458 (`drive-<time>.md`, still true).
- Other statements of the log name format: a search of `agents/ commands/ pipelines/ docs/ README.md` found only `manage.md:395`, `manage.md:1210` (`drive-<time>`, still true), `drive-loop.sh:17` (`drive-<time>`, still true), and `drive-cost.py:6` (in Scope). None is missing.
- Tests that pin names: `test_control.py` (line 541 newest-by-name vs mtime), `test_drive_cost.py` (line 133 ignored-name list), `test_drive_loop.py` (line 745); `test_merge.py`, `test_stale_body.py`, `test_checks_evidence.py` and `test_next.py` use run or drive names as fixtures only and are unaffected, as the ticket says. All are covered by Scope's rule.
- Risk standard, no strongModelTriggers visible; size small; no open questions; On merge `none`; no schema input; no external service; no exception clauses added.

## Notes

- The seconds-form criterion "a test fails when either pattern still requires a four-digit time" is fine as a behavior test.
- `drive-loop.sh` creates the log lazily by the first `>>` (line 173 region); the exclusive create must happen at the `log=` assignment point or just before the first write, so the "never writes into a log it did not create" rule covers the header write.

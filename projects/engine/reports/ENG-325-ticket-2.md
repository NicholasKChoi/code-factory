# ENG-325 ticket report 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md

## Summary

ENG-325, "Parse the date -d reset-time forms drive-loop.py waits an hour for", Bug, component scripts, Milestone none, Risk standard, about 80 LOC in `scripts/drive-loop.py` (`parse_reset`, `_RESET_FORMS`, a new zone table) plus rows in `tests/acceptance/test_drive_loop_port.py` `reset_rows` / `LimitResetTest`. Depends on: none. The criteria cover parity with the archived shell loop for each form class, the zone offset applied, the exact zone set (a table test), the excluded-zone boundary (`CET`), rollover of past results, out-of-range fallback, no change to forms already read, the `MONTHS` comment, and lint.

## What changed

- Zone set decision: I picked a fixed small set: `UTC`, `GMT`, `EST`, `EDT`, `CST`, `CDT`, `MST`, `MDT`, `PST`, `PDT`, each a fixed offset, matched case-insensitively. Every other word in the zone position is unparseable. I chose it over "everything `date -d` reads" because that set depends on the gnulib version (military letters, `UT`, `Z`, dozens of non-US abbreviations), so it cannot be stated testably. Effect on parity: Context now says parity holds for the ten names and every non-zone form. For other zone words `date -d` reads (`CET`, `Z`, `HST`, ...) the Python loop deliberately keeps the hour fallback where the shell loop waited for the reset. This is acceptable because the CLI prints its zone in parentheses, which `limit_reset` already strips.
- New Scope 2 (the set, in one module table), Scope 7 (a divergence marker on `reset_rows`; for the `CET` row the test asserts the Python loop waits the fallback and the shell's wait is not the fallback, instead of parity; a table test over the zone set), and two new `(respec 1)` criteria.
- I checked the probes with GNU `date -d` here (TZ=UTC). `3pm PST`, `3pm EDT`, `Dec 21 3pm PST`, `3pm pst`, `3pm CET`, `3pm Z`, `3pm UT`, `Mon 3pm`, `tomorrow 3pm`, `12/21 3pm`, `2026-12-21`, and `1500` parse. `3pm XYZ`, `3pm DST`, `2575`, `13/21 3pm`, and `12/32` do not.
- Depends on: the old note backticked repo doc and directory paths, so they read as Scope paths. The note is reworded with no backticked paths, and Depends on is now none. None of ENG-310, 317, 320, or 324 touches the drive loop. `ticket-deps.py` run on the rewritten ticket added nothing. Open ENG-322 edits `tests/acceptance/test_drive_loop.py` and the drive-loop model, not the port test, so there is no file overlap.

## Lint

ticket-lint: 0 errors, 1 warning (review-only, the `MONTHS` comment criterion). The warning stands: that criterion is about a code comment, which is prose no test can run, and spec-gate 1 judged it acceptable.

## Diagrams

None required (single component, not a core control loop).

## Open questions

none

## Overlap

None with open tickets.

## Proposed docs item

- Title: Document the usage-limit reset forms the drive loop waits for
- Code: `scripts/drive-loop.py:parse_reset`, `scripts/drive-loop.py:limit_reset`
- Claim to add: when a pass hits the plan usage limit, the drive loop waits until the reset time the message gives. It reads month-day, clock-time, weekday, relative-word, numeric-date, and `HHMM` forms, plus the fixed set of zone names. Any other text waits an hour, and a time already past rolls forward a day.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-325-drive-loop-parse-reset-date-d-forms.md
risk: standard
questions: 0

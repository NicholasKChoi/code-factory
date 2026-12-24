# ENG-325: Parse the date -d reset-time forms drive-loop.py waits an hour for

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include `scripts/**`; the change runs no `gh pr` step)
- **Unverified assumptions**: the archived shell loop read the reset text with GNU `date -d` on the test host's coreutils, and that `date -d` reads each of the ten zone names in Scope 1 as the fixed offset Scope gives (no daylight-saving shift by date) and also reads `CET` (checked here with coreutils on 2026-12-23: `3pm CET` parses, `3pm XYZ` and `3pm DST` do not); the weekday and relative-word semantics are whatever that `date -d` returns, pinned only by the parity test against it, not by a hand list
- **LOC estimate**: 80 (`scripts/drive-loop.py`: `parse_reset`, its form table, and the zone table; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG item "(standalone bug) scripts/drive-loop.py `parse_reset` reads a usage-limit reset time without GNU `date -d`" [follow-up ENG-309]

## Context

When a pass hits the plan usage limit, `scripts/drive-loop.py` `limit_reset` takes the text after `resets ` and hands it to `parse_reset`; a form it cannot read becomes "an hour from now". The port from the shell loop replaced `date -d` with a regex table (`_RESET_FORMS`) that reads only month-day and clock-time forms, so a weekday, a relative word, a zone name, a numeric date, or a bare `HHMM` now waits the hour fallback where the shell loop waited for the real reset. The port's parity test (`LimitResetTest` in `tests/acceptance/test_drive_loop_port.py`) only lists forms the CLI prints, so it never exercised the dropped ones, and the code's own comment above `MONTHS` records the gap as accepted.

This ticket restores parity for every form class in Scope 1, with one deliberate limit (respec 1): zone names are a fixed set of ten, not everything `date -d` reads. `date -d` also reads `Z`, `UT`, single military letters, and many non-US abbreviations (`CET`, `HST`, `AKST`, ...); for those the Python loop keeps the hour fallback where the shell loop waited for the reset. The CLI prints its zone in parentheses (`3pm (America/Los_Angeles)`), which `limit_reset` already strips, so a bare zone word is rare and a capped fallback is an accepted cost; parity holds for the ten names and every non-zone form.

Docs: none, `Document the usage-limit reset forms the drive loop waits for`

## Scope

1. In `scripts/drive-loop.py`, extend `parse_reset` (and the form table it reads) so these forms resolve to the same instant GNU `date -d` gave for them in the shell loop, in local time unless the text names a zone: a weekday name (full or 3-letter) with a clock time (`Mon 3pm`); a relative word (`today`, `tomorrow`, `yesterday`) with a clock time; a clock time or month-day time followed by a zone name (`3pm UTC`, `Dec 21 3pm PST`), the zone applied to that time; a numeric date, month/day and year-month-day (`12/21 3pm`, `2026-12-21 3pm`), with or without a time; and a bare four-digit `HHMM` (`1500`).
2. Zone names (respec 1): the set read is exactly these ten, matched case-insensitively as a whole word, each a fixed offset from UTC regardless of date: `UTC` and `GMT` (+0), `EST` (-5), `EDT` (-4), `CST` (-6), `CDT` (-5), `MST` (-7), `MDT` (-6), `PST` (-8), `PDT` (-7). Every other word in the zone position is unparseable, including words `date -d` reads (`CET`, `Z`, `UT`, a military letter, `HST`, `AKST`), so the text returns None and `limit_reset` waits the hour fallback. Hold the set in one table in the module so a test can load it.
3. Forms already read keep their results: `3pm`, `3:30pm`, `Dec 21 3pm`, a month-day with a comma, and the text before a parenthesized zone (which `limit_reset` already strips). Anything still unreadable returns None and `limit_reset` keeps the hour fallback, including a form with an out-of-range part (hour 25, month 13, day 32, an `HHMM` whose minutes exceed 59).
4. `limit_reset` is unchanged: a result at or before now still rolls forward one day.
5. The comment above `MONTHS` says the weekday, relative-word, zone-name, and numeric-date forms fall back to an hour; it becomes untrue and is rewritten to the forms now read, naming that only the fixed zone set is read and other zone words fall back. The search for docs the change makes untrue (`usage limit`, `date -d`, `resets`, over the repo's docs directory, its README, the agents, commands, references, and pipelines directories, and the code repo's script headers) found no other statement of these forms; the guide mentions the usage-limit pause only in passing and is not edited.
6. Tests in `tests/acceptance/test_drive_loop_port.py`: add rows to `reset_rows` (its `LimitResetTest.test_reset_text_waits` already compares the Python loop's wait with the archived shell loop's for each row); every added parity row's expected wait is whatever the shell loop gives, so the rows set `parsed` true and do not hard-code a time. Existing rows keep their assertions; the rows that list the comma forms as `False` are not changed by this ticket unless the new table makes them parse (then the row is updated to match the shell's result for it). Rows are chosen so the resolved time differs from the hour fallback by more than the existing test's tolerance whatever the time of day the suite runs.
7. (respec 1) The excluded-zone boundary row (a clock time followed by `CET`) is a deliberate divergence from the shell loop, so `reset_rows` gains a way to mark a row as diverging (for example a fourth field), and for such a row the test asserts the Python loop waits the hour fallback and the shell loop's wait is not the hour fallback (which proves the word is one `date -d` reads, so the row is a real boundary), instead of asserting the two waits match. Rows that do not diverge keep the parity assertion. A table test loads the module's zone table and asserts it holds exactly the ten names of Scope 2 with their offsets.

**Out of scope:** the usage probe and `reset_wait` cap logic; the `LIMIT_RESET` regex in the pass runner (it only finds the text); zone names outside Scope 2's set, locales, and offset forms (`+0200`) that `date -d` also reads; parenthesized-zone handling.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For each form class in Scope 1 (weekday, relative word, zone name on a clock time, zone name on a month-day time, month/day, year-month-day, bare `HHMM`), the Python loop's usage-limit wait for a `resets <form>` stream equals, within the test's elapsed-time tolerance, the archived shell loop's wait for the same text, and differs from the hour fallback. At the base each of these waits the hour fallback, so the parity test fails there.
- [ ] A zone name changes the result: the same clock time with `UTC` and with a zone whose offset from UTC differs gives waits that differ by that offset (mod a day), a test fails if the zone word is ignored.
- [ ] (respec 1) The zone set is exactly Scope 2's ten names with their fixed offsets: a test that loads the module's zone table fails if a name is added, dropped, or given another offset, and a lowercase zone word (`3pm pst`) resolves the same as its uppercase form.
- [ ] (respec 1) A zone word outside the set that `date -d` reads (`CET`) waits the hour fallback in the Python loop while the archived shell loop's wait for the same text is not the hour fallback; the test fails if the Python loop parses the word (or ignores it and reads the bare clock time).
- [ ] A reset time already past today with a weekday or relative word still rolls forward (the wait is positive and at most the configured cap), and an out-of-range part (hour 25, month 13, day 32, `HHMM` of `2575`) and a word `date -d` does not read in the zone position wait the hour fallback.
- [ ] The forms parsed before this change give the same waits as before; the existing `reset_rows` assertions pass unchanged.
- [ ] The comment above `MONTHS` no longer says the weekday, relative-word, zone-name, or numeric-date forms fall back to an hour, and states that zone words outside the fixed set do (review checks the comment against the code).
- [ ] `commands.lint` passes, and `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-23

- Underspecified: the zone-name set was open ("the ones `date -d` reads"), so an implementer had to guess whether `CET` or `Z` parse; Depends on listed ENG-310, 317, 320 and 324 only because Scope backticked repo doc paths in a "searched, not edited" note.
- Changed: Scope 2 fixes the set at ten names with fixed offsets, every other word unparseable; Scope 7 and two new criteria add a zone-table test and a `CET` boundary row that asserts the deliberate divergence from the shell loop; Context states the narrowed parity claim; the search note names no backticked paths and Depends on is none.
- Branch work: none (no branch yet).

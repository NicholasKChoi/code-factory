# ENG-325 implementer report

- Ticket: ENG-325
- Branch: `eng-325-parse-reset-date-d-forms` (not pushed, no PR)
- Tip: `de08ebf03e7688cb1b20a7d9ec977470d9db4790` on base `d85820c`
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-325-parse-reset-date-d-forms`

## Files touched

- `scripts/drive-loop.py`: `parse_reset` and its form table read the new forms; new `WEEKDAYS`, `RELATIVE_DAYS`, `ZONE_HOURS`; `pause` no longer passes a negative wait to `time.sleep`; comment above `MONTHS` rewritten.
- `tests/acceptance/test_drive_loop_port.py`: 40 new `reset_rows` rows, a divergence marker, 4 new tests.

## Judgement calls for review

1. **`pause` clamp (not named by the ticket).** `limit_reset` rolls a past reset forward one day only. A reset still past after that gave a negative wait, and `time.sleep` raises `ValueError` on it (checked directly). The new forms make this reachable (`yesterday 3pm` after 3pm, a past `12/21`), where the base waited an hour. `pause` now sleeps `max(seconds, 0)`. `limit_reset` and the `reset_wait` cap are unchanged. The loop then redoes the pass at once, at most 3 times, before counting it failed. For such an input the wait is 0, not positive; the acceptance criterion's "positive" holds for a weekday or `today` time already past today.
2. **The zone assumption in the ticket is false on some hosts.** `date -d` reads a zone word that matches the host's own abbreviation as local time. Under `TZ=Asia/Shanghai`, `3pm CST` is UTC+8; the port gives -6, as Scope 2 says. Under `TZ=America/New_York` on 2026-12-31, `date -d "3pm EDT"` is rejected; the port parses it. `Asia/Manila` reads `PST` as UTC+8. The code follows Scope 2 (fixed offsets on every date).
3. **Forms read beyond the literal Scope 1 list**, each compared equal to `date -d`: either order for weekday and relative words (bare digits before a weekday stay unread, since `date -d` takes `15 Mon` as the 15th Monday); a zone after weekday, relative and numeric-date forms; `HHMM` after a weekday, beside a relative word or year-month-day, and before a month/day.
4. **Still unread although `date -d` reads them:** `Tues` and other non-3-letter abbreviations, a zone with no clock time (`Dec 21 UTC`), a zone with no space (`15:00UTC`), a trailing comma after a reversed weekday (`3pm Mon,`), `12/21 1500` (which `date -d` takes as the year 1500).

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_drive_loop_port.py`: 28 tests, OK, at the final tip.
- `python3 -m unittest discover -s bot/tests` (`commands.unit`): 163 tests, OK, 67 skipped (discord.py is not installed, per `## Tooling gaps`). Run at `382f70b`; the later amend changed only a comment in `scripts/drive-loop.py`.
- Invariants encoded: each parsed form's wait equals the archived shell loop's and is not the hour fallback; unreadable and out-of-range text waits the hour; words outside the zone set diverge on purpose; the zone table is exactly ten fixed offsets; text with no zone is local time; a recorded wait is never negative.
- Acceptance spec edited: `tests/acceptance/test_drive_loop_port.py`, run with the single-file command above (no `acceptanceSetup` is set).
- The full acceptance suite was not run (acceptance-test's job).
- The runs were made between about 04:36 and 04:56 UTC on 2026-12-31. Behaviour at other times of day is reasoned from the row construction, not run.

An ad hoc comparison of `parse_reset` with `date -d` over 3696 generated texts, run before the commit, found no differences in UTC apart from the bare-digits-before-month-day case under Out-of-scope findings. Under New York and Shanghai the other differences were the zone cases in point 2.

## Pre-existing tests edited

- `tests/acceptance/test_drive_loop_port.py:LimitResetTest.test_reset_text_waits`
  - Unpacks an optional fourth field and, for a marked row, asserts the shell wait is not the fallback instead of parity (Scope 7).
  - The parity assertion compares with `max(shell, 0)`, because the shell loop records a negative wait where the Python loop now sleeps 0. Every pre-existing row has a positive wait, so their check is the same.
  - The `> 12 h` check now also covers the two new "already past" rows and adds a cap check.
- `LimitResetTest.wait` takes a `tz` argument, default `UTC`.
- The existing `reset_rows` rows are unchanged, including the two comma rows marked `False`.

## Doc claims

All in `scripts/drive-loop.py` unless said otherwise.

- Comment above `MONTHS`: "The reset time of a usage-limit message, in a subset of the forms GNU `date -d` reads: a date (...), a clock time (12-hour with am/pm, or 24-hour), or both in either order; a weekday (full or 3-letter) or today, tomorrow or yesterday with a clock time" - `_DATE`, `_MD`, `_YMD`, `_TIME`, `WEEKDAYS`, `_RELATIVE`, `_RESET_FORMS`.
- "and a four-digit HHMM alone, after a weekday, beside today, tomorrow or yesterday, beside a year-month-day, or before a month/day." - `_RESET_FORMS`, `_HHMM`.
- "A form with a clock time may end in a ZONE_HOURS name. Any other zone word, even one date -d reads, falls back to an hour from now." - `parse_reset` (zone strip and the `hour is None` check), `limit_reset`.
- "Hours east of UTC, the same on every date." - `ZONE_HOURS`, `parse_reset` `timegm` branch.
- "date -d reads bare digits before a weekday as "the Nth such weekday", not as a time." - `date -d "15 Mon"` gave 2027-04-12, `date -d "1500 Mon"` gave 2055-09-27 (run on 2026-12-31).
- "After a month-day or month/day, date -d reads four digits as the year." - `date -d "Dec 21 1500"` and `date -d "12/21 1500"` gave 1500-12-21.
- `parse_reset` docstring: "Epoch seconds of `when`, in local time unless it names a zone, or None when it is not a form above."
- `pause`: "a reset still past after limit_reset's one-day roll" - `limit_reset`, `reset_wait`.
- Test `reset_rows` docstring: the fourth field is True "for a text the loop deliberately reads differently from the shell loop" - `test_reset_text_waits`.
- Test: "A date with no time means midnight, so it is two days out to stay clear of the hour fallback." - `parse_reset` (hour 0).
- Test: "The shell loop hands sleep a negative wait for a reset long past; the loop sleeps 0." - archived `sleep "$wait_s"`; `pause`.

## Bug regression at base

- Base: `d85820c`, scratch checkout `regress-ENG-325` with the new test file copied in (removed afterwards).
- Command: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop_port.py -k LimitReset`.
- Result: 32 failures, 1 error. Every new parsed row failed at line 279, "a parsed reset is not the hour fallback" (for example `weekday` with `Thu 7am`). The zone test failed at line 303, the past-reset test at line 320 (`3720 != 0`), the local-time test at line 316, and the zone table test errored (`ZONE_HOURS` does not exist).

## Mutation checks

at de08ebf03e7688cb1b20a7d9ec977470d9db4790 f3b23b3a00038b19

The breaks ran in the `mutate-ENG-325` scratch at `382f70b`. The tip differs from it only in comment lines of `scripts/drive-loop.py`, with the same line count, and the test hash is unchanged. `tree-record.py` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing before and after; they match. No provisioning was needed (stdlib only, no codegen). The scratch was removed.

Breaks name `scripts/drive-loop.py:line` unless said otherwise. The last column is in `tests/acceptance/test_drive_loop_port.py`.

| item | break | failing line |
|---|---|---|
| tests/acceptance/test_drive_loop_port.py:284 | 248: `pause` sleeps 100 times the capped wait (row `today already past`) | tests/acceptance/test_drive_loop_port.py:284 |
| tests/acceptance/test_drive_loop_port.py:286 | precondition on the test data, which no production break can reach: test file line 239, `CET` changed to `XYZ`, a word `date -d` does not read | tests/acceptance/test_drive_loop_port.py:286 |
| tests/acceptance/test_drive_loop_port.py:289 | 534: today's weekday name means next week (`% 7 or 7`) | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:291 | 488: an eleventh name, `cet`, added to `ZONE_HOURS` | tests/acceptance/test_drive_loop_port.py:295 |
| claim tests/acceptance/test_drive_loop_port.py:291 "the ten names" | 488: `cet` added | tests/acceptance/test_drive_loop_port.py:295 |
| claim tests/acceptance/test_drive_loop_port.py:291 "at fixed offsets" | 487: `mst` given -6 | tests/acceptance/test_drive_loop_port.py:295 |
| tests/acceptance/test_drive_loop_port.py:295 | 487: `mst` given -6 | tests/acceptance/test_drive_loop_port.py:295 |
| tests/acceptance/test_drive_loop_port.py:298 | 547: offset not subtracted | tests/acceptance/test_drive_loop_port.py:303 |
| claim tests/acceptance/test_drive_loop_port.py:298 "a zone word moves the wait by its offset" | 547: the zone word is ignored (every zone read as UTC) | tests/acceptance/test_drive_loop_port.py:303 |
| claim tests/acceptance/test_drive_loop_port.py:298 "in either case" | 512: rejected alternative, zone words matched only in uppercase | tests/acceptance/test_drive_loop_port.py:304 |
| tests/acceptance/test_drive_loop_port.py:303 | 547: offset not subtracted | tests/acceptance/test_drive_loop_port.py:303 |
| tests/acceptance/test_drive_loop_port.py:304 | 512: uppercase-only zone matching | tests/acceptance/test_drive_loop_port.py:304 |
| tests/acceptance/test_drive_loop_port.py:306 | 548: rejected alternative, a text with no zone read as UTC | tests/acceptance/test_drive_loop_port.py:317 |
| claim tests/acceptance/test_drive_loop_port.py:306 "a reset without a zone is local time" | 548: a text with no zone read as UTC | tests/acceptance/test_drive_loop_port.py:317 |
| claim tests/acceptance/test_drive_loop_port.py:306 "a named zone is not" | 546: rejected alternative, a named zone read as local time (subtest `named zone`) | tests/acceptance/test_drive_loop_port.py:317 |
| tests/acceptance/test_drive_loop_port.py:312 | 515: a zone text is not read (subtest `named zone`) | tests/acceptance/test_drive_loop_port.py:316 |
| claim tests/acceptance/test_drive_loop_port.py:312 subtest `local time` | 548: only a text without a weekday read as UTC | tests/acceptance/test_drive_loop_port.py:317 |
| claim tests/acceptance/test_drive_loop_port.py:312 subtest `local weekday` | 548: only a weekday text read as UTC | tests/acceptance/test_drive_loop_port.py:317 |
| claim tests/acceptance/test_drive_loop_port.py:312 subtest `named zone` | 546: a named zone read as local time | tests/acceptance/test_drive_loop_port.py:317 |
| tests/acceptance/test_drive_loop_port.py:316 | 515: a zone text is not read | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:319 | 248: base `pause`, no clamp | tests/acceptance/test_drive_loop_port.py:320 |
| claim tests/acceptance/test_drive_loop_port.py:319 "a reset more than a day past" | 567: `limit_reset` rolls until the reset is ahead | tests/acceptance/test_drive_loop_port.py:320 |
| claim tests/acceptance/test_drive_loop_port.py:319 "sleeps zero" | 248: base `pause`, a negative wait handed to sleep | tests/acceptance/test_drive_loop_port.py:320 |
| tests/acceptance/test_drive_loop_port.py:320 | 248: base `pause`, no clamp | tests/acceptance/test_drive_loop_port.py:320 |

The new `reset_rows` rows (`mutation-items.py` does not list them):

| row | break | failing line |
|---|---|---|
| tests/acceptance/test_drive_loop_port.py:203 weekday | 534: `% 7 or 7` | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:204 full weekday after the time | 484: 3-letter names only | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:205 weekday with a comma | 498: no comma allowed | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:206 weekday already past today | 534: `% 7 or 7` | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:207 weekday with HHMM | 498: no HHMM after a weekday | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:208 today | 485: today is offset 1 | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:209 today already past | 485: today is offset -1 | tests/acceptance/test_drive_loop_port.py:283 |
| tests/acceptance/test_drive_loop_port.py:210 tomorrow | 485: tomorrow is offset 2 | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:211 relative word after the time | 501: word only before the time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:212 yesterday | 485: `yesterday` dropped | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:213 HHMM | 505: no bare HHMM | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:214 HHMM before a relative word | 501: word only before the time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:215 month/day before the time | 502: no month/day with a time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:216 month/day after the time | 502: date only before the time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:217 month/day alone | 505: no bare month/day | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:218 year-month-day before the time | 502: no year-month-day with a time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:219 year-month-day after the time | 502: date only before the time | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:220 year-month-day alone | 505: no bare year-month-day | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:221 year-month-day before HHMM | 504: form removed | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:222 year-month-day after HHMM | 504: no HHMM before year-month-day | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:223 month/day after HHMM | 504: no HHMM before month/day | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:224 UTC | 487: `utc` dropped | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:225 EST | 487: `est` read as +0 | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:226 lowercase zone | 488: `pst` is -7 | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:227 month-day time with a zone | 546: zone ignored on a dated time | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:228 weekday with a zone | 546: zone ignored after a weekday | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:229 relative word with a zone | 546: zone ignored after a relative word | tests/acceptance/test_drive_loop_port.py:289 |
| tests/acceptance/test_drive_loop_port.py:230 HHMM with a zone | 522: a zone read only after am/pm | tests/acceptance/test_drive_loop_port.py:279 |
| tests/acceptance/test_drive_loop_port.py:231 hour 25 | 544: hour wraps modulo 24 | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:232 month 13 | 531: month clamped to 12 | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:233 month 0 | 531: month clamped to 1 | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:234 day 32 | 531: day clamped to 31 | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:235 HHMM of 2575 | 544: hour and minute wrap | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:236 HHMM with minutes past 59 | 544: minute wraps modulo 60 | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:237 a word that names no month | 527: unknown month read as January | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:238 a word date -d does not read as a zone | 513: rejected alternative, unknown zone word ignored | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:239 a zone outside the set | 513: rejected alternative, unknown zone word ignored | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:240 a zone with no time | 522: zone applied to a bare date | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:241 bare digits before a weekday | 500: lookahead removed | tests/acceptance/test_drive_loop_port.py:281 |
| tests/acceptance/test_drive_loop_port.py:242 year zero | 531: year 0 clamped to 1 | tests/acceptance/test_drive_loop_port.py:281 |

## Lint, build, codegen

- `commands.lint` passed at `382f70b` (`shellcheck not found; skipped`; no shell file changed), including `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK) and `migration-check.py`. At the final tip, `py_compile` of both changed files and both of those test files passed again.
- `commands.build` and `commands.codegen` are empty.

## Invariant check

- Merging stays gated: no `gh` call added or changed.
- State upgrades: no REPO.md field, state file or state dir change, so no migration.
- Rules agree across agents, plugin paths, owner answers: no prompt or bot file touched.

## Unverified assumptions added to the ticket

None added. The existing zone assumption is contradicted on hosts described in point 2; the ticket text was not edited.

## Defects fixed in code this ticket adds or changes

- `scripts/drive-loop.py` `pause`: a reset still past after the one-day roll raised `ValueError`. Test: `test_a_reset_more_than_a_day_past_sleeps_zero`. A past month-day such as `Jan 1 3pm` reached this before the change too.
- `scripts/drive-loop.py` `parse_reset`: year `0000` with a zone would raise in `calendar.timegm`; it is now unreadable. Test: row `year zero`.

## Out-of-scope findings

- `scripts/drive-loop.py` `_RESET_FORMS`, the time-then-month-day form (present at the base): `15 Dec 21` is read as 15:00 on Dec 21, while `date -d` gives 2021-12-15. With a zone suffix this change reads it the same wrong way. The CLI is not known to print this form.

## Commands that failed or needed a workaround

- `python3 -m unittest tests/acceptance/test_drive_loop_port.py -k LimitReset`: `ModuleNotFoundError: No module named 'drive_loop_stubs'`. Used `python3 -m unittest discover -s tests/acceptance -p test_drive_loop_port.py` instead.
- `python3 -c "import time; time.sleep(-5)"`: `ValueError: sleep length must be non-negative` (the probe for point 1; it made that chained call exit 1).
- The base regression run exited 1, as intended.
- `shellcheck` is absent; lint skipped it with its own note.
- No command was denied or blocked.

## Verdict

verdict: needs_review
tip: de08ebf03e7688cb1b20a7d9ec977470d9db4790

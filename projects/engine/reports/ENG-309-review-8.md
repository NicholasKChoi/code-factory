# ENG-309 review 8

- Branch: `eng-309-port-drive-loop`, tip `c0d43d91628ba961bcafa86ff45d2a005f34e32f`. Base: `origin/main` (998df6f3).
- This is a re-review after Rework 1. Review 6 bounced tip 4fe5e1c7. The delta `4fe5e1c7..c0d43d91` changes two things:
  - the `_DATE` year separator in `scripts/drive-loop.py:480`;
  - one new `reset_rows` row in `tests/acceptance/test_drive_loop_port.py:184`.
- Scratch: `review-eng-309-port-drive-loop`. Diff: `git diff origin/main...HEAD` (30 files, unchanged apart from the delta).

## Blocking findings

1. `scripts/drive-loop.py:473` - contract (text) - The comment says the month-day takes "an optional year after a space or a comma". After the Rework 1 fix, `_DATE` (`:480`, `(?:\s*,\s+|\s+,?\s*)`) rejects a year that follows a bare comma, such as `Dec 21,2026` and `Dec21,2026`. It takes the year only after whitespace, or after a comma with whitespace before or after it. The rework made the code narrower, and the comment now says more than the code does. A reader would expect `Dec 21,2026 3pm` to parse. It falls back to an hour, and the new table row asserts exactly that fallback. Direction: replace lines 472-475 with this text:

   ```
   # The reset time of a usage-limit message, in a subset of the forms GNU `date -d` reads: a month-day
   # (a month name or its 3-letter form, an optional year after a space, or after a comma with whitespace
   # before or after it), a clock time (12-hour with am/pm, or 24-hour), or both in either order. Other
   # forms date -d reads (weekdays, relative words, zone names, numeric dates) fall back to an hour from
   # now here.
   ```

   Every fact the current text states is kept:
   - the forms are a subset of what `date -d` reads;
   - a month name or its 3-letter form;
   - an optional year;
   - the year after a space, or after a comma;
   - a 12-hour or 24-hour clock time;
   - a date and a time in either order;
   - the forms that fall back to an hour.

   Only the comma condition is narrowed.

## Acceptance criteria

1. Model test passes on both impls; the four named mutations fail it: **pass** on record. Report 5 has 149 OK and the four breaks. Report 7 says `test_drive_loop_model` passes at c0d43d91, and `_DATE` feeds no model transition. `origin.commit` is 998df6f3, the base tip, and that tree holds `scripts/drive-loop.sh`.
2. No missing model; `script_cmd("drive-loop")` resolves to the `.py`: **pass**. `scripts/*.sh` is empty at the tip, and `ResolveTest` (`test_drive_loop_port.py:104`) checks it.
3. Mixed run: **pass**. `MixedRunTest` is unchanged. The `fcntl.lockf` break is on record.
4. State file names match the bot's; a lean write never replaces a full one: **pass**. Unchanged since review 6.
5. No child holds either flock; the loop's own release releases: **pass**. Unchanged.
6. Renewer and signal rows: **pass**. Unchanged.
7. Time and write seams: **pass**. Unchanged. The launcher-off record is in report 5.
8. Usage-limit wait and the reset-text table: **pass**. The table now has 8 rows, each asserting its branch. I compared the new `parse_reset` with GNU `date -d` (coreutils 9.4) on 40 inputs, including 22 comma, space and year variants. All 40 agree, both in whether they parse and in the value. For example:
   - rejected by both: `Dec 21,2026`, `Dec21,2026`, `Dec 21,2026 3pm`, `3pm Dec 21,2026`;
   - accepted by both, with equal values: `Dec 21 ,2026`, `Dec 21, 2026`, `Dec 21 , 2026`, `Dec 21,  2026`, `Dec21, 2026`.
9. Per-session guard hooks: **pass**. Unchanged.
10. Message and log text: **pass**. Unchanged.
11. Needs none of the replaced commands: **pass**. Unchanged.
12. Restart: **pass**. Unchanged. The exec-before-release break re-ran in report 7 and fails `:362`.
13. Docs and text: **pass**. Outside `migrations/`, `grep -rn drive-loop.sh` finds only test helpers that name the archived file, the `.sh`-fallback stub in `bot/tests/test_discord.py:470`, and the model's `origin.path`.
14. Pre-existing tests keep their assertions; lint and suites pass: **pass**. Rework 1 edited no pre-existing test. I ran `commands.lint` at the tip and it passed (allow_coverage 20 OK, load_budget 8 OK, migration-check). Report 7 records the three drive-loop modules passing at c0d43d91.
15. (rework 1) `Dec 21,2026 3pm` waits the hour fallback in drive-loop.py, as the archived `.sh` does: **pass**.
    - The row is at `test_drive_loop_port.py:184` with `parsed=False`.
    - At the tip, my probe shows the port returns None for this text, so the loop takes the fallback, and `date -d` rejects it too.
    - The recorded break, the old separator, fails `:226`: `5486 not less than or equal to 3.9`.
    - Precondition: `ahead` is now+3h. A parse of it would land 3h out, or roll over a day, so it is never within the fallback window, and the row can fail.
16. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **No owner answer is lost:** holds. The delta does not touch file names, flocks or the restart path.
- **Merging stays gated:** holds. There is no `gh` call in `drive-loop.py`.
- **Rules agree across agents:** holds. No prompt changed in the delta, and the branch's prompt renames are consistent (review 6).
- **Plugin paths stay portable:** holds.
- **State upgrades are never skipped:** holds. No field, format or layout changes.

## Mutation record

- `mutation-items.py check` ran over `origin/main` against the task checkout (tip c0d43d91, clean), with implementer reports 5 and 7. It printed nothing beyond skipping `models/drive-loop.json` as a non-test file, and exited 0. No acceptance-test report exists, so I used no skips.
- I checked the moved items `:207`-`:429` in report 7 by reading. Each failing line is the item's own assertion. Report 7's 218 row lists one break per table row, including the new row's old-separator break, which fails `:226`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so no review bot ran.

## Non-blocking notes

These carry over from review 6 and still apply:

- `date -d` forms the port falls back on that the BACKLOG item does not list: a year after the time (`Dec 21 3pm 2026`), and a zero-padded three-digit hour (`Dec 21 003pm`).
- `MONTHS` also accepts `sept`, which `date -d` reads too. The comment says less here, but nothing in it is false.
- `CODE_FACTORY_DRIVE_RETRY_WAIT` and `CODE_FACTORY_DRIVE_DEBOUNCE` go through `float()`. A GNU sleep suffix such as `1m` now gives a traceback. No caller sets either variable.
- `Renewer.stop()` waits for an in-flight renew, so a hung `lock.py renew` would hang the loop's end. This is recorded in report 5.
- `test_drive_loop_port.py:82`: `proc.poll() is None` right after `communicate()` can never be true, so the cleanup's leak check checks nothing. Asserting both locks free, as `BotCase.stop` does, would make it real.
- A negative usage-limit wait crashes both impls. The port kept this quirk.

## Coverage

- Read in full: the Rework 1 delta, `scripts/drive-loop.py` lines 460-545 (the reset parser and `limit_reset`), and `tests/acceptance/test_drive_loop_port.py` lines 1-280.
- The rest of the branch is byte-identical to tip 4fe5e1c7, which review 6 read in full against the base `.sh`. I re-ran the greps for `drive-loop.sh`, `gh` and `TMPDIR`, and the `scripts/*.sh` listing, at this tip.
- Run:
  - `commands.lint` (pass);
  - `mutation-items.py check` (rc 0);
  - a `parse_reset` vs `date -d` probe over 40 inputs (`/tmp/review-ENG-309/probe8.py`, outside the checkout): 0 mismatches.
- Not run:
  - acceptance and unit tests (the gate runs none);
  - the LSP tool (not available);
  - UI inspection (`commands.preview` is empty, and there is no browser UI).
- Applied:
  - spec-checklist: Contracts, Scope, Naming, and the `scripts/**` gh item;
  - LESSONS: destructive-step checks, script contracts, state under `XDG_STATE_HOME` (`drive-loop.py:783`), and git-version independence;
  - REPO.md Review checklist: Every diff (no REPO.md field change), and Scripts (the header and exit codes are unchanged in the delta).
- No REVIEW.md exists.

## Required fixes

- [ ] scripts/drive-loop.py:473 - (text) Replace comment lines 472-475 with exactly:
  # The reset time of a usage-limit message, in a subset of the forms GNU `date -d` reads: a month-day
  # (a month name or its 3-letter form, an optional year after a space, or after a comma with whitespace
  # before or after it), a clock time (12-hour with am/pm, or 24-hour), or both in either order. Other
  # forms date -d reads (weekdays, relative words, zone names, numeric dates) fall back to an hour from
  # now here.

## Verdict

verdict: REQUEST_CHANGES
tip: c0d43d91628ba961bcafa86ff45d2a005f34e32f
text-only: yes

# ENG-309 review 6

- Branch: `eng-309-port-drive-loop`, tip `4fe5e1c760d17e88c250fb2089bb72d9bee73607`. Base: `origin/main` (998df6f3). Full review, not delta mode.
- Scratch: `review-eng-309-port-drive-loop`. Diff: `git diff origin/main...HEAD` (30 files).

## Blocking findings

1. `scripts/drive-loop.py:472` and `:480` - contract - The reset-forms comment says the parser reads "a subset of the forms GNU `date -d` reads". `_DATE`'s year separator `(?:\s*,\s*|\s+)` also accepts a comma with no whitespace after it, and GNU `date -d` rejects that form. Reproduced by calling `parse_reset` beside `date -d` (GNU coreutils, TZ local, 2026-12-23):
   - `Dec 21,2026`: date rejects it; the port returns 1797840000.
   - `Dec 21,2026 3pm`, `3pm Dec 21,2026`, `Dec 21,2026 15:00` and `Dec21,2026`: date rejects each; the port parses each.
   - `Dec 21 ,2026`, `Dec 21, 2026` and `Dec 21 , 2026`: both accept, with equal values.

   Why it matters: the comment the diff adds is false. The port also breaks the ticket's rule that it "keeps the shell's outcome for each form". For `resets Dec 21,2026 3pm` the shell waits the hour fallback, but the port waits until that time, plus the day rollover when it is past.

   Direction: change the year separator in `_DATE` to `(?:\s*,\s+|\s+,?\s*)`: whitespace after the comma, or whitespace before it. The rejected forms then fall back to an hour, the accepted ones stay unchanged, and the comment becomes true. Then add a row to `reset_rows` in `tests/acceptance/test_drive_loop_port.py`: `("month-day year with no space after the comma", "%s,%d %s" % (day, today.tm_year, twelve(ahead)), False)`.
   - At the tip the row fails `assertLessEqual(abs(port - self.FALLBACK), ...)` at `:225`. The port waits about 2-3 h (until `ahead`'s hour), and the shell waits 3720 s.
   - After the fix both forms wait 3720 s.
   - Precondition: `ahead` is in the future, so a parsed wait is not the fallback. The table already asserts that for its parsed rows.
   - The break to record is the current `(?:\s*,\s*|\s+)` separator.

## Acceptance criteria

1. Model test passes on both impls; the four named mutations fail it - **pass** on record. Implementer report 5 lists 149 OK and the four breaks with their failing model tests. `origin.commit` is 998df6f3, the base tip, and its tree holds `scripts/drive-loop.sh`. I ran no acceptance tests.
2. No missing model; `script_cmd("drive-loop")` resolves to the `.py` - **pass**. `ls scripts/*.sh` is empty at the tip. `ResolveTest` asserts `[sys.executable, LIVE_LOOP, "p"]`. `test_modelcheck` is OK on record.
3. Mixed run - **pass**. `MixedRunTest` covers both directions, with and without `--from-answer`. It checks the exit and output, the rerun marker, and that the second loop starts no session. On record, the `fcntl.lockf` break fails it.
4. State file names match the bot's; lean never replaces full - **pass**. `request_path` calls `intake.drive_request_path`. The DeferredDriveTest, PluginUpdateRequestTest and `LAND_FIRST` rows run through the launcher's `os.replace`/`os.link` seam.
5. No child holds either flock; the loop's own release releases - **pass**. `SessionDescriptorTest` reads `lock_fds` and `dlock_fds` per session, and the driver stub records `lock_fds` (`test_drive_loop.py:1601`). `manager(s) == ""` after the end. Both lock fds are opened by `os.open`, which makes them non-inheritable.
6. Renewer, and the signal rows - **pass**. `RenewerTest` checks renews after the lock.py swap with the loop's owner, a 20 s interval, and no loop pid left. `SignalTest` runs TERM, HUP and INT, each against the archived `.sh`, and both locks end free.
7. Time and write seams - **pass**. The shims are gone from `test_drive_loop.py` and the model test; the launcher patches `time.sleep`, `time.strftime`, `os.replace` and `os.link`. On record, `DRIVE_LOOP_LAUNCHER=off` fails the frozen-clock test and times out the three-waits test.
8. Usage-limit wait and the reset-text table - **pass** for the seven ticket rows. Each row asserts its branch, and the comma row and past-time rollover are covered. The reset parser also accepts a form the shell rejects (finding 1), outside the table's rows.
9. Per-session guard hooks - **pass**. The pre-existing swap test (`test_drive_loop.py` ~1963) is kept. `SettingsParityTest` compares argv, the `enabledPlugins` map and the hooks with the archived `.sh` for two plugin lists, after checking the port's hook order on its own.
10. Message and log text - **pass**.
    - Messages name `NAME` (`drive-loop.py`).
    - The log lines name `next.py`, `discovery.py` and `allow.py`.
    - `test_a_log_names_callees_in_either_spelling_with_one_outcome` feeds both spellings of each parsed line, and `NOT_RUN` accepts `(?:sh|py)`.
11. Needs none of the replaced commands - **pass**. `NoShellCommandsTest` makes `date`, `sleep`, `flock`, `sha1sum`, `hostname`, `awk`, `sed`, `mktemp`, `mv`, `ln` and `gh` fail when called. The full run covers a limit wait, a retry, a handoff and a driver pass, and asserts the log class `nochange`.
12. Restart - **pass**. `RestartTest` checks argv with `--lean` carried over, the same file, flock free and manager lock free, and asserts a single run without the marker. On record, the exec-before-release break fails `:361`.
13. Docs and text - **pass**. `grep -rn drive-loop.sh` outside `migrations/` finds only:
    - test helpers that name the archived file;
    - the `.sh`-fallback stub in `bot/tests/test_discord.py:470`, kept on purpose;
    - the model's `origin.path`.

    The guide uses `python3 scripts/drive-loop.py <state dir>/projects/<slug>`.
14. Pre-existing tests keep their assertions; lint and suites pass - **pass**.
    - The edits are names, stubs and the shim-to-launcher setup.
    - `test_drive_end.py` gains a new test.
    - I ran `commands.lint` at the tip and it passed (allow_coverage 20 OK, load_budget 8 OK, migration-check).
    - The full suite is on record at 299ae173, and the later commits change only tests and a docstring.
15. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- **No owner answer is lost** (`bot/**`): holds. Only comments change in `bot/`. The loop keeps the `drive-<key>.lock/.rerun/.request` names, with the key being SHA-1 of the realpath, first 16 hex digits. The flock is flock(2), so the old and new loops exclude each other. The rerun marker is checked after both locks are dropped, and the loop then execs.
- **Merging stays gated** (`scripts/**`): holds. `drive-loop.py` runs no `gh`, and `NoShellCommandsTest` fails on any `gh` call.
- **Rules agree across agents**: holds. Every prompt mention changes together (`commands/drive.md`, `commands/file.md`, `commands/manage.md`, `references/manage/drive.md`, `references/manage/lean.md`, `pipelines/discovery.md`).
- **Plugin paths stay portable**: holds. No call line was added; the prose names stay bare.
- **State upgrades are never skipped** (`templates/**`): holds. `templates/PROJECT.md` changes only a comment, with no field, format or layout change.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the review bot did not run.

## Non-blocking notes

- `date -d` forms the shell read that the port now falls back on, which neither the BACKLOG item nor the report lists:
  - a year after the time (`Dec 21 3pm 2026`, `Dec 21 15:00 2026`);
  - a zero-padded three-digit hour (`Dec 21 003pm`).

  Add them to the BACKLOG item's list when it is next touched.
- `scripts/drive-loop.py:473` says "a month name or its 3-letter form", but `MONTHS` also accepts `sept`, which GNU `date -d` also reads. The comment says less than the code, but nothing in it is false.
- `CODE_FACTORY_DRIVE_RETRY_WAIT` and `CODE_FACTORY_DRIVE_DEBOUNCE` go through `float()`. A GNU sleep suffix such as `1m`, which the shell's `sleep` read, now gives a traceback and exit 1 (with the lock released). No caller in the repo sets either variable. This is the same class as the MAX/LIMIT_WAIT difference the report records.
- `Renewer.stop()` waits for an in-flight renew. A `lock.py renew` that hangs would therefore hang the loop's end, where the shell's `kill` did not wait. The report records this difference.
- `test_drive_loop_port.py:82`: `proc.poll() is None` right after `communicate()` can never be true. The group kill is what does the cleanup, so the leak check checks nothing. Asserting that both locks are free, as `BotCase.stop` does, would make the check real.
- A negative usage-limit wait, from a parsed reset more than a day in the past, crashes both forms: `time.sleep` raises ValueError, and the shell's `sleep -N` failed under set -e. It is a quirk the port kept.

## Coverage

- Read in full:
  - `scripts/drive-loop.py`, against every function and block of the base `drive-loop.sh`. The header was diffed mechanically: identical except `.sh`→`.py`, with the two "`.py or .sh`" phrases kept.
  - `tests/acceptance/test_drive_loop_port.py`.
  - The diffs of `drive_loop_stubs.py`, `test_drive_loop.py`, `test_drive_loop_model.py`, `models/drive-loop.json`, `test_drive_end.py`, `test_control.py`, `test_drive_end_sweep.py`, `test_take_request.py` and `bot/tests/test_discord.py`.
  - Every prose, comment and docstring change in `bot/`, `commands/`, `references/`, `pipelines/`, `docs/`, `templates/` and `scripts/`.
- Run:
  - `commands.lint` at the tip: pass.
  - `mutation-items.py check` over `origin/main` with implementer report 5: nothing printed, rc 0. It skipped only `models/drive-loop.json` as a non-test file.
  - A `parse_reset` vs `date -d` probe over 90 inputs, run outside the checkout.
- Claim rows checked by reading, and each failing line checks its claim:
  - test_drive_loop_port.py: `:104`, `:115`, `:152`, `:215`, `:247`, `:283`, `:309`, `:340`, `:368`, `:394`;
  - test_drive_end.py: `:195`.
- Not run: acceptance tests, unit tests (the review gate runs none), the LSP tool (not available) and UI inspection (`commands.preview` is empty and there is no browser UI).
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format changed.
  - Scripts: the header matches the parsing and exit codes. The git commands are unchanged. Sessions get no login-shell PATH dependence beyond `claude`, as before. Nothing is staged. The destructive steps are only marker and tmp removals, the same as the shell's.
  - Bot: only comments changed, and launch still uses `start_new_session=True`.
  - Engine prompts: name changes only.
- No REVIEW.md exists.

## Required fixes

- [ ] scripts/drive-loop.py:480 - Change the year separator in `_DATE` from `(?:\s*,\s*|\s+)` to `(?:\s*,\s+|\s+,?\s*)`. GNU `date -d` rejects a comma with no whitespace after it (`Dec 21,2026 3pm`), so with this change the port waits the hour fallback for it, as the archived `.sh` does, and the comment at :472 ("a subset of the forms GNU `date -d` reads") becomes true. Add the row `("month-day year with no space after the comma", "%s,%d %s" % (day, today.tm_year, twelve(ahead)), False)` to `reset_rows` in tests/acceptance/test_drive_loop_port.py. Before the fix it fails at :225: the port waits about 2-3 h and the shell waits 3720 s. After the fix both wait 3720 s. Record the current separator as its break.
  criterion: new: A reset text whose month-day and year are joined by a comma with no whitespace after it (`Dec 21,2026 3pm`) waits the hour fallback in drive-loop.py, as the archived drive-loop.sh does (a row of the reset-text table)

## Verdict

verdict: REQUEST_CHANGES
tip: 4fe5e1c760d17e88c250fb2089bb72d9bee73607
text-only: no

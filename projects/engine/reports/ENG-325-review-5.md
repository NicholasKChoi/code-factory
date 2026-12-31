# ENG-325 review report

- Branch: `eng-325-parse-reset-date-d-forms`, tip `de08ebf03e7688cb1b20a7d9ec977470d9db4790`
- Base: `origin/main` (`d85820c`, also the merge-base)
- Mode: first review, full diff

## Blocking findings

None.

## Acceptance criteria

1. **Pass.** Each Scope 1 form class has a parity row in `reset_rows` (`tests/acceptance/test_drive_loop_port.py:203-230`), checked against the shell loop at `:289` and against the fallback at `:279`. The implementer's base run records every new parsed row failing at `:279`. My own comparison of `parse_reset` with `date -d` (32,112 comparisons, six local zones) found no wrong value for any Scope 1 form.
2. **Pass.** `:303` asserts the UTC and PST waits differ by 8 h mod a day. The record shows it failing when the zone word is ignored.
3. **Pass.** `:295` compares `ZONE_HOURS` with the full ten-entry dict; `:304` compares `pst` with `PST`.
4. **Pass.** The `CET` row (`:239`) asserts the hour fallback in the port (`:281`) and a different wait in the shell loop (`:286`). The record includes the rejected alternative, where the unknown word is ignored.
5. **Pass.** The "already past today" rows for a weekday and `today` assert more than 12 h and at most the cap. Rows for hour 25, month 13, day 32, `2575`, and `XYZ` assert the fallback. `yesterday <time>` can still be past after the one-day roll and then waits 0; see note 1.
6. **Pass.** The existing rows are unchanged. The parity assertion now compares with `max(shell, 0)`, which is the same check for them because their shell waits are positive.
7. **Pass.** The comment at `scripts/drive-loop.py:472-478` matches `_RESET_FORMS` and the zone handling, and says other zone words fall back.
8. **Pass.** `commands.lint` passed here, including `test_allow_coverage.py` (20) and `test_load_budget.py` (8).
9. **Pass.** See Invariants.

Bug regression record: present, taken at `d85820c`, failing on the assertion that names the bug (`:279`). The fix is in `parse_reset`, the cause the ticket names.

Mutation record: `mutation-items.py check` exited 0 with no output (no `--skip-hash`, no `--skip-item`). By reading, each name claim has a claim row whose failing assertion checks it, and the cited production lines match the tip.

Edits to pre-existing tests: the fourth field and its branch are Scope 7. The `max(shell, 0)` change follows from the clamp in `pause`: rows such as `yesterday` late in the day, or a bare month/day at year end, give a negative shell wait.

## Invariants

- Merging stays gated: holds. No `gh` call is added or changed.
- State upgrades are never skipped: holds. No REPO.md field, state file, or state layout changes.
- Rules agree across agents, plugin paths, owner answers: not touched.

Spec checklist: names, scope, and `gh` items hold. No open question was answered with an invented constant.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

1. `scripts/drive-loop.py:248`: the clamp in `pause` is not named by the ticket. It is needed: the new forms make a negative wait reachable, and `time.sleep` raises on one. The archived shell loop runs under `set -e` with a bare `sleep "$wait_s"`, so a negative wait would have ended it too. With the clamp, such a text redoes the pass at once, at most 3 times in a row.
2. `scripts/drive-loop.py:502` with `:513`: `15 Dec 21 UTC` now reads as 15:00 on Dec 21, where `date -d` reads the year 2021. The same misread without a zone exists at the base. I found no producer that prints bare digits before a month-day, so this is a note.
3. `tests/acceptance/test_drive_loop_port.py:284`: this assertion is weak. The rows it covers wait about a day at most and the cap is 1,000,000 s, so removing the cap would not fail it; only a change after the cap does, as in the recorded break. The cap itself is tested in `tests/acceptance/test_drive_loop.py` (`:875`, `:1500`).
4. `scripts/drive-loop.py:477`: "A form with a clock time may end in a ZONE_HOURS name" does not mention that an HHMM form may too (`1500 GMT` is read and tested). The sentence is incomplete, not false.
5. The ticket's assumption that `date -d` reads the ten names as fixed offsets fails on hosts whose own zone uses the abbreviation (implementer's point 2). I did not re-run those cases. The code follows Scope 2.

## Coverage

- Reviewed in full: the diff of `scripts/drive-loop.py` and `tests/acceptance/test_drive_loop_port.py`, plus `limit_reset`, `reset_wait`, the `pause` callers, `reset_epoch` in `scripts/run-pass.py`, and the archived `drive-loop.sh` wait code.
- `date -d` comparison: the only wrong values were bare digits before a month-day (note 2). Texts left unread that `date -d` reads are outside Scope 1, such as `1500 Mon`, `12/21 1500`, and `3pm Mon,`.
- Time-of-day check: I ran `reset_rows` through `parse_reset` with a patched clock every 5 minutes over 20 days, including year end and a leap day. No row came near the hour fallback or broke the 12 h check. The one row flagged was the parenthesized-zone row, because my script skipped the stripping `limit_reset` does. This check did not run the shell loop.
- Not run: `test_drive_loop_port.py` and the acceptance suite, which are not review's to run. The implementer records 28 tests OK at the tip.
- UI inspection: not applicable (`commands.preview` is empty, no UI).
- `LSP` tool: not available; callers were found by search.
- `shellcheck` is not installed, so lint skipped it. No shell file changed.
- `REVIEW.md` does not exist at the repo root.

## Commands that failed or needed a workaround

- `ls /home/user/code-factory/REVIEW.md`: `ls: cannot access '/home/user/code-factory/REVIEW.md': No such file or directory`.
- `python3 /home/user/code-factory/scripts/mutation-items.py --help`: printed `usage: mutation-items.py <checkout> <base>`; I read the script header instead.
- No command was denied or blocked.

## Verdict

verdict: APPROVE
tip: de08ebf03e7688cb1b20a7d9ec977470d9db4790

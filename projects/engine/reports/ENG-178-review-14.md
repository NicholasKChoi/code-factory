# ENG-178 review 14

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high, after Re-spec 3, Rework 1)
- Branch: `eng-178-drive-resume-after-interactive` at f0b868748277c25202642c313cac1d9ff5e579c2, base `origin/main` (a15e37b)
- Mode: full review of the whole diff against main (8183806, 73a1daf, f0b8687). I also checked that both Rework 1 Required fixes (review 12) landed. Scratch: `review-eng-178-drive-resume-after-interactive`.

## Blocking findings

None.

## Rework 1 fixes (review 12)

- `bot/run.py:212-220`: landed. `take_request` now runs `os.rename(path, f"{path}.{os.getpid()}.taken")`, then reads `taken`, then removes it. `FileNotFoundError` still returns. A request that lands by `os.replace` after the rename stays at `path`.
  - The new case is `test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept` (td:761). It matches the direction: a lean precondition, a full request landing after the read, a lean start, one file holding the full content, then a full start and no file.
  - One deviation: the case calls `run.take_request` twice instead of running `request_loop` sweeps. That is acceptable. A running loop would race the between-sweep assertions, and `take_request` is exactly what each sweep calls.
  - Recorded break: restoring the 73a1daf read-then-remove-by-name code fails td:799 with 0 files, as predicted.
- `docs/guide.md:493-495`: landed verbatim. The following sentence is unchanged. The facts kept are all there: a lean drive resumes lean, its request carries `lean=yes`, and the bot starts it with `--lean`.

## Acceptance criteria

1. pass. `test_a_held_manager_lock_under_from_answer` (ta:572).
   - Interactive row: exit 0, no session, and a request at the `intake.drive_request_path` path. Its content is exactly `at=`/`source=drive-loop`. The locks were `flock=free manager=held` at the write. The deferred line names the holder and does not say "routes the answer".
   - `drive` holder row: no request, and today's line.
   - The base failure is recorded in implementer-7/11.
2. pass. `test_a_yield_stop_leaves_a_request_after_releasing_its_locks` (ta:606). Both yield rows record `flock=free manager=free` at the write through the `mv`/`ln` shim, which is deterministic.
3. pass. `test_a_start_during_a_yielding_pass_loses_no_request` (ta:624).
4. pass. The "normal end" row (ta:613) leaves no request, and no write was observed.
5. pass. `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock` (td:856) has 5 rows. These cover the interactive release and lapse, a yield with the lock free and with a loop holder, and a loop holder alone, which starts.
6. pass. `test_a_failed_lock_read_does_not_hold_the_request_back` (td:884) has 4 rows, each asserting a WARNING log.
7. pass. `test_the_drive_resumes_once_the_interactive_holder_releases` (td:906) joins the two halves at the request path. Both sides carry the docstrings.
8. pass. `test_a_second_deferral_replaces_the_request` (ta:597).
9. pass.
   - Loop side: ta:666 covers 3 exits x {full, `--lean`}.
   - Bot side: td:743 covers `lean=yes`, plain, `lean=no`, garbage, and binary content.
10. pass.
    - Loop side: ta:676, where the lean create uses the real `ln`.
    - Bot side: the take is now a rename, so a full request that lands mid-take is kept and starts in full on the next take (td:761).
11. pass. `test_a_failed_request_write_is_reported` (ta:703) has 6 rows. Each asserts exit 1, the exact stderr line with the path, and nothing left behind.
12. pass.
    - The guide sections named in Scope state the deferral and the resume (guide.md:298-300, 422-424, 466-470, 493-496).
    - The `drive-loop.sh` header states `lean=yes` and the precedence rule (dl:66-75).
    - No sentence claims a resume in another mode, or one the code does not give. The new sentence at 493-495 matches the code: the yield stops call `leave_request` with `lean` set, and only a bot `--from-answer --lean` start reaches the held-interactive branch.
13. pass, within what I could check.
    - Invariants: no regressions (below).
    - `commands.lint`: exit 0 in the scratch, with shellcheck present.
    - `commands.unit` with discord.py on PYTHONPATH: 118 run, OK.
    - `commands.unit` without discord.py: 118 run, OK, skipped=41.
    - I ran no acceptance tests, by rule. `scripts/drive-loop.sh` and `tests/acceptance/test_drive_loop.py` are unchanged since 73a1daf. At 73a1daf, implementer-11 recorded all 61 `test_drive_loop.py` tests passing, including the pre-existing flock-held `.rerun` case.

## Invariants touched

- No owner answer is lost (`bot/**`): holds.
  - The QUESTIONS.md write paths are untouched.
  - A request stays in place while an interactive manager holds or waits for the lock.
  - A failed lock read falls back to take-and-start, and logs it.
  - The rename take keeps a request that lands mid-take, where 73a1daf deleted it.
  - A residual crash window remains: see the first non-blocking note.
- Rules agree across agents: holds. No `agents/`, `commands/`, `pipelines/`, or `references/` file states how the request is taken or the lean resume. `commands/file.md:49` and `commands/drive.md:44` ("the drive request waits for the owner's bot") still hold.
- Merging stays gated (`scripts/**`): holds. The diff adds no gh PR call.
- Plugin paths stay portable: the diff edits no `commands/`, `agents/`, or `pipelines/` file.
- State upgrades are never skipped: no path matches.
  - `lean=yes` is an additive key, which the design names.
  - `.taken` is a transient private name that only `take_request` creates and removes.

## Contract checks

- Ordering at all three exits:
  - At the held-interactive exit, `exec 9>&-` comes before `leave_request` (dl:176-177).
  - At a yield stop, the order is renewer kill, `release`, `trap - EXIT`, `exec 9>&-`, then `leave_request` (dl:679-685).
  - When `yielded` is 1, `status` is 0 on every path. The yield before pass 1 comes before discovery, and every in-loop `status=1` breaks before the next yield check. So the widened condition `yielded || (status == 0 && n <= max)` changes nothing for a failed loop.
- `leave_request` (dl:140-156):
  - A full loop writes with `mv -f`. A lean loop links with `ln`, which does not clobber, and a path that is taken counts as success.
  - Any other failure cleans up the temp file, prints the stderr line, and returns 1. Both call sites use `|| exit 1`.
- `take_request`:
  - It checks the lock and yield before the rename, adds `--lean` only for a parsed `lean` value of `yes`, and leaves `covered` unchanged.
  - A rename error other than `FileNotFoundError` propagates to `request_loop`'s per-project `log.exception` (run.py:243-244), as an open or remove error did before.
- Pre-existing tests edited: none relative to the base.
  - `test_a_request_that_vanishes_before_the_remove_starts_nothing` is unchanged and passes. Its patched `os.remove` now raises at `os.remove(taken)`, inside the same `try`.
- Mutation record: `mutation-items.sh` on `origin/main` printed 72 items. Every one has a row in implementer-13: re-run at f0b8687 for `bot/tests/test_discord.py`, and carried from implementer-11 for `tests/acceptance/test_drive_loop.py`.
  - The carried rows are valid: neither `scripts/drive-loop.sh` nor `test_drive_loop.py` changed after 73a1daf (`git diff 73a1daf..HEAD` names only `bot/run.py`, `bot/tests/test_discord.py`, and `docs/guide.md`).
  - Each failing `file:line` is the item's own. The exceptions are explained:
    - td:773 fails at td:774 because the fixture break inserts a line.
    - td:772 and td:773 are precondition guards, broken through their data.
    - The rows that fail through a helper still fail at their own assertion: td:836 via :879, and ta:662 via :674.
- Bug regression: the base records stand in implementer-7/11 (no request at base a15e37b). The take race reproduction (the 73a1daf code) fails td:799 on the assertion that names the bug.
- Spec-checklist: names match CONTEXT.md, nothing is out of scope, and no open question is answered with an invented constant. `LOCK_READ_TIMEOUT` bounds a subprocess wait.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `bot/run.py:215-218`: if the bot dies after the rename and before `start_drive`, the request is stranded at `<request>.<pid>.taken`, which no sweep reads. At the base, a death between the read and the remove left the request at the path, but a death between the remove and the start lost it. So the loss window moved and grew by one small file read; it did not newly appear.
  - For a `driveOnAnswer` project, the boot drive on restart covers it. A `/drive` request on a project without `driveOnAnswer` would be lost.
  - A possible follow-up: on startup, rename any stale `drive-*.request.*.taken` back to its request path when no request is there.
  - The implementer reported this too.
- `scripts/drive-loop.sh:148`: if `ln` fails with EEXIST and the request is then removed before the `[[ -e $request ]]` test, the loop prints "could not write" and exits 1. The bot holds back while an interactive manager holds or waits, so this does not occur at the three exits in practice. Carried from review 12.
- `docs/guide.md:299` and `:495` run past the paragraph's wrap width. Line 495 is the verbatim replacement left unwrapped. Rewrapping is cosmetic.
- `bot/run.py:146-157`: `request_source` and `request_lean` parse the same `key=value` lines twice. Carried from review 12.

## Coverage

- Files reviewed: `scripts/drive-loop.sh`, `bot/run.py`, `bot/tests/test_discord.py`, `tests/acceptance/test_drive_loop.py`, `docs/guide.md`.
- Read for reference:
  - `scripts/control.py` (`write_request`, the waiting-request lines) and `bot/intake.py`.
  - The prompts' drive-request statements, from a grep of `agents/`, `commands/`, `pipelines/`, `references/`.
- Sibling comparison:
  - `leave_request` follows `control.py:write_request` (control.py:86-101).
  - The new bot case uses the `RequestLoopTest` helpers `board`, `request`, and `starts`, and `mock.patch` as `test_a_request_that_vanishes_before_the_remove_starts_nothing` (td:806) does.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format change.
  - Scripts: no new git command, nothing new under systemd. The only destructive steps are `rm -f` of the script's own `mktemp` file and the bot's removal of its own `.taken` name.
  - Bot: no interaction handler changed, and the lock.sh subprocess is bounded and killed on timeout.
  - Engine prompts and Hook: not touched.
- UI inspection: not run, because `commands.preview` is empty and there is no browser UI.
- Not run: the acceptance suite, which acceptance-test owns, and no mutations, by rule.

## Verdict
verdict: APPROVE
tip: f0b868748277c25202642c313cac1d9ff5e579c2

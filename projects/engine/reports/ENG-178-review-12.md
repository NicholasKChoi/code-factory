# ENG-178 review 12

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high, after Re-spec 3)
- Branch: `eng-178-drive-resume-after-interactive` at 73a1dafc581cc21e75a59de5a0ad0f9664336495, base `origin/main` (a15e37b)
- Mode: full review of the whole diff against main (commits 8183806 and 73a1daf). Scratch: `review-eng-178-drive-resume-after-interactive`.

## Blocking findings

- `bot/run.py:213-215` - concurrency - `take_request` reads the request, then removes the path by name. A full request that lands between the read and the remove gets deleted, and the drive starts lean. The take is `open(path)`, `text = f.read()`, then `os.remove(path)`. Then `--lean` is chosen from `text`. Suppose `control.py write_request` (`os.replace(tmp, path)`, control.py:96) or a full loop's `mv -f` replaces a `lean=yes` request after the read and before the remove. Then `os.remove` deletes the new full request, and the bot starts `--from-answer --lean` from the old content. Example: a `/drive` arriving just as a sweep takes a lean loop's request. The ticket's precedence rule says "a request without `lean=yes` is a full drive and supersedes a lean one". Here the full request is consumed and downgraded to a lean drive. At the base, the content was only logged, so this race changed nothing but a log label. Acting on `lean` makes it change the drive mode. Direction:
  - Fix: take the request atomically before reading it. `os.rename(path, taken)` to a private name in the state dir (for example `f"{path}.{os.getpid()}.taken"`), returning on `FileNotFoundError` as now. Then read `taken` and remove it. A request that lands after the rename stays at `path` for the next sweep.
  - Test: add a `RequestLoopTest` case. The request holds `at=...\nsource=drive-loop\nlean=yes\n`; assert that first. Wrap `open` for the request so that, once the content has been read, a full request (`at=...\nsource=Discord\n`) is `os.replace`d onto `intake.drive_request_path(project)`. Then assert that the sweep started `("--from-answer", "--lean")`, and that afterwards the path still holds the full content. Then assert that one more sweep starts `("--from-answer",)`.
  - The case fails on run.py:215 as written: the path is absent after the first sweep, before 1 file, after 0. It passes once the take is a rename.
- `docs/guide.md:493-494` - contract (text) - "A lean drive that stops for, or meets, an interactive manager resumes lean" claims more than the code does. The paragraph is about a hand-started `scripts/drive-loop.sh --lean <dir>`. When that loop meets an interactive holder at its start, it takes the non-`--from-answer` branch (drive-loop.sh:184-185). That branch prints "a manager is already running" on stderr, exits 1, and leaves no request, so it never resumes. Only a `--from-answer --lean` start leaves a `lean=yes` request at the held lock, and only the bot makes that start, from a lean request. Criterion 12 asks that the guide state the lean resume without a sentence that claims a resume the code does not give. Direction: replace that sentence with, verbatim: "A lean drive that stops for an interactive session waiting for the lock, or that the bot starts while an interactive manager holds the project, resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." Leave the following sentence ("A full request (left by an answer or `/drive`) waiting at the same time wins, and the drive resumes in full.") as it is. Facts kept: a lean drive resumes lean, the request carries `lean=yes`, and the bot starts it with `--lean`.

## Acceptance criteria

1. pass. `test_a_held_manager_lock_under_from_answer` (ta:572):
   - Interactive row: exit 0, and no session runs. The request is at the path `intake.drive_request_path` returns. It holds exactly `at=`/`source=drive-loop`, and the shim saw `flock=free manager=held` when it was written. The output line has "deferred" and the holder summary, and does not say "routes the answer".
   - `drive` holder row: no request, and today's line.
   - Base failure recorded (implementer-7, confirmed in review 8).
2. pass. `test_a_yield_stop_leaves_a_request_after_releasing_its_locks` (ta:606) has rows for yield before pass 1 and yield before pass 2. Each records `flock=free manager=free` at the moment the request is written, through the `mv`/`ln` shim. That is deterministic.
3. pass. `test_a_start_during_a_yielding_pass_loses_no_request` (ta:624).
4. pass. Row "normal end without a yield" (ta:613): no request, and no write was observed.
5. pass. `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock` (td:811) has five rows. I ran `RequestLoopTest` (13 tests OK).
6. pass. `test_a_failed_lock_read_does_not_hold_the_request_back` (td:839) has four rows, each logging a WARNING.
7. pass. `test_the_drive_resumes_once_the_interactive_holder_releases` (td:861), with the two-halves docstrings on both sides.
8. pass. `test_a_second_deferral_replaces_the_request` (ta:597).
9. pass.
   - Loop side: `test_a_lean_loop_leaves_a_lean_request` (ta:666) covers 3 exits x {full, `--lean`}. The pass-2 rows assert that pass 1 ran.
   - Bot side: `test_a_lean_request_starts_a_lean_drive_and_any_other_a_full_one` (td:743) covers `lean=yes`, plain, `lean=no`, garbage, and binary content.
10. pass for the loop. `test_a_full_request_is_never_downgraded` (ta:676) covers present and landing requests in both directions, and the lean create uses the real `ln`. On the bot's take side, a full request can still be downgraded by a race; see the first blocking finding.
11. pass. `test_a_failed_request_write_is_reported` (ta:703) covers 6 rows. Each asserts exit 1, the exact stderr line with the request path, and that nothing is left behind.
12. fail. The header and guide state that a lean drive resumes lean and that a full request wins (drive-loop.sh:66-74, guide.md:298-300, 493-496). But guide.md:493 "or meets" claims a resume for a hand-started lean loop that meets an interactive holder, and that loop exits 1 with no request. See the second blocking finding. All other sections named in Scope hold.
13. pass, within what I could check:
    - I found no invariant regressions (below).
    - `commands.lint` exits 0 in the scratch (shellcheck present).
    - `commands.unit`: 117 run, OK. 40 were skipped locally because discord.py is absent. With the implementer's scratch discord.py install on PYTHONPATH, `RequestLoopTest` ran 13 tests, OK.
    - I ran no acceptance tests, by rule. The implementer recorded all 61 `test_drive_loop.py` tests passing, including the pre-existing flock-held `.rerun` case, and `test_control.py` OK.

## Invariants touched

- No owner answer is lost (`bot/**`): holds. The QUESTIONS.md write paths are untouched. A request is left in place while an interactive manager holds the lock or waits for it. A failed lock read falls back to take-and-start, with a log line. The lean race in finding 1 changes the drive mode; it drops no answer.
- Rules agree across agents: holds. No `agents/`, `commands/`, `pipelines/`, or `references/` file states the request format or the lean resume. `commands/file.md:49` and `commands/drive.md:44` ("the drive request waits for the owner's bot") still hold. The waiting-request lines in `control.py:125-134` are about a project no bot serves, and they are unchanged.
- Merging stays gated (`scripts/**`): holds. No gh PR call was added.
- Plugin paths stay portable: no `commands/`, `agents/`, or `pipelines/` edit.
- State upgrades are never skipped: no path matches (no template, migration, or `*state*.sh` change). The `lean=yes` key is additive in an existing state file, and readers that lack it start a full drive. The design names this key as additive.

## Contract checks

- Ordering (all three exits): `exec 9>&-` comes before `leave_request` at the held-interactive exit (dl:176-177). At the yield stops, the order is renewer kill, `release`, `trap - EXIT`, `exec 9>&-`, and then `leave_request` (dl:679-685).
- `leave_request` (dl:140-156):
  - A full loop writes with `mv -f`. A lean loop writes with `ln` and no `-f`, and a path that is taken counts as success.
  - Every other failure removes the temp file, prints the stderr line, and returns 1. Both call sites use `|| exit 1`.
  - `${lean:+lean=yes$'\n'}` expands to a real newline (checked under bash 5.2; `extquote` is on by default).
- `take_request` adds `--lean` only for a parsed `lean` field equal to `yes`. `covered` is unchanged.
- Pre-existing tests edited: none from the base. On the branch's own tests, the shim also installs as `ln`, which is setup only.
- Mutation record: `mutation-items.sh` on `origin/main` printed 68 items, and each has a row in implementer-11's Mutation checks. Each failing `file:line` is the item's own line, or for a row item, the row's assertion. The rows that fail through a helper are td:791 (via :834) and ta:662 (via :674); both fail at their own line. Implementer-11 re-ran every row at 73a1daf, so no recorded break is stale.
- Bug regression: recorded at base a15e37b and at 8183806, the pre-respec-3 behavior. The base run fails for lack of a request. The 8183806 run fails because `lean=yes` is missing (ta:674), the full request was replaced (ta:699), and no stderr line was printed (ta:711). In the bot test, td:757 fails when the start has no `--lean`. Each fails on the assertion that names the bug.
- Spec-checklist: names match CONTEXT.md, nothing is out of scope, and no open question is answered with an invented constant (`LOCK_READ_TIMEOUT` bounds a subprocess wait).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/drive-loop.sh:148`: if `ln` fails with EEXIST and the request is then removed before `[[ -e $request ]]`, the loop prints "could not write" and exits 1, even though a full request was just taken. The bot holds back while an interactive manager holds or waits, so this window cannot occur at any of the three exits in practice.
- An answer that reaches a running `--lean` loop touches `.rerun`, not a request. At that loop's yield stop the loop leaves `lean=yes`, so the answer's drive resumes lean. The clean-exit rerun (`${lean:+--lean}`) behaves the same way at the base, so the behavior is consistent and not a regression.
- `bot/run.py:146-157`: `request_source` and `request_lean` each parse the same `key=value` lines. A shared fields helper would remove the duplicate.
- `bot/run.py` module docstring: "one with a lean=yes line starts a --lean drive" does not mention the `covered` boot drive, which absorbs any request. The boot drive is full, so the "full wins" rule still holds.

## Coverage

- Files reviewed: `scripts/drive-loop.sh`, `bot/run.py`, `bot/tests/test_discord.py`, `tests/acceptance/test_drive_loop.py`, `docs/guide.md`.
- Read for reference: `scripts/control.py` (`write_request`, `lock_holder`, the waiting-request lines), `bot/intake.py`, and the prompts' drive-request statements (grep of `agents/`, `commands/`, `pipelines/`, `references/`).
- Sibling comparison:
  - `leave_request` follows `control.py:write_request` (control.py:86-101): a temp file in the state dir, then replace.
  - The new tests use the existing `DriveLoopTest.start`, `YieldTest.passes_run`, and `RequestLoopTest` `board`/`request`/`run_loop` helpers, in table or nested-loop form, as `tests/acceptance/test_lock.py` does.
- REPO.md Review checklist:
  - Every diff: no REPO.md field change, and no plugin paths in commands.
  - Scripts: no new git command. Nothing new runs under systemd. The only destructive step is `rm -f` of the script's own `mktemp` file.
  - Bot: no interaction handler changed. The `lock.sh` subprocess is bounded by `LOCK_READ_TIMEOUT` and killed on timeout.
  - Engine prompts and Hook: not touched.
- UI inspection: not run. `commands.preview` is empty, and there is no browser UI.
- Not run: the acceptance suite (acceptance-test owns it).

## Required fixes

- [ ] bot/run.py:213-215 - Take the request atomically before reading it: `os.rename(path, taken)` to a private name in the state dir (for example `f"{path}.{os.getpid()}.taken"`), return on `FileNotFoundError` as now, then read `taken` and remove it, so a full request that lands after the take stays at `path` for the next sweep. Add a `RequestLoopTest` case:
  - The request holds `lean=yes` content; assert that first.
  - Wrap `open` so that, once the request content has been read, a full request (`at=...\nsource=Discord\n`) is `os.replace`d onto `intake.drive_request_path(project)`.
  - Assert that the sweep started `("--from-answer", "--lean")`, and that afterwards the path still holds the full content: before 1 file, after 1 file with the full content.
  - Then assert that one more sweep starts `("--from-answer",)`.
  - As written the case fails at run.py:215, which removes the full request: after the sweep, 0 files.
- [ ] docs/guide.md:493-494 - (text) Replace "A lean drive that stops for, or meets, an interactive manager resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." with "A lean drive that stops for an interactive session waiting for the lock, or that the bot starts while an interactive manager holds the project, resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." Keep the following sentence unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: 73a1dafc581cc21e75a59de5a0ad0f9664336495
text-only: no
